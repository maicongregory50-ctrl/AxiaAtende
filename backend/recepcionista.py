"""O RECEPCIONISTA: o unico processo do AxiaAtende que a internet alcanca. #950, Fase D.

    python -m uvicorn backend.recepcionista:app --host 127.0.0.1 --port 8008

Publicado pelo Funnel do Tailscale em :443 (G5 do plano). Roda como LocalService e le so o
`.env.recepcionista` (config.py).

O QUE ELE FAZ, E SO ISSO:
1. `GET /webhook`: o aperto de mao da Meta (hub.verify_token -> hub.challenge).
2. `POST /webhook`: confere a assinatura `X-Hub-Signature-256` com o segredo do app (sem
   segredo, ou assinatura errada, recusa), grava cada mensagem e cada status em
   `atendimento.eventos_meta` pela chave da Meta (a Meta reenvia por 7 dias: o repetido nao
   entra de novo) e responde 200 na hora. NADA e respondido dentro do pedido da Meta.
3. Um trabalhador, no mesmo processo, le os eventos pendentes, um por um, e chama o motor.
   A cada minuto faz as perguntas das 4h30 vencidas e marca quem parou no meio.

EM ESCUTA (`responde` = False, o padrao): grava tudo e NAO responde ninguem. Enquanto o Opa
atende o numero, responder faria o cliente receber duas respostas (regra 2 do CLAUDE.md).
"""
import hashlib
import hmac
import json
import threading
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, PlainTextResponse, RedirectResponse

from . import config, migracoes, motor, vigia
from . import envio as envio_mod
from .banco import conexao

LOTE = 20
#: #1929: os eventos adiados pela espera da rajada: id -> o `time.monotonic()` em que voltam a fila. Mora na
#: memoria do processo de proposito: um restart so faz o evento ser lido na hora, como era antes.
_ADIADOS: dict[int, float] = {}


def assinatura_confere(segredo: str, corpo: bytes, cabecalho: str | None) -> bool:
    if not segredo or not cabecalho or not cabecalho.startswith("sha256="):
        return False
    esperado = hmac.new(segredo.encode("utf-8"), corpo, hashlib.sha256).hexdigest()
    return hmac.compare_digest(esperado, cabecalho[7:])


def separar(aviso: dict) -> list[tuple[str, str, str | None, dict]]:
    """Um aviso da Meta em eventos: (chave, tipo, bsuid, corpo)."""
    eventos = []
    for entrada in aviso.get("entry", []):
        for mudanca in entrada.get("changes", []):
            if mudanca.get("field") != "messages":
                continue
            valor = mudanca.get("value", {})
            for msg in valor.get("messages", []):
                contatos = valor.get("contacts", [])
                bsuid = next((c.get("user_id") for c in contatos if c.get("user_id")), None)
                eventos.append((msg["id"], "mensagem", bsuid, {"contacts": contatos, "msg": msg}))
            for st in valor.get("statuses", []):
                eventos.append(("%s:%s" % (st["id"], st.get("status")), "status",
                                st.get("recipient_user_id"), st))
    return eventos


def gravar(cfg: config.Config, aviso: dict) -> int:
    novos = 0
    with conexao(cfg) as con:
        for chave, tipo, bsuid, corpo in separar(aviso):
            novos += con.execute(
                """INSERT INTO atendimento.eventos_meta (chave_meta, tipo, bsuid, corpo)
                   VALUES (%s, %s, %s, %s) ON CONFLICT (chave_meta) DO NOTHING""",
                (chave, tipo, bsuid, json.dumps(corpo))).rowcount
    return novos


STATUS = {"sent": "enviada", "delivered": "entregue", "read": "lida", "failed": "falhou"}
ORDEM = ["aceita", "enviada", "entregue", "lida"]


