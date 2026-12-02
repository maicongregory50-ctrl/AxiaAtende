"""#2147: o RELATORIO DE PRODUTOS do cliente da carteira, do ERP ao WhatsApp dele. Spec e plano:
docs/specs/2026-12-01-olivia-envia-o-relatorio-de-produtos-ao-cliente*.md (D1 a D12). A porta do ERP e o #2148.

No molde do termo de reprovacao (`termo_erp.py`, #1542), com tres diferencas: quem pede e a OlivIA (a
ferramenta `enviar_relatorio_de_produtos`, no recepcionista); o documento vai SEM modelo, so dentro da janela de
24 h de quem pediu (fora dela o pedido expira calado); e o arquivo, que tem valores do cliente, nao fica no disco.

1. **O RECEPCIONISTA** (`pedir`, pela ferramenta): grava a linha `pedido` em `atendimento.relatorios_pedidos`.
2. **As TELAS** (`volta`, a cada minuto): buscam o PDF no ERP (agente ATENDIMENTO, CRM.REL), gravam em
   `envios_pasta\\relatorios` e marcam `pronto`; "sem compra" marca `sem_compra`; tres voltas sem o ERP marcam
   `falhou`. Devolvem ao ERP o que foi enviado (D9), expiram o que a janela deixou para tras e apagam o arquivo
   (D10: depois do envio, e em 24 h em qualquer caso). As telas nao falam com a Meta.
3. **O RECEPCIONISTA** (`mandar`, na rotina do minuto): manda o `pronto` como documento; diz a linha fixa de
   `sem_compra` e `falhou` (D6); e, em todo desfecho, poe o relatorio na ficha a quem cuida do cliente (D8).

O PDF NAO VAI AO MODELO (R7): sai do ERP para o disco e dali para a Meta. O recepcionista, que a internet
alcanca, nao le o ERP (config.py) e so le a pasta (#971).
"""
from __future__ import annotations

import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import erp
from . import interesse as interesse_mod
from . import motor
from .banco import conexao
from .envio import com_nove, janela_aberta

AJUSTE = "olivia.envia_relatorio"
INTERVALO_SEGUNDOS = 60
TENTATIVAS = 3
VIDA_DO_ARQUIVO = timedelta(hours=24)
UM_POR_DIA = timedelta(hours=24)
PASTA = "relatorios"
NOME_DO_ARQUIVO = "relatorio-de-produtos.pdf"
LEGENDA = "Relatório de produtos · %s"
RESUMO_ENVIO = "relatorio de produtos"          # em `enviadas`; nunca comeca por "portao do cliente"
RESUMO_LINHA = "relatorio de produtos: %s"
# D6: as linhas fixas
SEM_COMPRA = ("Não encontrei compras registradas nas últimas safras para montar o seu relatório. Quem cuida de "
              "você aqui na Renascer pode ajudar.")
FALHOU = "Não foi possível gerar o seu relatório agora. %s"
FALHOU_AVISADO = "Avisei quem cuida de você aqui na Renascer."
FALHOU_SEM_FICHA = "Quem cuida de você aqui na Renascer pode ajudar."
# D7: a trava de fala
A_CAMINHO = "O relatório está sendo gerado e chega aqui em instantes."
PROMETEU = re.compile(
    r"\b(?:enviei|mandei|segue|seguem|acabei de (?:enviar|mandar)|aqui esta|ja (?:enviei|mandei)|em anexo|anexei)\b"
    r"[^.!?]{0,40}\brelatorio\b"
    r"|\brelatorio\b[^.!?]{0,30}\b(?:foi enviado|foi mandado|segue|esta (?:aqui|em anexo|anexo)|em anexo)\b")
# D8: o que a ficha diz
FICHA_ENVIADO = "enviado em %s"
FICHA_NAO = {"sem_compra": "pedido; não enviado: sem compra no período",
             "falhou": "pedido; não enviado: o ERP não respondeu",
             "expirou": "pedido; não enviado: a janela de 24 h do cliente fechou antes de ficar pronto",
             # #2163: o ERP disse que o numero nao esta em nenhuma unidade do grupo (corrige-se no cadastro do ERP)
             "fora_do_cadastro": "pedido; não enviado: o número não está no cadastro das unidades"}


def ligado(con) -> bool:
    return motor._ajuste(con, AJUSTE, False) is True


