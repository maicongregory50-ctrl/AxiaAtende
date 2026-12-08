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
SITUACOES = ("contratado", "em_rota", "finalizado")   # #2520: o finalizado dos ultimos 7 dias


def _ajuste(con, chave, padrao):
    r = con.execute("SELECT valor FROM atendimento.ajustes WHERE chave = %s", (chave,)).fetchone()
    return padrao if r is None else r["valor"]


def ligado(con) -> bool:
    from . import logistica
    return logistica.ligado(con)


def passa_contato(con) -> bool:
    from . import logistica
    return logistica.passa_contato(con)


def _doc(d, quando: str) -> tuple:
    """O documento como o ERP o ve (#2521, D6a): None = nao chegou; {numero, recebido_em|recebida_em} = chegou.
    -> (chegou, numero, recebido_em)."""
    if not isinstance(d, dict):
        return (False, "", None)
    return (True, str(d.get("numero") or "").strip()[:20], d.get(quando) or None)


def _carga_em_numeros(f: dict) -> str:
    """O que o banner mostra (o mesmo texto dos fretes liberados), dos campos do ERP."""
    from .fretes_erp import _peso, _produto
    partes = []
    produtos = [_produto(p) for p in (f.get("produtos") or []) if p]
    if produtos:
        partes.append(", ".join(produtos[:4]) + (" e outros" if len(produtos) > 4 else ""))
    if f.get("peso_kg") is not None:
        partes.append(_peso(f["peso_kg"]))
    vol = [("%d big bag%s" % (f["bags"], "" if f["bags"] == 1 else "s")) if f.get("bags") else "",
           ("%d palete%s de sacaria" % (f["paletes"], "" if f["paletes"] == 1 else "s")) if f.get("paletes") else "",
           "granel" if f.get("granel") else ""]
    if any(vol):
        partes.append(" e ".join(v for v in vol if v))
    if f.get("caminhao"):
        partes.append("caminhão: %s" % f["caminhao"])
    return "; ".join(partes)


def _entregas(f: dict) -> str:
    """#2520 (dono, 08/12/2026): o rastreamento por entrega, como a porta o manda -- um ponto por cliente, com a
    cidade e se ja foi entregue (a assinatura). JSON, na ordem da rota."""
    import json
    pontos = []
    for p in f.get("entregas") or []:
        if not isinstance(p, dict):
            continue
        pontos.append({"ordem": p.get("ordem"), "cliente": str(p.get("cliente") or "")[:120],
                       "cidade": str(p.get("cidade") or "")[:80], "entregue": bool(p.get("entregue")),
                       "entregue_em": str(p.get("entregue_em") or "") or None})
    return json.dumps(pontos, ensure_ascii=False)


def _linha(f: dict, com_contato: bool) -> tuple | None:
    """A linha da copia, ou None para o item fora do contrato (o ERP mandou algo que nao se entende: fica de fora).
    O contrato e o da porta do #2521 como ela saiu (backend/schemas/logistica.py, FreteEmAndamento, no ERP): sem id do
    frete, a chave da copia e o numero da "carga 189"."""
    carga = str(f.get("carga") or "").strip()[:40]
    try:
        transp = int(f["transportadora"])
        frete_id = int("".join(c for c in carga if c.isdigit()))
    except (KeyError, TypeError, ValueError):
        return None
    direcao = str(f.get("direcao") or "").lower()
    situacao = str(f.get("situacao") or "").lower().replace(" ", "_")
    if direcao not in DIRECOES or situacao not in SITUACOES:
        return None
    pontas = [o for o in (f.get("outra_ponta") or []) if isinstance(o, dict)]

    def juntas(campo, ate):
        return "; ".join(dict.fromkeys(str(o.get(campo) or "").strip() for o in pontas if o.get(campo)))[:ate]
    rota = " → ".join(x for x in [f.get("origem") or "", *(f.get("paradas") or []), f.get("destino") or ""] if x)
    cte = _doc(f.get("cte"), "recebido_em")
    nota = _doc(f.get("nota"), "recebida_em") if direcao == "coleta" else (None, "", None)
    k = next((o for o in pontas if (o.get("contato_celular") or "").strip()), None) if com_contato else None
    celular = "".join(c for c in str(k.get("contato_celular") or "") if c.isdigit()) if k else None
    return (frete_id, transp, carga, direcao, situacao, rota[:200], f.get("data_frete") or None,
            _carga_em_numeros(f)[:300], None, juntas("nome", 120), juntas("cidade", 80), juntas("endereco", 200),
            cte[0], cte[1], cte[2], nota[0], nota[1], nota[2],
            (str(k.get("contato_nome") or "")[:80] if k else None), (celular or None) if k else None,
            _entregas(f), (f.get("finalizado_em") or None) if situacao == "finalizado" else None)


def _trocar(con, fretes: list[dict], com_contato: bool) -> int:
    linhas = [x for x in (_linha(f, com_contato) for f in fretes) if x is not None]
    with con.transaction():
        con.execute("DELETE FROM atendimento.fretes_andamento")
        with con.cursor() as cur:
            cur.executemany(
                """INSERT INTO atendimento.fretes_andamento
                       (frete_id, transportadora_codigo, carga, direcao, situacao, rota, data, carga_numeros,
                        outra_codigo, outra_nome, outra_cidade, outra_endereco, cte_chegou, cte_numero, cte_recebido_em,
                        nota_chegou, nota_numero, nota_recebido_em, contato_nome, contato_celular, entregas,
                        finalizado_em)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                           %s::jsonb, %s)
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
            ORDER BY CASE situacao WHEN 'em_rota' THEN 0 WHEN 'contratado' THEN 1 ELSE 2 END, data NULLS LAST,
                     frete_id""", (codigo,)).fetchall()]


def ativos(fretes: list[dict]) -> list[dict]:
    """Os contratados e em rota (o finalizado fica de fora do que se negocia e do cartao da outra ponta)."""
    return [f for f in fretes if f["situacao"] != "finalizado"]


def do_frete(con, codigo: int | None, carga: str) -> dict | None:
    """O frete `carga` ("carga 189") desta transportadora; nunca o de outra."""
    for f in do_cadastro(con, codigo):
        if f["carga"] == carga:
            return f
    return None