def aplicar_status(con, st: dict, agora: datetime, envio=None) -> None:
    novo = STATUS.get(st.get("status"))
    if not novo:
        return
    erro = "; ".join("%s %s" % (x.get("code", ""), x.get("title", "")) for x in st.get("errors", []))
    linha = con.execute("SELECT id, status FROM atendimento.enviadas WHERE wamid = %s", (st["id"],)).fetchone()
    # status chega fora de ordem: "lida" pode chegar antes de "entregue". So se avanca.
    atual = linha["status"] if linha else None
    avanca = linha is not None and (novo == "falhou" or (
        atual in ORDEM and novo in ORDEM and ORDEM.index(novo) > ORDEM.index(atual)))
    if avanca:
        con.execute("UPDATE atendimento.enviadas SET status = %s, status_em = %s, erro = %s WHERE id = %s",
                    (novo, agora, erro, linha["id"]))
    if envio is not None:
        envio.aplicar_status(con, st, novo, erro, agora)
    from . import termo_erp   # #1542: o termo de reprovacao acha a linha dele pelo wamid
    termo_erp.aplicar_status(con, st.get("id") or "", novo, erro, agora)
    from . import pedido_erp   # #1927: o pedido ao comprador acha a linha dele pelo wamid
    pedido_erp.aplicar_status(con, st.get("id") or "", novo, erro, agora)


def processar_pendentes(cfg: config.Config, saida, ia=None, envio=None, agora: datetime | None = None,
                        campo=None, olivia=None) -> int:
    """Processa ate LOTE eventos, cada um na sua transacao. Devolve quantos."""
    feitos = 0
    if campo is None:   # #970: o canal de campo; com a chave desligada ele nao faz nada
        from .campo import Campo
        campo = Campo(cfg.campo_pasta, ia)
    from pathlib import Path
    from . import arquivo_volta   # #1528: o transito do arquivo devolvido a um chamado
    arquivo_volta.PASTA = Path(cfg.envios_pasta) / "chamados_volta"
    from . import boletos   # #1952: o transito do boleto que quem e de fora mandou
    # na pasta de CAMPO, onde o LocalService escreve (#971 fechou `envios` so para leitura)
    boletos.PASTA = Path(cfg.campo_pasta) / "boletos_transito"
    if olivia is None and cfg.olivia_fala:   # #1520: a voz da OlivIA, so com OLIVIA_FALA=true
        from .olivia import Olivia
        olivia = Olivia()
    for _ in range(LOTE):
        with conexao(cfg) as con:
            # #1929: o evento adiado (a rajada) fica de fora ate a espera dele vencer, pelo relogio do processo
            relogio = time.monotonic()
            for i in [i for i, ate in _ADIADOS.items() if ate <= relogio]:
                del _ADIADOS[i]
            ev = con.execute("""SELECT * FROM atendimento.eventos_meta WHERE processado_em IS NULL
                                    AND id <> ALL(%s)
                                 ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED""", (list(_ADIADOS),)).fetchone()
            if not ev:
                return feitos
            momento = agora or datetime.now(timezone.utc)
            erro = ""
            adiar = None
            try:
                with con.transaction():
                    if ev["tipo"] == "status":
                        aplicar_status(con, ev["corpo"], momento, envio)
                    elif ev["tipo"] == "mensagem" and not cfg.responde:
                        erro = "escuta"   # gravado, e ninguem respondido (regra 2)
                    elif ev["tipo"] == "mensagem":
                        corpo = ev["corpo"]
                        entrada = motor.ler_mensagem({"contacts": corpo["contacts"]}, corpo["msg"])
                        entrada.chegou_em = ev["recebido_em"]   # #1929: de onde a espera da rajada conta
                        if cfg.responde_so_para and envio_mod.com_nove(entrada.pessoa.wa_id) not in {
                                envio_mod.com_nove(n) for n in cfg.responde_so_para}:
                            erro = "escuta (ensaio)"   # o Opa responde a quem nao esta no ensaio
                        else:
                            motor.tratar(con, saida, ia, entrada, momento, envio, campo, olivia=olivia)
            except motor.Adiar as espera:   # #1929: nada foi mandado nem gravado; o evento volta depois
                adiar = espera
            except Exception as falha:  # noqa: BLE001 -- um evento ruim nao trava a fila
                erro = "%s: %s" % (type(falha).__name__, str(falha)[:300])
            if adiar is not None:
                _ADIADOS[ev["id"]] = time.monotonic() + max(adiar.segundos, 0.1)
                continue
            con.execute("UPDATE atendimento.eventos_meta SET processado_em = %s, erro = %s WHERE id = %s",
                        (momento, erro, ev["id"]))
            feitos += 1
    return feitos


def vigiar_o_endereco(cfg: config.Config, perguntar, agora: datetime) -> None:
    """#969: a cada 5 min, o nome publico ainda existe la fora? A pergunta vai fora da transacao."""
    with conexao(cfg) as con:
        if not vigia.venceu(con, agora):
            return
    resposta = perguntar()
    with conexao(cfg) as con:
        vigia.anotar(con, resposta, agora)


