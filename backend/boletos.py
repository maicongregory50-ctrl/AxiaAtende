"""#1952: o BOLETO que quem e de fora manda em PDF ao WhatsApp da empresa. Ele e guardado no ERP depois do
antivirus e da conferencia de conteudo, e lido POR CODIGO, sem modelo (D6). Nenhuma IA abre o arquivo neste
caminho.
Spec: C:\\AxiaGestao\\docs\\specs\\2026-11-27-boleto-recebido-pelo-whatsapp.md (D7, D8). Plano: ...-plano.md
(passos 8 a 10).

DOIS PROCESSOS, como no #1528 (`arquivo_volta` + `pendencias_erp`):
- o RECEPCIONISTA (Meta e banco, nunca o ERP): `tratar` toma o PDF, confere os limites ANTES de baixar,
  baixa para o transito, responde "Recebi o arquivo, estou conferindo"; `mandar` (a volta do minuto) diz a
  confirmacao, a recusa ou o vencimento, e devolve a mensagem original a corrente quando ela nao e boleto ou
  quando o ERP passou de 10 minutos sem veredito;
- as TELAS (o unico com o segredo do ERP): `levar` manda cada copia a POST /boletos-recebidos/whatsapp e
  grava o veredito.

QUEM ENTRA: com a chave `boletos.receber` ligada (ausente = desligada), documento PDF, de quem NAO e da casa
(o cadastro de internos, com ou sem a chave deles: a equipe usa o botao da tela). #2052 (D10): quem E da casa
entra tambem, SO quando o motor chama com `casa=True` (o modo casa da OlivIA ligado); a linha guarda o nome em
`da_casa`, os tetos de quantidade nao valem para ela (so os 10 MB), e o ERP recebe `encaminhado_por`. A conversa de vaga ja foi
tomada antes, por `vaga.tratar`. Chave desligada: nada aqui roda, e o PDF de fora segue o caminho de hoje.

A VOLTA A CORRENTE (D7) e um evento sintetico em `eventos_meta` (o molde do audio transcrito, `audio.py`),
com o MESMO wamid: o recepcionista o processa como sempre, e `tratar` o reconhece pelo wamid que ja esta no
transito e deixa passar. Assim a OlivIA, o portao e o resto da corrente o recebem sem caminho novo.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timedelta
from pathlib import Path

from psycopg.types.json import Jsonb

from .envio import com_nove

MAX_BYTES = 10 * 1024 * 1024      # D8
TETO_NUMERO_DIA = 5               # D8: por numero, por dia
TETO_DIA = 50                     # D8: no total, por dia
SEM_VEREDITO = timedelta(minutes=10)   # D7: depois disso a mensagem segue para a OlivIA
# <campo_pasta>\boletos_transito, posta pelo recepcionista ao subir. NAO em `envios`: la o LocalService (a conta do
# recepcionista) so le (#971), e o download dava 'Acesso negado' -- visto no #1528 em 17/11. As telas (LocalSystem)
# leem e apagam a copia.
PASTA: Path | None = None

CONFERINDO = "Recebi o arquivo, estou conferindo."
CONFIRMADO = "Recebi o boleto%s. Obrigado!"
GRANDE = "Não aceitei '%s': passou de 10 MB."
TETO_DO_NUMERO = "Não aceitei '%s': por aqui recebo até 5 arquivos por dia. Mande de novo amanhã, por favor."
TETO_GERAL = "Não consegui receber '%s' agora. Mande de novo amanhã, por favor."
NAO_BAIXOU = "Não consegui receber '%s'. Mande de novo, por favor."
RECUSA = "Não aceitei '%s': %s."
VENCIDO = "Não consegui conferir o arquivo '%s'. Mande de novo mais tarde, por favor."
# #2052: a confirmacao a quem e da casa diz onde o boleto ficou e quem confirma (spec, Manual de uso)
CONFIRMADO_CASA = "Recebi o boleto%s. Está na caixa Boletos recebidos do sistema, para o Financeiro confirmar."


# #2052 (D11): o lugar para os outros tipos. Cada identificador diz o que reconhece, a rota do ERP, a frase de
# confirmacao e quem pode mandar. Nesta etapa, so o boleto, e "quem pode mandar" e qualquer um da casa. Folha e
# rescisao, quando entrarem, trazem a propria regra (dado pessoal de colega: so quem tem a permissao de Pessoal).
IDENTIFICADORES = (
    {"tipo": "boleto", "reconhece": "documento PDF", "rota": "POST /boletos-recebidos/whatsapp",
     "frase": "frase_do_boleto", "quem_pode": "qualquer um da casa"},
)


def _ajuste(con, chave, padrao):
    r = con.execute("SELECT valor FROM atendimento.ajustes WHERE chave = %s", (chave,)).fetchone()
    return padrao if r is None else r["valor"]


def ligado(con) -> bool:
    return _ajuste(con, "boletos.receber", False) is True


def _e_pdf(d) -> bool:
    mime = (d.mime or "").split(";")[0].strip().lower()
    return mime == "application/pdf" or (d.nome_arquivo or "").lower().endswith(".pdf")


def _dizer(con, saida, para, texto, resumo):
    w = saida.texto(para, texto)
    con.execute("INSERT INTO atendimento.enviadas (wamid, para, tipo, resumo) VALUES (%s, %s, 'texto', %s)",
                (w, para, resumo[:200]))


def _moeda(v) -> str:
    s = "%.2f" % float(v)
    inteiro, cent = s.split(".")
    grupos = []
    while len(inteiro) > 3:
        grupos.insert(0, inteiro[-3:])
        inteiro = inteiro[:-3]
    grupos.insert(0, inteiro)
    return ".".join(grupos) + "," + cent


def frase_do_boleto(veredito: dict, da_casa: bool = False) -> str:
    partes = ""
    if veredito.get("valor") is not None:
        partes += " de R$ %s" % _moeda(veredito["valor"])
    if veredito.get("vencimento"):
        a, m, d = veredito["vencimento"][:10].split("-")
        partes += ", com vencimento em %s/%s/%s" % (d, m, a)
    return (CONFIRMADO_CASA if da_casa else CONFIRMADO) % partes


# ── 1. o recepcionista: tomar o PDF ──────────────────────────────────────────────────────────────

def tratar(con, saida, e, agora: datetime, casa: bool = False) -> bool:
    """True quando o PDF foi tomado (nada mais deve trata-lo). False: segue o caminho de hoje. `casa` (#2052): o
    motor chama assim so com o modo casa ligado, para quem e da casa."""
    d = getattr(e, "documento", None)
    if d is None or not _e_pdf(d) or not ligado(con):
        return False
    from . import internos
    quem = internos.quem_e(con, e.pessoa.wa_id)
    if quem is not None and not casa:
        return False                      # da casa sem o modo casa: o caminho de hoje (a logo)
    if quem is None and casa:
        return False
    da_casa = ((quem.get("nome") or "").strip() or "alguém da casa")[:120] if quem is not None else None
    if con.execute("SELECT 1 FROM atendimento.boletos_transito WHERE wamid = %s", (e.wamid,)).fetchone():
        return False                      # a volta a corrente (D7): ja passou por aqui
    para = e.pessoa.para
    nome = (Path((d.nome_arquivo or "").replace("\\", "/")).name or "boleto.pdf")[:200]
    dia = agora - timedelta(hours=24)
    n_numero = 0 if da_casa else con.execute(
        "SELECT count(*) AS n FROM atendimento.boletos_transito WHERE wa_id = %s AND criado_em > %s",
        (e.pessoa.wa_id, dia)).fetchone()["n"]
    if n_numero >= TETO_NUMERO_DIA:
        _dizer(con, saida, para, TETO_DO_NUMERO % nome, "boleto: teto do numero")
        return True
    n_dia = 0 if da_casa else con.execute(   # D10 do #2052: o teto do dia conta so quem e de fora
        "SELECT count(*) AS n FROM atendimento.boletos_transito WHERE criado_em > %s AND da_casa IS NULL",
        (dia,)).fetchone()["n"]
    if n_dia >= TETO_DIA:
        _dizer(con, saida, para, TETO_GERAL % nome, "boleto: teto do dia")
        return True
    try:
        tamanho = saida.tamanho_da_midia(d.id)
    except Exception:  # noqa: BLE001 -- sem o tamanho declarado, confere-se o real depois de baixar
        tamanho = None
    if tamanho and tamanho > MAX_BYTES:
        _dizer(con, saida, para, GRANDE % nome, "boleto: grande")
        return True
    if PASTA is None:
        raise RuntimeError("boletos.PASTA nao foi posta pelo recepcionista")
    PASTA.mkdir(parents=True, exist_ok=True)
    destino = PASTA / (uuid.uuid4().hex + ".pdf")
    try:
        dados = Path(saida.baixar(d.id, destino)).read_bytes()
    except Exception as falha:  # noqa: BLE001 -- a Meta nao entregou: a pessoa manda de novo
        print("boletos: baixar %s: %s" % (d.id, falha), flush=True)
        destino.unlink(missing_ok=True)
        _dizer(con, saida, para, NAO_BAIXOU % nome, "boleto: nao baixou")
        return True
    if not dados or len(dados) > MAX_BYTES:
        destino.unlink(missing_ok=True)
        _dizer(con, saida, para, GRANDE % nome, "boleto: grande")
        return True
    con.execute("""INSERT INTO atendimento.boletos_transito (wamid, wa_id, para, nome, media_id, caminho, tamanho,
                                                              sha256, criado_em, da_casa)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (e.wamid, e.pessoa.wa_id, para, nome, d.id, str(destino), len(dados),
                 hashlib.sha256(dados).hexdigest(), agora, da_casa))
    _dizer(con, saida, para, CONFERINDO, "boleto: conferindo")
    return True