def por_numero(con) -> bool:
    """#2163 (D5, D9): com a chave do grupo, o pedido ao ERP leva o numero de quem pediu, e o ERP devolve so as
    unidades em que ele esta cadastrado. Desligada: sem o numero, o grupo inteiro (como no #2147)."""
    return interesse_mod.reconhece_grupo(con)


def codigo_do_relatorio(con, d) -> int | None:
    """D2: o codigo do cadastro do cliente da conversa. O do cadastro (sem boletim), quando o numero esta em UM
    cadastro de cliente da agenda, ou (#2163, D2, com a chave) em varias unidades do MESMO grupo; o do boletim, o
    codigo do envio (a ponte abaixo)."""
    if d is None or d.get("erp_codigo") is None:
        return None
    if d.get("id") is not None:
        # PONTE ate o #2163 e o #2170 (dono, 02/12/2026, com o Boletim 2 ja na rua): quem veio pelo boletim traz o
        # cadastro que o Marketing escolheu, e o ERP devolve o grupo dele. Vale mesmo com o numero em mais de um
        # cadastro -- 5 dos 15 do primeiro lote estavam assim, todos em todas as unidades do grupo convidado. O que
        # a ponte NAO confere: numero que esta so em parte das unidades recebe o grupo inteiro. #2163 (D10): com a
        # chave do grupo, o pedido leva o numero e o ERP recorta pelas unidades dele DENTRO do grupo do envio -- o
        # buraco da ponte fecha, e o numero em mais de um grupo continua recebendo o do grupo que o convidou.
        return int(d["erp_codigo"])
    numero = com_nove(d.get("whatsapp") or "")
    if numero:
        clientes = con.execute("""SELECT * FROM atendimento.agenda WHERE numero = %s AND 'cliente' = ANY(papeis)
                                   ORDER BY codigo""", (numero,)).fetchall()
        if len(clientes) > 1 and not (interesse_mod.reconhece_grupo(con) and interesse_mod.grupo_do_numero(clientes)):
            return None
    return int(d["erp_codigo"])


def _quando(v: datetime) -> str:
    return v.astimezone(motor.FUSO).strftime("%d/%m às %H:%M")


# ── 1. o pedido (o RECEPCIONISTA, pela ferramenta) ──────────────────────────

def enviado_hoje(con, numero: str, agora: datetime):
    return con.execute("""SELECT * FROM atendimento.relatorios_pedidos WHERE numero = %s AND estado = 'enviado'
                            AND enviado_em > %s ORDER BY id DESC LIMIT 1""",
                       (com_nove(numero), agora - UM_POR_DIA)).fetchone()