def rotina_do_minuto(cfg: config.Config, saida, envio=None, agora: datetime | None = None,
                     perguntar=None, ia=None) -> None:
    if not cfg.responde:
        return
    momento = agora or datetime.now(timezone.utc)
    with conexao(cfg) as con:
        motor.fazer_perguntas_vencidas(con, saida, momento)
        motor.marcar_paradas(con, momento)
    try:   # #989: a retomada pela OlivIA de quem parou no meio; nunca segura o resto da rotina
        with conexao(cfg) as con:
            motor.retomar_paradas(con, saida, ia, momento)
    except Exception as falha:  # noqa: BLE001
        print("retomada: %s: %s" % (type(falha).__name__, falha), flush=True)
    if perguntar is not None:
        try:
            vigiar_o_endereco(cfg, perguntar, momento)
        except Exception as falha:  # noqa: BLE001 -- o vigia nunca segura a pergunta nem o envio
            print("vigia: %s" % type(falha).__name__, flush=True)
    if envio is not None:
        envio.rotina(cfg, saida, momento)
    try:   # #1222: o chamado no WhatsApp -- o que espera sair (juncao, janela, reabertura); desligado, nada
        from . import pendencias
        with conexao(cfg) as con:
            pendencias.mandar(con, saida, momento)
    except Exception as falha:  # noqa: BLE001
        print("pendencias: %s: %s" % (type(falha).__name__, falha), flush=True)
    try:   # #1952: o boleto -- a confirmacao, a recusa e a volta a corrente; roda com a chave desligada
        from . import boletos
        with conexao(cfg) as con:
            boletos.mandar(con, saida, momento)
    except Exception as falha:  # noqa: BLE001
        print("boletos: %s: %s" % (type(falha).__name__, falha), flush=True)
    try:   # #970: os avisos do canal de campo, so dentro da janela de 24 h; nunca seguram o resto
        from .campo import Campo
        with conexao(cfg) as con:
            c = Campo(cfg.campo_pasta, ia)
            c.fazer_perguntas(con, saida, momento)
            c.mandar_avisos(con, saida, momento)
    except Exception as falha:  # noqa: BLE001
        print("campo: %s" % type(falha).__name__, flush=True)
    try:   # #1098: a pre-triagem e o curriculo para a Fran (um por mensagem); a limpeza dos 12 meses
        from . import vaga
        with conexao(cfg) as con:
            vaga.mandar_a_fran(con, saida, ia, cfg.meta_app_secret, momento)
            if momento.minute == 0:
                vaga.limpar(con, momento)
    except Exception as falha:  # noqa: BLE001
        print("vaga: %s: %s" % (type(falha).__name__, falha), flush=True)
    try:   # #1520: o vigia da OlivIA, uma vez por dia as 23:40; dia limpo nao avisa ninguem
        from . import olivia
        with conexao(cfg) as con:
            if olivia.hora_do_vigia(con, momento):
                olivia.fechar_dia(con, momento)
    except Exception as falha:  # noqa: BLE001
        print("olivia: vigia: %s: %s" % (type(falha).__name__, falha), flush=True)
    try:   # #1525: o toque unico da conversa de vaga (so com a chave) e a ficha parcial (mesmo sem ela)
        from . import olivia
        with conexao(cfg) as con:
            olivia.tocar_vagas(con, saida, momento)
            olivia.enviar_parciais(con, momento)
    except Exception as falha:  # noqa: BLE001
        print("olivia: toque da vaga: %s: %s" % (type(falha).__name__, falha), flush=True)
    try:   # #2594 (D6): a ficha do cooperante cuja conversa parou (mesmo com a chave desligada)
        from . import multiplicador
        with conexao(cfg) as con:
            multiplicador.enviar_paradas(con, saida, momento)
    except Exception as falha:  # noqa: BLE001
        print("cooperante: fichas paradas: %s: %s" % (type(falha).__name__, falha), flush=True)
    try:   # #1223: o que a Meta diz ter cobrado (uma vez por dia, depois das 06:00); nunca segura o resto
        from . import custos_meta
        with conexao(cfg) as con:
            custos_meta.conferir(cfg, con, momento)
    except Exception as falha:  # noqa: BLE001
        print("custos: %s: %s" % (type(falha).__name__, falha), flush=True)
    try:   # #1037: quem mandou a logo fica sabendo que ela chegou ao marketing (so dentro das 24 h)
        from . import logos
        with conexao(cfg) as con:
            logos.mandar_avisos(con, saida, momento)
    except Exception as falha:  # noqa: BLE001
        print("logos: %s" % type(falha).__name__, flush=True)
    try:   # #1238: o .ogg transcrito ha mais de 7 dias sai do disco; o texto fica
        from . import audio
        with conexao(cfg) as con:
            audio.limpar(cfg, con, momento)
    except Exception as falha:  # noqa: BLE001
        print("audio: limpeza: %s: %s" % (type(falha).__name__, falha), flush=True)
    try:   # #1542: o termo de reprovacao ao WhatsApp Legal do produtor (com modelo; so com a chave ligada)
        from . import termo_erp
        with conexao(cfg) as con:
            termo_erp.mandar(con, saida, cfg.termo_reprovacao_ativo, momento)
    except Exception as falha:  # noqa: BLE001
        print("termo: %s: %s" % (type(falha).__name__, falha), flush=True)
    try:   # #1927: o pedido de venda ao comprador (com modelo; so com a chave pedido.envio_ao_comprador)
        from . import pedido_erp
        with conexao(cfg) as con:
            pedido_erp.mandar(con, saida, momento)
    except Exception as falha:  # noqa: BLE001
        print("pedido: %s: %s" % (type(falha).__name__, falha), flush=True)
    try:   # #2147: o relatorio de produtos ao cliente da carteira (so dentro das 24 h, sem modelo; so com a chave)
        from . import relatorio_erp
        with conexao(cfg) as con:
            relatorio_erp.mandar(con, saida, momento)
    except Exception as falha:  # noqa: BLE001
        print("relatorio: %s: %s" % (type(falha).__name__, falha), flush=True)
    try:   # #1128: a ficha do frete ao WhatsApp da Logistica do ERP (so dentro das 24 h, sem modelo)
        from . import logistica_erp
        with conexao(cfg) as con:
            logistica_erp.mandar(con, saida, momento)
            logistica_erp.mandar_banners(con, saida, momento)   # #2445: o banner do frete liberado
    except Exception as falha:  # noqa: BLE001
        print("logistica: %s: %s" % (type(falha).__name__, falha), flush=True)


