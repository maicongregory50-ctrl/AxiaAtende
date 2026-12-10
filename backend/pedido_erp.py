"""#1927: o PEDIDO DE VENDA do ERP vai ao comprador pelo numero da empresa, com o PDF no cabecalho.
Spec e plano: C:\\AxiaGestao\\docs\\specs\\2026-12-09-enviar-pedido-ao-cliente-pelo-atende*.md

No molde do termo de reprovacao (`termo_erp.py`, #1542), sem botao e sem ciencia:

1. **As TELAS** (a cada minuto, `volta`): trazem do ERP os pedidos de envio pendentes (agente ATENDIMENTO,
   PVEN.ENV), baixam o PDF para `envios_pasta\\pedidos` e gravam a linha em `atendimento.pedidos_envios`, com o
   resumo do pedido e o vendedor (a OlivIA os le quando o comprador responde, D4). Na mesma volta devolvem ao
   ERP o estado da Meta (Enviado, Entregue, Lido, Falhou).
2. **O RECEPCIONISTA** (na rotina do minuto, `mandar`): manda o modelo `pedido_de_venda` ao comprador, SO com a
   chave `pedido.envio_ao_comprador` ligada (aba Chaves). Sem janela de horario: quem aperta o botao e uma pessoa,
   e e ela que escolhe a hora. Os avisos de estado da Meta entram por `aplicar_status`.

O recepcionista, que a internet alcanca, nao le o ERP; as telas nao falam com a Meta (config.py).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import erp
from .banco import conexao
from .envio import com_nove, modelo, modelo_do_uso, parametros, so_digitos

INTERVALO_SEGUNDOS = 60
AJUSTE = "pedido.envio_ao_comprador"
#: #1927 B (dono, 10/12): ligada, o pedido sai com a pagina em IMAGEM e o botao "Receber o PDF" (097)
AJUSTE_IMAGEM = "pedido.com_imagem"
MODELO_IMAGEM = "pedido_de_venda_imagem"
#: quanto tempo depois do envio a resposta do comprador ainda e "sobre o pedido" (D4): o mesmo dos 7 dias do
#: boletim na carteira (`interesse.DIAS`)
DIAS_DA_CONVERSA = 7

#: o estado daqui -> o estado do ERP
PARA_O_ERP = {"enviada": "ENVIADO", "entregue": "ENTREGUE", "lida": "LIDO", "falhou": "FALHOU"}
_ORDEM = ["a_enviar", "enviada", "entregue", "lida"]


def ligado(con) -> bool:
    from . import motor
    return motor._ajuste(con, AJUSTE, False) is True


def primeiro_nome(nome: str) -> str:
    """O {{1}} do modelo: o primeiro nome do comprador. Sem nome no cadastro, "tudo bem" ("Olá, tudo bem!")."""
    from .envio import primeiro_nome as _primeiro
    return _primeiro(nome or "") or "tudo bem"


# ── as TELAS ─────────────────────────────────────────────────────────────────────────────────────

def resumo_do(p: dict) -> str:
    """O texto que a OlivIA recebe (dado, nao instrucao): o que o PDF diz, em linhas."""
    linhas = ["- Pedido: %s, de %s" % (p.get("numero_pedido") or "", p.get("data_pedido") or ""),
              "- Situação: %s" % (p.get("situacao") or ""),
              "- Cliente: %s" % (p.get("cliente_nome") or ""),
              "- Vendedor: %s" % (p.get("vendedor_nome") or "não informado"),
              "- Total: R$ %s" % (p.get("valor_total") or "")]
    if p.get("condicao"):
        linhas.append("- Condição de pagamento: %s" % p["condicao"])
    if p.get("entrega_prevista"):
        linhas.append("- Entrega prevista: %s" % p["entrega_prevista"])
    if p.get("frete"):
        linhas.append("- Frete: %s" % p["frete"])
    itens = p.get("itens") or []
    if itens:
        linhas.append("- Itens:")
        linhas += ["  - %s" % i for i in itens]
    return "\n".join(linhas)


def jpg_do(arquivo: str) -> Path:
    """A imagem do pedido mora ao lado do PDF, com o mesmo nome."""
    return Path(arquivo).with_suffix(".jpg")


def volta(cfg, ir=erp.pedidos_ao_comprador, pdf=erp.pedido_pdf, estado=erp.estado_do_pedido,
          jpg=erp.pedido_jpg) -> dict:
    """Uma volta das TELAS. Devolve a contagem, ou {"erro": motivo}. Sem o segredo, nem tenta."""
    if not cfg.erp_segredo:
        return {"erro": "a ligação com o ERP não está ligada"}
    try:
        r = ir(cfg)
    except erp.ErpIndisponivel as e:
        return {"erro": str(e)}
    token, novos = r["token"], 0
    vivos = [p["id"] for p in r["pendentes"]]
    with conexao(cfg) as con:
        # O que ainda nao saiu e o ERP nao lista mais (chave do ERP desligada, pedido cancelado, pedido de envio
        # velho) nao sai.
        for x in con.execute("""DELETE FROM atendimento.pedidos_envios
                                 WHERE estado = 'a_enviar' AND NOT (erp_envio_id = ANY(%s)) RETURNING arquivo""",
                             (vivos,)).fetchall():
            try:
                Path(x["arquivo"]).unlink(missing_ok=True)
                jpg_do(x["arquivo"]).unlink(missing_ok=True)
            except OSError:
                pass
        ja = {x["erp_envio_id"] for x in con.execute("SELECT erp_envio_id FROM atendimento.pedidos_envios").fetchall()}

    pasta = Path(cfg.envios_pasta) / "pedidos"
    for p in r["pendentes"]:
        if p["id"] in ja:
            continue
        try:
            pasta.mkdir(parents=True, exist_ok=True)
            caminho = pasta / ("%d-%s" % (p["id"], p["arquivo"]))
            caminho.write_bytes(pdf(cfg, token, p["id"]))
        except (erp.ErpIndisponivel, OSError) as e:
            print("pedido: PDF do envio %s: %s" % (p["id"], e), flush=True)
            continue   # tenta na proxima volta
        try:   # a imagem (B): sem ela, o pedido sai com o PDF no cabecalho, como antes
            jpg_do(str(caminho)).write_bytes(jpg(cfg, token, p["id"]))
        except (erp.ErpIndisponivel, OSError) as e:
            print("pedido: imagem do envio %s: %s" % (p["id"], e), flush=True)
        with conexao(cfg) as con:
            con.execute(
                """INSERT INTO atendimento.pedidos_envios (erp_envio_id, erp_pedido_id, numero_pedido, data_pedido,
                                                          situacao, contato_nome, cliente_nome, vendedor_nome,
                                                          vendedor_whatsapp, resumo, para_whatsapp, arquivo)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) ON CONFLICT (erp_envio_id) DO NOTHING""",
                (p["id"], p["pedido_id"], p["numero_pedido"], p.get("data_pedido") or "", p.get("situacao") or "",
                 p.get("contato_nome") or "", p.get("cliente_nome") or "", p.get("vendedor_nome") or "",
                 com_nove(so_digitos(p.get("vendedor_whatsapp") or "")), resumo_do(p),
                 com_nove(so_digitos(p["destino"])), str(caminho)))
        novos += 1

    with conexao(cfg) as con:
        a_devolver = [dict(x) for x in con.execute(
            """SELECT id, erp_envio_id, estado, estado_devolvido, erro, wamid FROM atendimento.pedidos_envios
                WHERE estado <> 'a_enviar' ORDER BY id""").fetchall()]
    devolvidos = 0
    for a in a_devolver:
        alvo = PARA_O_ERP[a["estado"]]
        if alvo == a["estado_devolvido"]:
            continue
        try:
            estado(cfg, token, a["erp_envio_id"], alvo, motivo=a["erro"], wamid=a["wamid"])
        except erp.ErpIndisponivel as e:
            print("pedido: estado do envio %s: %s" % (a["erp_envio_id"], e), flush=True)
            continue
        with conexao(cfg) as con:
            con.execute("UPDATE atendimento.pedidos_envios SET estado_devolvido = %s WHERE id = %s", (alvo, a["id"]))
        devolvidos += 1
    return {"pendentes": len(r["pendentes"]), "novos": novos, "devolvidos": devolvidos}


# ── o RECEPCIONISTA ──────────────────────────────────────────────────────────────────────────────

def com_imagem(con) -> bool:
    r = con.execute("SELECT valor FROM atendimento.ajustes WHERE chave = %s", (AJUSTE_IMAGEM,)).fetchone()
    return bool(r and r["valor"] is True)


def mandar(con, saida, agora: datetime | None = None) -> int:
    """Manda o modelo aos pedidos que as telas enfileiraram. Desligado, nada sai. Com `pedido.com_imagem` ligada e
    a imagem baixada, sai o modelo da imagem com o botao "Receber o PDF"; senao, o do PDF no cabecalho."""
    if not ligado(con):
        return 0
    agora = agora or datetime.now(timezone.utc)
    saiu = 0
    m = modelo(con, "pedido_de_venda") or modelo_do_uso(con, "pedido")
    mi = modelo(con, MODELO_IMAGEM) if com_imagem(con) else None
    for p in con.execute("""SELECT * FROM atendimento.pedidos_envios WHERE estado = 'a_enviar' AND erro = ''
                             ORDER BY id LIMIT 10""").fetchall():
        try:
            if not m:
                raise RuntimeError("nenhum modelo cadastrado para o pedido")
            dados = Path(p["arquivo"]).read_bytes()
            nome = Path(p["arquivo"]).name.split("-", 1)[-1]
            fontes = {"primeiro_nome": primeiro_nome(p["contato_nome"]), "numero_pedido": p["numero_pedido"],
                      "data_pedido": p["data_pedido"], "situacao": p["situacao"]}
            img = jpg_do(p["arquivo"])
            if mi and img.is_file():
                w = saida.modelo(p["para_whatsapp"], mi["nome"], mi["idioma"], parametros(mi, fontes),
                                 imagem=img.read_bytes(), botoes=["pedido:%d:pdf" % p["id"]])
            else:
                w = saida.modelo(p["para_whatsapp"], m["nome"], m["idioma"], parametros(m, fontes),
                                 documento=(dados, nome))
            con.execute("""UPDATE atendimento.pedidos_envios SET estado = 'enviada', enviado_em = %s, estado_em = %s,
                                  wamid = %s WHERE id = %s""", (agora, agora, w or "", p["id"]))
            if w:   # a Recepcao mostra a conversa a partir de `enviadas`, e o status da Meta acha a linha por ela
                con.execute("""INSERT INTO atendimento.enviadas (wamid, para, tipo, resumo)
                               VALUES (%s, %s, 'modelo', %s) ON CONFLICT (wamid) DO NOTHING""",
                            (w, p["para_whatsapp"], "pedido %s ao comprador" % p["numero_pedido"]))
            saiu += 1
        except Exception as falha:  # noqa: BLE001 -- um pedido nao segura o outro
            motivo = "Não saiu: %s" % (str(falha)[:250] or type(falha).__name__)
            con.execute("""UPDATE atendimento.pedidos_envios SET estado = 'falhou', erro = %s, estado_em = %s
                            WHERE id = %s""", (motivo, agora, p["id"]))
    return saiu


SEM_PDF = "O PDF deste pedido não está mais aqui. Peça ao seu vendedor, ou responda por aqui que avisamos."


def tocar(con, saida, e, agora: datetime) -> None:
    """O toque em "Receber o PDF" (`pedido:<id>:pdf`). O toque abre a janela de 24 h: o PDF sai como documento.
    So a quem recebeu aquele pedido; o toque repetido manda de novo. NUNCA levanta."""
    partes = (e.toque or "").split(":")
    try:
        envio_id = int(partes[1])
    except (IndexError, ValueError):
        return
    numero = com_nove(so_digitos(e.pessoa.wa_id or ""))
    p = con.execute("SELECT * FROM atendimento.pedidos_envios WHERE id = %s", (envio_id,)).fetchone()
    if not p or not numero or p["para_whatsapp"] != numero:
        print("pedido: toque no PDF do envio %s de outro numero ou sem envio" % envio_id, flush=True)
        return
    try:
        arq = Path(p["arquivo"])
        if arq.is_file():
            nome = arq.name.split("-", 1)[-1]
            w, tipo, resumo = saida.documento(numero, arq.read_bytes(), nome), "documento", "PDF do pedido %s" % nome
        else:
            w, tipo, resumo = saida.texto(numero, SEM_PDF), "texto", SEM_PDF
    except Exception as falha:   # noqa: BLE001 -- o toque nunca derruba o recepcionista
        print("pedido: PDF do envio %s nao saiu: %s" % (envio_id, type(falha).__name__), flush=True)
        return
    if w:
        con.execute("""INSERT INTO atendimento.enviadas (wamid, para, tipo, resumo) VALUES (%s, %s, %s, %s)
                       ON CONFLICT (wamid) DO NOTHING""", (w, numero, tipo, resumo))


def aplicar_status(con, wamid: str, novo: str, erro: str, agora: datetime) -> None:
    """O aviso de estado da Meta (ja traduzido: enviada, entregue, lida, falhou). So se avanca; lida nao vira
    falha."""
    if not wamid:
        return
    r = con.execute("SELECT id, estado FROM atendimento.pedidos_envios WHERE wamid = %s", (wamid,)).fetchone()
    if not r:
        return
    atual = r["estado"]
    if novo == "falhou":
        avanca = atual not in ("lida", "falhou")
    else:
        avanca = atual in _ORDEM and novo in _ORDEM and _ORDEM.index(novo) > _ORDEM.index(atual)
    if avanca:
        con.execute("""UPDATE atendimento.pedidos_envios SET estado = %s, estado_em = %s,
                              erro = CASE WHEN %s = 'falhou' THEN %s ELSE erro END WHERE id = %s""",
                    (novo, agora, novo, erro or "a Meta não entregou", r["id"]))


# ── a CONVERSA (D4): o pedido que o comprador recebeu ──────────────────────────────────────────

def recente(con, wa_id: str, agora: datetime):
    """O pedido mais recente que saiu a este numero nos ultimos 7 dias, ou None. So conta o que SAIU (o que
    falhou ou nao foi mandado nao e assunto de conversa)."""
    numero = com_nove(so_digitos(wa_id or ""))
    if not numero:
        return None
    return con.execute("""SELECT * FROM atendimento.pedidos_envios
                           WHERE para_whatsapp = %s AND estado IN ('enviada', 'entregue', 'lida')
                             AND enviado_em > %s
                           ORDER BY enviado_em DESC LIMIT 1""",
                       (numero, agora - timedelta(days=DIAS_DA_CONVERSA))).fetchone()


def com_pedido(d: dict, ped) -> dict:
    """O cliente do cadastro (`interesse.do_cadastro`) com o pedido que recebeu. Quem cuida passa a ser o VENDEDOR
    DO PEDIDO (a mudanca e com ele, D4); sem o WhatsApp dele, fica quem a agenda ja dava."""
    d = dict(d)
    d["pedido"] = dict(ped)
    w = so_digitos(ped["vendedor_whatsapp"] or "")
    if w:
        d.update(responsavel_nome=ped["vendedor_nome"] or "", responsavel_whatsapp=w, canal="pedido",
                 destino_nome="")
    return d


RESUMO_FICHA = "olivia: ficha de mudança no pedido"


def texto_da_ficha(d: dict, o_que: str, escreveu: str, numero: str) -> str:
    p = d["pedido"]
    n = so_digitos(numero or "")
    return "\n".join([
        "*Pedido %s: o comprador quer mudar* (conversa com a OlivIA)" % p["numero_pedido"],
        "Cliente: %s" % (p["cliente_nome"] or d.get("nome") or "—"),
        "Quem falou: %s" % (p["contato_nome"] or "o comprador"),
        "Quer mudar: %s" % o_que,
        "Escreveu: \"%s\"" % " ".join((escreveu or "").split())[:400],
        "O pedido não foi mudado: confirme com ele.",
        ("Conversar com ele: https://wa.me/%s" % n) if n else "Sem número de WhatsApp na conversa."])


def linha_da_ficha(d: dict, o_que: str, escreveu: str, numero: str) -> str:
    """A ficha numa linha so, para a variavel do `olivia_resumo` (fora da janela), como `interesse.linha_da_ficha`."""
    from .interesse import LINHA_ATE
    from .lead import limpo, telefone
    p = d["pedido"]
    n = so_digitos(numero or "")
    fim = ("conversar com ele: https://wa.me/%s (telefone %s)." % (n, telefone(numero))) if n else "sem número."
    corpo = limpo("pedido %s, o comprador quer mudar: %s; cliente: %s; escreveu: %s; o pedido não foi mudado" % (
        p["numero_pedido"], o_que, p["cliente_nome"] or "—", escreveu or "—"), LINHA_ATE - len(fim) - 2)
    return limpo(corpo + "; " + fim, LINHA_ATE)


def mandar_ficha(con, saida, d: dict, conversa, numero: str, o_que: str, escreveu: str, agora: datetime) -> bool:
    """A ficha da mudanca ao vendedor do pedido (D4). True: a Meta aceitou. NUNCA levanta. Dentro da janela de 24 h
    vai em texto; fora, pelo modelo do resumo da OlivIA, como a ficha da carteira (`interesse.mandar`)."""
    from .interesse import USO_DO_MODELO
    from .envio import janela_aberta
    para = so_digitos(d.get("responsavel_whatsapp") or "")
    if not para or com_nove(para) == com_nove(numero or ""):
        print("pedido: ficha de mudanca sem destino (conversa %s)" % conversa["id"], flush=True)
        return False
    try:
        if janela_aberta(con, para, agora):
            como, w = "texto", saida.texto(para, texto_da_ficha(d, o_que, escreveu, numero))
        else:
            m = modelo_do_uso(con, USO_DO_MODELO)
            if not m:
                print("pedido: ficha de mudanca: nenhum modelo ativo para %s" % USO_DO_MODELO, flush=True)
                return False
            como, w = "modelo", saida.modelo(para, m["nome"], m["idioma"], [linha_da_ficha(d, o_que, escreveu, numero)])
    except Exception as falha:   # noqa: BLE001 -- a ficha nunca derruba a conversa
        print("pedido: ficha de mudanca nao saiu: %s" % type(falha).__name__, flush=True)
        return False
    if not w:
        return False
    con.execute("INSERT INTO atendimento.enviadas (wamid, conversa_id, para, tipo, resumo) VALUES (%s, %s, %s, %s, %s)",
                (w, conversa["id"], para, como, RESUMO_FICHA))
    return True
