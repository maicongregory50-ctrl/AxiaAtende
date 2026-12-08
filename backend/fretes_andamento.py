"""#2520 (D7): a COPIA dos fretes contratados e em rota, por transportadora, para o modo logistica da OlivIA.
Spec e plano: docs/specs/2026-12-08-logistica-pela-olivia-degrau-1-a-transportadora*.md. A porta do ERP e o #2521
(GET /logistica/agente/fretes-em-andamento); o contrato dos campos esta no plano.

1. **As TELAS** (`volta`, no laco de um minuto dos fretes liberados, so com `olivia.atende_logistica` ligada):
   buscam a lista no ERP e trocam a copia inteira numa transacao. O ERP fora mantem a copia anterior, com a hora.
2. **O RECEPCIONISTA** le so esta tabela (#971: ele nao fala com o ERP), pelo `do_cadastro`.

SEM VALOR e sem documento: so o fato de o CT-e e a nota terem chegado (D5a). O nome e o celular do contato da outra
ponta so sao PEDIDOS ao ERP, e copiados, com a chave `olivia.logistica_passa_contato` ligada (D5b).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from . import erp
from .banco import conexao

AJUSTE_COPIA = "fretes_andamento.copiado_em"
VELHA = timedelta(minutes=10)
DIRECOES = ("coleta", "entrega")
SITUACOES = ("contratado", "em_rota")


def _ajuste(con, chave, padrao):
    r = con.execute("SELECT valor FROM atendimento.ajustes WHERE chave = %s", (chave,)).fetchone()
    return padrao if r is None else r["valor"]


def ligado(con) -> bool:
    from . import logistica
    return logistica.ligado(con)


def passa_contato(con) -> bool:
    from . import logistica
    return logistica.passa_contato(con)


def _doc(d) -> tuple:
    """{chegou, numero, recebido_em} -> (chegou, numero, recebido_em). None (a entrega, para a nota): (None, '', None)."""
    if not isinstance(d, dict):
        return (None, "", None)
    return (bool(d.get("chegou")), str(d.get("numero") or "").strip()[:20], d.get("recebido_em") or None)


def _linha(f: dict, com_contato: bool) -> tuple | None:
    """A linha da copia, ou None para o item fora do contrato (o ERP mandou algo que nao se entende: fica de fora)."""
    try:
        frete_id, transp = int(f["frete_id"]), int(f["transportadora_codigo"])
    except (KeyError, TypeError, ValueError):
        return None
    direcao, situacao = str(f.get("direcao") or "").lower(), str(f.get("situacao") or "").lower()
    if direcao not in DIRECOES or situacao not in SITUACOES:
        return None
    o = f.get("outra_ponta") if isinstance(f.get("outra_ponta"), dict) else {}
    try:
        outra_codigo = int(o["codigo"]) if o.get("codigo") is not None else None
    except (TypeError, ValueError):
        outra_codigo = None
    cte = _doc(f.get("cte"))
    nota = _doc(f.get("nota_outra_ponta")) if direcao == "coleta" else (None, "", None)
    k = f.get("contato_outra_ponta") if com_contato and isinstance(f.get("contato_outra_ponta"), dict) else None
    celular = "".join(c for c in str((k or {}).get("celular") or "") if c.isdigit()) if k else None
    return (frete_id, transp, str(f.get("carga") or "")[:40], direcao, situacao, str(f.get("rota") or "")[:200],
            f.get("data") or None, str(f.get("carga_numeros") or "")[:300], outra_codigo,
            str(o.get("nome") or "")[:120], str(o.get("cidade") or "")[:80], str(o.get("endereco") or "")[:200],
            bool(cte[0]), cte[1], cte[2], nota[0], nota[1], nota[2],
            (str(k.get("nome") or "")[:80] if k else None), (celular or None) if k else None)


def _trocar(con, fretes: list[dict], com_contato: bool) -> int:
    linhas = [x for x in (_linha(f, com_contato) for f in fretes) if x is not None]
    with con.transaction():
        con.execute("DELETE FROM atendimento.fretes_andamento")
        with con.cursor() as cur:
            cur.executemany(
                """INSERT INTO atendimento.fretes_andamento
                       (frete_id, transportadora_codigo, carga, direcao, situacao, rota, data, carga_numeros,
                        outra_codigo, outra_nome, outra_cidade, outra_endereco, cte_chegou, cte_numero, cte_recebido_em,
                        nota_chegou, nota_numero, nota_recebido_em, contato_nome, contato_celular)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                   ON CONFLICT (frete_id) DO NOTHING""", linhas)
        con.execute("""INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, to_jsonb(now()::text))
                       ON CONFLICT (chave) DO UPDATE SET valor = excluded.valor, atualizado_em = now()""", (AJUSTE_COPIA,))
    return len(linhas)


def volta(cfg, buscar=erp.fretes_em_andamento, token=erp.token_do_relatorio) -> dict:
    """Uma volta das TELAS. {"fretes": n} ou {"erro": motivo}; desligada, {"desligada": True} e nada muda."""
    with conexao(cfg) as con:
        if not ligado(con):
            return {"desligada": True}
        com_contato = passa_contato(con)
    if not cfg.erp_segredo:
        return {"erro": "a ligação com o ERP não está ligada"}
    try:
        fretes = buscar(cfg, token(cfg), com_contato=com_contato)
    except erp.ErpIndisponivel as e:
        return {"erro": str(e)}
    with conexao(cfg) as con:
        n = _trocar(con, fretes, com_contato)
    return {"fretes": n}


# ── o RECEPCIONISTA ──────────────────────────────────────────────────────────

def velha(con, agora: datetime | None = None) -> bool:
    """A copia nunca deu certo, ou tem mais de 10 minutos: ela diz que nao consegue conferir agora."""
    agora = agora or datetime.now(timezone.utc)
    r = con.execute("SELECT atualizado_em FROM atendimento.ajustes WHERE chave = %s AND valor <> 'null'::jsonb",
                    (AJUSTE_COPIA,)).fetchone()
    return r is None or agora - r["atualizado_em"] > VELHA


def do_cadastro(con, codigo: int | None) -> list[dict]:
    """Os fretes em andamento da transportadora deste cadastro (D6: so os dela). Os em rota primeiro."""
    if codigo is None:
        return []
    return [dict(f) for f in con.execute(
        """SELECT * FROM atendimento.fretes_andamento WHERE transportadora_codigo = %s
            ORDER BY situacao = 'em_rota' DESC, data NULLS LAST, frete_id""", (codigo,)).fetchall()]


def do_frete(con, codigo: int | None, carga: str) -> dict | None:
    """O frete `carga` ("carga 189") desta transportadora; nunca o de outra."""
    for f in do_cadastro(con, codigo):
        if f["carga"] == carga:
            return f
    return None