def rotina_dos_clientes(cfg: config.Config, saida, ia=None, agora: datetime | None = None) -> int:
    """#1090 etapa 3: a cada 5 s, le o que o consultor parou de escrever e avisa gravado/recusado."""
    if not cfg.responde or saida is None:
        return 0
    from . import clientes_do_dia
    with conexao(cfg) as con:
        return clientes_do_dia.rodar(con, saida, ia, agora or datetime.now(timezone.utc))


def criar_app(cfg: config.Config | None = None, saida=None, ia=None, envio=None,
              trabalhador: bool = True) -> FastAPI:
    cfg = cfg or config.carregar()
    subiu_em = datetime.now(timezone.utc).isoformat()   # #2436: o "desde" das chaves de ambiente na tela Chaves
    if saida is None and cfg.meta_token:
        from .saida import SaidaMeta
        from .texto_enviado import guardar_no_banco   # #1205: o texto exato de cada envio
        import httpx
        # #1248: o upload de imagem para a Meta estourou o tempo padrao (08:01 de 04/11, 3 imagens do
        # Status do dia). 90 s por leitura, 15 s para conectar: uma imagem de Stories sobe em segundos,
        # e o laco do trabalhador nao fica preso mais que isso numa chamada.
        saida = SaidaMeta(cfg.meta_phone_id, cfg.meta_token, guardar=guardar_no_banco(cfg),
                          sessao=httpx.Client(timeout=httpx.Timeout(90.0, connect=15.0)))
    if ia is None and cfg.anthropic_chave:
        from .ia import IA
        from .uso_ia import guardar_no_banco as uso_no_banco   # #1223: o custo de cada chamada
        ia = IA(cfg, registrar=uso_no_banco(cfg))
    if envio is None and saida is not None:
        from .envio import Envio
        envio = Envio(ler_nota=getattr(saida, "nota", None))
    parar = threading.Event()
    # Toda chegada da Meta, aceita ou recusada (#969, 11/10/2026): em 09/10 a Meta parou de
    # entregar (app despublicado) e nada aqui mostrava se ela mandava e era recusada ou se nao
    # mandava. So contagem e hora, nunca o corpo. Zera a cada subida.
    chegadas = {"desde": datetime.now(timezone.utc).isoformat(), "aceitas": 0, "recusadas": 0,
                "ultima_aceita": None, "ultima_recusada": None}

    def laco():
        segundos = 0
        while not parar.wait(1):
            try:
                if saida is not None or not cfg.responde:
                    processar_pendentes(cfg, saida, ia, envio)
                segundos += 1
                if segundos % 5 == 0:
                    try:   # #1090 etapa 3: nunca segura o atendimento
                        rotina_dos_clientes(cfg, saida, ia)
                    except Exception as falha:  # noqa: BLE001
                        print("clientes: %s: %s" % (type(falha).__name__, falha), flush=True)
                if segundos >= 60 and saida is not None:
                    segundos = 0
                    rotina_do_minuto(cfg, saida, envio, perguntar=vigia.confere, ia=ia)
            except Exception as falha:  # noqa: BLE001 -- o laco nunca morre
                print("trabalhador: %s" % falha, flush=True)

    @asynccontextmanager
    async def vida(app: FastAPI):
        migracoes.aplicar(cfg)
        t = threading.Thread(target=laco, name="trabalhador", daemon=True) if trabalhador else None
        if t:
            t.start()
            # #1238: a transcricao de audio de interno, numa thread propria (o motor nunca espera a CPU).
            # Ela confere `audio.transcrever` a cada volta: desligada, nao carrega modelo nenhum.
            from . import audio
            threading.Thread(target=audio.laco, args=(cfg, parar), name="transcritor", daemon=True).start()
        yield
        parar.set()

    app = FastAPI(title="AxiaAtende recepcionista", lifespan=vida, docs_url=None, redoc_url=None,
                  openapi_url=None)

    @app.get("/saude")
    def saude():
        try:
            with conexao(cfg) as con:
                r = con.execute("""SELECT count(*) FILTER (WHERE processado_em IS NULL) AS pendentes,
                                          max(recebido_em) AS ultimo FROM atendimento.eventos_meta""").fetchone()
                endereco = vigia.estado(con)
                from . import audio, roteador   # #1238: as duas chaves e a fila da transcricao
                rot = {"ligado": roteador.ligado(con)}
                aud = audio.saude(cfg, con)
                from . import segurar   # #1169: o "segurar tudo" do envio a carteira
                seg = segurar.estado(con)
                from . import olivia as olivia_mod   # #1525: a chave da conducao da vaga (no banco)
                vaga_ligada = olivia_mod.conduz_vaga(con)
                venda_ligada = olivia_mod.conduz_venda(con)   # #1589: a conversa de quem quer comprar
                qualifica_ligada = olivia_mod.qualifica(con)  # #1660: o piloto (so vale com a venda)
                from . import interesse   # #1754: a OlivIA atende a carteira no boletim
                carteira = {"chave": "ligada" if interesse.ligado(con) else "desligada",
                            "parceria_aprovada": interesse.parceria()[0], "atende": interesse.atende(con),
                            # #2129: o cliente do cadastro fala sempre com ela (ajuste `olivia.carteira_sempre`)
                            "sempre": "ligada" if interesse.sempre_ligado(con) else "desligada",
                            # #2169: o boletim e a parceria do envio (ajuste `olivia.textos_do_envio`)
                            "textos_do_envio": "ligada" if interesse.textos_do_envio.ligada(con) else "desligada"}
                from . import cooperante   # #1664: a resposta padrao a quem responde a um aviso de contrato
                cooperante_ligada = cooperante.ligado(con)
                from . import relatorio_erp   # #2147: a OlivIA oferece o relatorio de produtos (ajuste olivia.envia_relatorio)
                relatorio_ligado = relatorio_erp.ligado(con)
                grupo_ligado = interesse.reconhece_grupo(con)   # #2163 (D9): ajuste `olivia.reconhece_grupo`
        except Exception as erro:  # noqa: BLE001
            return JSONResponse({"de_pe": False, "ambiente": cfg.ambiente, "erro": type(erro).__name__},
                                status_code=503)
        return {"de_pe": True, "ambiente": cfg.ambiente, "responde": cfg.responde, "subiu_em": subiu_em,
                "so_para": len(cfg.responde_so_para),
                "meta_ligada": saida is not None, "ia_ligada": ia is not None,
                # #1520: a voz da OlivIA para quem e de fora (OLIVIA_FALA no .env.recepcionista)
                "olivia": "ligada" if cfg.olivia_fala else "desligada",
                # #2436: as outras duas chaves de ambiente, para a tela Chaves mostrar (so leitura, D7)
                "porteiro": "ligada" if cfg.porteiro else "desligada",
                "termo_reprovacao": "ligada" if cfg.termo_reprovacao_ativo else "desligada",
                # #1525: a OlivIA conduz a conversa de vaga (ajuste `olivia.conduz_vaga`; vale so com a de cima)
                "olivia_vaga": "ligada" if vaga_ligada else "desligada",
                # #1589: a OlivIA conduz a conversa de quem quer comprar (ajuste `olivia.conduz_venda`)
                "olivia_venda": "ligada" if venda_ligada else "desligada",
                # #1660: ela qualifica o produtor rural do piloto (ajuste `olivia.qualifica_produtor`, com a venda)
                "olivia_qualifica": "ligada" if qualifica_ligada else "desligada",
                # #1754: ajuste `olivia.atende_carteira`; so atende com o texto da parceria aprovado pelo dono
                "olivia_carteira": carteira,
                # #2147: o relatorio de produtos ao cliente da carteira (ajuste `olivia.envia_relatorio`)
                "olivia_relatorio": "ligada" if relatorio_ligado else "desligada",
                # #2163: o numero em varias unidades do mesmo grupo e reconhecido pelo grupo (ajuste `olivia.reconhece_grupo`)
                "olivia_grupo": "ligada" if grupo_ligado else "desligada",
                # #1664: a resposta padrao ao cooperante (ajuste `cooperante.resposta_padrao`, scripts/cooperante.py)
                "cooperante_resposta": "ligada" if cooperante_ligada else "desligada",
                "pendentes": r["pendentes"], "ultimo_aviso": r["ultimo"].isoformat() if r["ultimo"] else None,
                "chegadas": chegadas,
                # #1028: o que o motor DEIXOU de mandar desde que o servico subiu, para a regra que
                # cala nao ser ela mesma um fracasso silencioso. Zero nao quer dizer desligada: quer
                # dizer que ninguem esbarrou nela, ou que o servico acabou de subir.
                "calados": dict(motor.calados),
                "roteador": rot, "audio": aud, "envio_segurado": seg,
                # o nome publico la fora (vigia.py): None = ainda nao conferido
                "endereco": endereco and {"situacao": endereco["situacao"], "desde": endereco["desde"].isoformat(),
                                          "conferido_em": endereco["conferido_em"].isoformat()}}

    @app.get("/falar/{codigo}")
    def falar(codigo: str):
        """O botao de link da comunicacao direta: anota o toque e manda para o WhatsApp do
        responsavel. Codigo que nao assinamos e 404 (o endereco nao serve de atalho)."""
        with conexao(cfg) as con:
            numero = envio_mod.falar(con, cfg.meta_app_secret, codigo, datetime.now(timezone.utc))
        if not numero:
            return PlainTextResponse("", status_code=404)
        return RedirectResponse("https://wa.me/%s" % numero, status_code=302)

    @app.get("/webhook")
    def aperto_de_mao(request: Request):
        q = request.query_params
        if (q.get("hub.mode") == "subscribe" and cfg.meta_verify_token
                and hmac.compare_digest(q.get("hub.verify_token", ""), cfg.meta_verify_token)):
            return PlainTextResponse(q.get("hub.challenge", ""))
        return PlainTextResponse("recusado", status_code=403)

    @app.post("/webhook")
    async def aviso(request: Request):
        corpo = await request.body()
        agora = datetime.now(timezone.utc).isoformat()
        if not assinatura_confere(cfg.meta_app_secret, corpo, request.headers.get("X-Hub-Signature-256")):
            chegadas["recusadas"] += 1
            chegadas["ultima_recusada"] = agora
            print("aviso recusado: assinatura nao confere (%d bytes)" % len(corpo), flush=True)
            return PlainTextResponse("assinatura", status_code=401)
        chegadas["aceitas"] += 1
        chegadas["ultima_aceita"] = agora
        try:
            dados = json.loads(corpo)
        except ValueError:
            return PlainTextResponse("json", status_code=400)
        gravar(cfg, dados)
        return PlainTextResponse("ok")

    # Nada mais: qualquer outro caminho e 404, e o processo exposto nao serve tela nem API.
    return app


def __getattr__(nome: str):
    if nome == "app":
        global app
        app = criar_app()
        return app
    raise AttributeError(nome)