# ── 2. o recepcionista: a volta do minuto ────────────────────────────────────────────────────────

def _devolver_a_corrente(con, b) -> bool:
    """O evento sintetico com a mensagem original (D7). Sem o aviso da Meta, nada a devolver."""
    ev = con.execute("SELECT bsuid, corpo FROM atendimento.eventos_meta WHERE chave_meta = %s",
                     (b["wamid"],)).fetchone()
    if ev is None:
        print("boletos: o aviso de %s sumiu de eventos_meta; nada volta a corrente" % b["wamid"], flush=True)
        return False
    con.execute("""INSERT INTO atendimento.eventos_meta (chave_meta, tipo, bsuid, corpo)
                   VALUES (%s, 'mensagem', %s, %s) ON CONFLICT (chave_meta) DO NOTHING""",
                (b["wamid"] + ":boleto", ev["bsuid"], json.dumps(ev["corpo"] or {})))
    return True


def mandar(con, saida, agora: datetime) -> int:
    """Roda mesmo com a chave desligada: o que ja estava no caminho termina (ROLLBACK_PLAN 1)."""
    feitas = 0
    for b in con.execute("""SELECT * FROM atendimento.boletos_transito
                             WHERE (olivia_em IS NULL AND (estado IN ('nao_boleto', 'nao_lido')
                                                           OR (estado = 'baixado' AND criado_em < %s)))
                                OR (avisado_em IS NULL AND estado IN ('boleto', 'recusado', 'vencido'))
                             ORDER BY id""", (agora - SEM_VEREDITO,)).fetchall():
        if b["olivia_em"] is None and b["estado"] in ("nao_boleto", "nao_lido", "baixado"):
            _devolver_a_corrente(con, b)
            con.execute("UPDATE atendimento.boletos_transito SET olivia_em = %s WHERE id = %s", (agora, b["id"]))
            feitas += 1
            continue
        v = b["veredito"] or {}
        if b["estado"] == "boleto":
            frase, resumo = frase_do_boleto(v, da_casa=bool(b.get("da_casa"))), "boleto: confirmado"
        elif b["estado"] == "recusado":
            frase = RECUSA % (b["nome"], (v.get("texto") or "não foi aceito").rstrip("."))
            resumo = "boleto: recusado"
        else:
            frase, resumo = VENCIDO % b["nome"], "boleto: vencido"
        try:
            _dizer(con, saida, b["para"], frase, resumo)
        except Exception as falha:  # noqa: BLE001 -- tenta na volta seguinte
            print("boletos: frase do %d: %s" % (b["id"], falha), flush=True)
            continue
        con.execute("UPDATE atendimento.boletos_transito SET avisado_em = %s WHERE id = %s", (agora, b["id"]))
        feitas += 1
    return feitas