def pedir(con, conversa, interesse, d, numero: str, agora: datetime) -> str:
    """D3: grava o pedido e devolve ao modelo o que dizer. Um por numero a cada 24 h; o que ja esta a caminho nao
    vira segundo pedido."""
    codigo = codigo_do_relatorio(con, d)
    if codigo is None or not ligado(con):
        return "O relatório não está disponível para este cliente. Não fale dele."
    numero = com_nove(numero)
    if enviado_hoje(con, numero, agora):
        return ("O relatório de hoje JÁ FOI enviado a esta pessoa, nesta conversa ou em outra. Diga isso numa frase, "
                "sem pedir de novo.")
    if con.execute("""SELECT 1 FROM atendimento.relatorios_pedidos WHERE numero = %s AND estado IN ('pedido', 'pronto')
                       AND pedido_em > %s""", (numero, agora - UM_POR_DIA)).fetchone():
        return "O relatório já está a caminho. Diga numa frase que ele chega aqui em instantes."
    con.execute("""INSERT INTO atendimento.relatorios_pedidos (conversa_id, interesse_id, erp_codigo, cliente_nome,
                                                             numero, pedido_em)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (conversa["id"], interesse["id"] if interesse else None, codigo,
                 " ".join((d.get("nome") or "").split())[:120], numero, agora))
    return ("Pedido registrado: o arquivo chega nesta conversa em instantes (um ou dois minutos). Diga isso numa "
            "frase curta. NÃO diga que enviou, e não leia nem explique o relatório: quem explica é quem cuida dele.")


def prometeu_sem_envio(con, numero: str, texto_sem_acento: str, agora: datetime) -> bool:
    """D7: a fala diz que o relatorio foi mandado e nao ha `enviado` para este numero nas 24 h."""
    return bool(PROMETEU.search(texto_sem_acento)) and enviado_hoje(con, numero, agora) is None


# ── 2. a volta das TELAS ────────────────────────────────────────────────────

def volta(cfg, buscar=erp.relatorio_de_produtos, devolver=erp.relatorio_enviado, token=erp.token_do_relatorio,
          agora: datetime | None = None) -> dict:
    """Uma volta das TELAS. Devolve a contagem, ou {"erro": motivo} (a limpeza do disco roda mesmo assim)."""
    agora = agora or datetime.now(timezone.utc)
    pasta = Path(cfg.envios_pasta) / PASTA
    expirados = _expirar(cfg, agora)
    apagados = limpar(cfg, pasta, agora)
    with conexao(cfg) as con:
        com_numero = por_numero(con)
        pedidos = [dict(x) for x in con.execute(
            "SELECT * FROM atendimento.relatorios_pedidos WHERE estado = 'pedido' ORDER BY id LIMIT 20").fetchall()]
        a_devolver = [dict(x) for x in con.execute(
            """SELECT * FROM atendimento.relatorios_pedidos WHERE estado = 'enviado' AND devolvido_em IS NULL
                ORDER BY id LIMIT 20""").fetchall()]
    conta = {"pedidos": len(pedidos), "prontos": 0, "sem_compra": 0, "falharam": 0, "fora_do_cadastro": 0,
             "devolvidos": 0,
             "expirados": expirados, "apagados": apagados}
    if not pedidos and not a_devolver:
        return conta
    if not cfg.erp_segredo:
        return {**conta, "erro": "a ligação com o ERP não está ligada"}
    try:
        tk = token(cfg)
    except erp.ErpIndisponivel as e:
        for p in pedidos:
            conta["falharam"] += _tentou(cfg, p, str(e), agora)
        return {**conta, "erro": str(e)}
    for p in pedidos:
        try:
            tipo, dados = buscar(cfg, tk, p["erp_codigo"], **({"numero": p["numero"]} if com_numero else {}))
        except erp.NumeroForaDoGrupo as e:   # #2163: recusa; nao se tenta de novo
            with conexao(cfg) as con:
                con.execute("""UPDATE atendimento.relatorios_pedidos SET estado = 'fora_do_cadastro', erro = %s
                                WHERE id = %s AND estado = 'pedido'""", (str(e)[:300], p["id"]))
            conta["fora_do_cadastro"] += 1
            continue
        except erp.ErpIndisponivel as e:
            print("relatorio: pedido %s: %s" % (p["id"], e), flush=True)
            conta["falharam"] += _tentou(cfg, p, str(e), agora)
            continue
        if tipo == "sem_compra":
            with conexao(cfg) as con:
                con.execute("""UPDATE atendimento.relatorios_pedidos SET estado = 'sem_compra', erro = ''
                                WHERE id = %s AND estado = 'pedido'""", (p["id"],))
            conta["sem_compra"] += 1
            continue
        try:
            pasta.mkdir(parents=True, exist_ok=True)
            caminho = pasta / ("%d-%s" % (p["id"], NOME_DO_ARQUIVO))
            caminho.write_bytes(dados)
        except OSError as e:
            conta["falharam"] += _tentou(cfg, p, "o disco recusou o arquivo: %s" % type(e).__name__, agora)
            continue
        with conexao(cfg) as con:
            con.execute("""UPDATE atendimento.relatorios_pedidos SET estado = 'pronto', arquivo = %s, pronto_em = %s,
                                  erro = '' WHERE id = %s AND estado = 'pedido'""", (str(caminho), agora, p["id"]))
        conta["prontos"] += 1
    for a in a_devolver:
        try:
            devolver(cfg, tk, a["erp_codigo"], a["enviado_em"].isoformat(), a["numero"], a["wamid"])
            sql, args = "UPDATE atendimento.relatorios_pedidos SET devolvido_em = %s WHERE id = %s", (agora, a["id"])
        except erp.ErpRecusou as e:   # o ERP leu e recusou: nao adianta mandar de novo
            sql, args = ("UPDATE atendimento.relatorios_pedidos SET devolvido_em = %s, erro = %s WHERE id = %s",
                         (agora, ("o ERP recusou o registro: %s" % e)[:300], a["id"]))
        except erp.ErpIndisponivel as e:
            print("relatorio: devolver o envio %s: %s" % (a["id"], e), flush=True)
            continue
        with conexao(cfg) as con:
            con.execute(sql, args)
        conta["devolvidos"] += 1
    return conta


def _tentou(cfg, p: dict, motivo: str, agora: datetime) -> int:
    """Uma volta sem o PDF. Na terceira, `falhou`. Devolve 1 se falhou agora."""
    with conexao(cfg) as con:
        r = con.execute("""UPDATE atendimento.relatorios_pedidos
                              SET tentativas = tentativas + 1, erro = %s,
                                  estado = CASE WHEN tentativas + 1 >= %s THEN 'falhou' ELSE estado END
                            WHERE id = %s AND estado = 'pedido' RETURNING estado""",
                        (motivo[:300], TENTATIVAS, p["id"])).fetchone()
    return 1 if r and r["estado"] == "falhou" else 0


def _expirar(cfg, agora: datetime) -> int:
    """O `pedido` ou `pronto` cuja janela de 24 h fechou nao sai mais: `expirou` (o recepcionista poe na ficha)."""
    n = 0
    with conexao(cfg) as con:
        for p in con.execute("""SELECT id, numero FROM atendimento.relatorios_pedidos
                                 WHERE estado IN ('pedido', 'pronto')""").fetchall():
            if not janela_aberta(con, p["numero"], agora):
                con.execute("""UPDATE atendimento.relatorios_pedidos SET estado = 'expirou',
                                      erro = 'a janela de 24 h fechou antes do envio' WHERE id = %s""", (p["id"],))
                n += 1
    return n


def limpar(cfg, pasta: Path, agora: datetime) -> int:
    """D10: o arquivo de linha que nao esta `pronto` sai do disco (e a coluna fica vazia); e qualquer arquivo da
    pasta com mais de 24 h. So as TELAS apagam: o recepcionista so le a pasta (#971)."""
    n = 0
    with conexao(cfg) as con:
        for p in con.execute("""SELECT id, arquivo FROM atendimento.relatorios_pedidos
                                 WHERE arquivo <> '' AND estado <> 'pronto'""").fetchall():
            try:
                Path(p["arquivo"]).unlink(missing_ok=True)
                con.execute("UPDATE atendimento.relatorios_pedidos SET arquivo = '' WHERE id = %s", (p["id"],))
                n += 1
            except OSError as e:
                print("relatorio: apagar o arquivo %s: %s" % (p["id"], type(e).__name__), flush=True)
    if pasta.is_dir():
        # a idade do arquivo e a do relogio (o mtime e real), nao a do `agora` da volta
        limite = time.time() - VIDA_DO_ARQUIVO.total_seconds()
        for f in pasta.glob("*.pdf"):
            try:
                if f.stat().st_mtime < limite:
                    f.unlink()
                    n += 1
            except OSError:
                pass
    return n


# ── 3. o envio (o RECEPCIONISTA, na rotina do minuto) ───────────────────────

def mandar(con, saida, agora: datetime | None = None) -> int:
    """Manda o `pronto` com a janela aberta; diz a linha fixa do `sem_compra`/`falhou`; poe todo desfecho na
    ficha. Desligada a chave, nada sai (os pedidos expiram com a janela). Devolve quantos documentos sairam."""
    if not ligado(con):
        return 0
    agora = agora or datetime.now(timezone.utc)
    saiu = 0
    for p in con.execute("""SELECT * FROM atendimento.relatorios_pedidos WHERE estado = 'pronto'
                             ORDER BY id LIMIT 10""").fetchall():
        try:
            if not janela_aberta(con, p["numero"], agora):
                con.execute("""UPDATE atendimento.relatorios_pedidos SET estado = 'expirou',
                                      erro = 'a janela de 24 h fechou antes do envio' WHERE id = %s""", (p["id"],))
                continue
            dados = Path(p["arquivo"]).read_bytes()
            w = saida.documento(p["numero"], dados, NOME_DO_ARQUIVO,
                                legenda=LEGENDA % (p["cliente_nome"] or "cliente"))
            if not w:
                raise RuntimeError("a Meta não aceitou o documento")
            con.execute("""UPDATE atendimento.relatorios_pedidos SET estado = 'enviado', enviado_em = %s, wamid = %s,
                                  dito_em = %s, erro = '' WHERE id = %s""", (agora, w, agora, p["id"]))
            con.execute("""INSERT INTO atendimento.enviadas (wamid, para, tipo, resumo)
                           VALUES (%s, %s, 'documento', %s) ON CONFLICT (wamid) DO NOTHING""",
                        (w, p["numero"], RESUMO_ENVIO))
            saiu += 1
            _na_ficha(con, saida, p, FICHA_ENVIADO % _quando(agora), agora)
        except Exception as falha:  # noqa: BLE001 -- um pedido nao segura o outro
            con.execute("""UPDATE atendimento.relatorios_pedidos SET estado = 'falhou', erro = %s WHERE id = %s""",
                        (("Não saiu: %s" % (str(falha)[:250] or type(falha).__name__)), p["id"]))
    for p in con.execute("""SELECT * FROM atendimento.relatorios_pedidos
                             WHERE estado IN ('sem_compra', 'falhou', 'expirou', 'fora_do_cadastro')
                               AND dito_em IS NULL
                             ORDER BY id LIMIT 10""").fetchall():
        con.execute("UPDATE atendimento.relatorios_pedidos SET dito_em = %s WHERE id = %s", (agora, p["id"]))
        avisado = _na_ficha(con, saida, p, FICHA_NAO[p["estado"]], agora)
        if p["estado"] == "expirou" or not janela_aberta(con, p["numero"], agora):
            continue   # fora da janela, nada se diz ao cliente (sem modelo de mensagem)
        frase = SEM_COMPRA if p["estado"] == "sem_compra" else FALHOU % (FALHOU_AVISADO if avisado else FALHOU_SEM_FICHA)
        try:
            w = saida.texto(p["numero"], frase)
            if w:
                con.execute("""INSERT INTO atendimento.enviadas (wamid, para, tipo, resumo)
                               VALUES (%s, %s, 'texto', %s) ON CONFLICT (wamid) DO NOTHING""",
                            (w, p["numero"], RESUMO_LINHA % p["estado"]))
        except Exception as falha:  # noqa: BLE001 -- a ficha ja foi; a linha ao cliente e o que falta
            print("relatorio: linha do pedido %s: %s" % (p["id"], type(falha).__name__), flush=True)
    return saiu


def _cliente(con, i, agora: datetime):
    """O "cliente da conversa" da linha de interesse: a linha do envio (boletim) ou o cadastro (#2129), e, se a
    agenda mudou desde a conversa, o que a propria linha de interesse guardou."""
    if i["destinatario_id"] is not None:
        return interesse_mod._destinatario(con, i["destinatario_id"])
    d = interesse_mod.do_cadastro(con, i["numero"], agora)
    if d is not None:
        return d
    return {"id": None, "origem": "cadastro", "nome": i["cliente_nome"], "erp_codigo": i["erp_codigo"],
            "contato_nome": "", "contato_setor": "", "papel": None, "whatsapp": i["numero"], "cidade": "", "uf": "",
            "responsavel_nome": i["responsavel_nome"], "responsavel_whatsapp": i["responsavel_whatsapp"],
            "canal": "", "destino_nome": "", "culturas": []}


def _na_ficha(con, saida, p, texto: str, agora: datetime) -> bool:
    """D8: o relatorio na linha de interesse, e a ficha sai de novo a quem cuida do cliente. True: saiu."""
    if p["interesse_id"] is None:
        return False
    i = con.execute("UPDATE atendimento.interesses SET relatorio = %s WHERE id = %s RETURNING *",
                    (texto, p["interesse_id"])).fetchone()
    conversa = con.execute("SELECT * FROM atendimento.conversas WHERE id = %s", (p["conversa_id"],)).fetchone()
    if i is None or conversa is None:
        return False
    return interesse_mod.mandar(con, saida, i, _cliente(con, i, agora), conversa, p["numero"], agora, "",
                                de_novo=i["enviada_em"] is not None)


# ── o vigia (D12) ───────────────────────────────────────────────────────────

def do_dia(con, desde: datetime) -> dict:
    r = con.execute("""SELECT count(*) FILTER (WHERE estado = 'enviado') AS enviados,
                              count(*) FILTER (WHERE estado = 'sem_compra') AS sem_compra,
                              count(*) FILTER (WHERE estado IN ('falhou', 'expirou', 'fora_do_cadastro'))
                                  AS com_erro
                         FROM atendimento.relatorios_pedidos WHERE pedido_em > %s""", (desde,)).fetchone()
    return {k: r[k] for k in ("enviados", "sem_compra", "com_erro")}


def laco(cfg, parar) -> None:
    """O laco das TELAS (main.py), a cada minuto. Nunca derruba as telas."""
    while True:
        try:
            r = volta(cfg)
            if "erro" in r:
                print("relatorio: %s" % r["erro"], flush=True)
        except Exception as falha:  # noqa: BLE001
            print("relatorio: %s" % type(falha).__name__, flush=True)
        if parar.wait(INTERVALO_SEGUNDOS):
            return