# ── 3. as telas: levar ao ERP ────────────────────────────────────────────────────────────────────

def _apagar(caminho) -> None:
    if caminho:
        Path(caminho).unlink(missing_ok=True)


ESTADO_DO_VEREDITO = {"boleto": "boleto", "nao_lido": "nao_lido", "descartado": "nao_boleto"}


def levar(cfg, agora: datetime, enviar=None, token=None) -> dict:
    """Cada copia no transito vai ao ERP. Roda mesmo com a chave desligada (o que ja estava no caminho
    termina). Os prazos sao os do #1528: 1 h sem antivirus, 24 h com o ERP fora."""
    from . import erp
    from .banco import conexao
    from .pendencias_erp import ESPERA_ANTIVIRUS, ESPERA_ERP
    enviar = enviar or erp.boleto_recebido
    with conexao(cfg) as con:
        transito = [dict(r) for r in con.execute(
            "SELECT * FROM atendimento.boletos_transito WHERE estado = 'baixado' ORDER BY id").fetchall()]
    if not transito:
        return {}
    if token is None:
        if not cfg.erp_agente or not cfg.erp_segredo:
            return {"erro": "a ligação com o ERP não está ligada"}
        try:
            token = erp._token(cfg)
        except Exception:  # noqa: BLE001 -- o ERP fora: tenta na volta seguinte
            return {"erro": "o ERP não respondeu"}
    contas = {"aceitos": 0, "recusados": 0, "sem_antivirus": 0, "erp_fora": 0}

    def marcar(b, estado, veredito, apagar=True):
        if apagar:
            _apagar(b["caminho"])
        with conexao(cfg) as con:
            con.execute("""UPDATE atendimento.boletos_transito
                              SET estado = %s, veredito = %s, levado_em = %s, caminho = %s, tentativas = tentativas + 1
                            WHERE id = %s""",
                        (estado, Jsonb(veredito), agora, None if apagar else b["caminho"], b["id"]))

    for b in transito:
        if not b["caminho"] or not Path(b["caminho"]).is_file():
            marcar(b, "recusado", {"motivo": "sumiu", "texto": "o arquivo se perdeu no caminho"})
            contas["recusados"] += 1
            continue
        try:
            # #2052 (D12): o boleto da casa diz ao ERP quem encaminhou
            extra = {"encaminhado_por": b["da_casa"]} if b.get("da_casa") else {}
            r = enviar(cfg, token, com_nove(b["wa_id"]), b["caminho"], b["nome"], **extra)
        except erp.SemAntivirus as x:
            contas["sem_antivirus"] += 1
            desde = b["av_desde"] or agora
            if agora - desde > ESPERA_ANTIVIRUS:
                marcar(b, "vencido", {"motivo": "antivirus_expirou", "texto": x.texto})
            else:
                with conexao(cfg) as con:
                    con.execute("UPDATE atendimento.boletos_transito SET av_desde = %s, tentativas = tentativas + 1 "
                                "WHERE id = %s", (desde, b["id"]))
            continue
        except erp.ArquivoRecusado as x:
            marcar(b, "recusado", {"motivo": x.motivo, "texto": x.texto})
            contas["recusados"] += 1
            continue
        except erp.ErpRecusou as x:
            marcar(b, "recusado", {"motivo": "erp", "texto": str(x)[:200]})
            contas["recusados"] += 1
            continue
        except erp.ErpIndisponivel as x:
            print("boletos: %d: %s" % (b["id"], x), flush=True)
            contas["erp_fora"] += 1
            if agora - b["criado_em"] > ESPERA_ERP:
                marcar(b, "vencido", {"motivo": "erp_fora", "texto": str(x)[:200]})
            continue
        marcar(b, ESTADO_DO_VEREDITO.get(r.get("veredito"), "nao_boleto"), r)
        contas["aceitos"] += 1
    return contas
