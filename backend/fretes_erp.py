"""#2128: os FRETES LIBERADOS do ERP para a OlivIA. Spec e plano: docs/specs/2026-12-04-olivia-le-os-fretes-liberados*.md.
A porta do ERP e o #2416 (GET /logistica/agente/fretes-liberados, atividade LOG.OFR).

No molde do relatorio de produtos (#2147), com uma diferenca: a pergunta e de conversa ("tem carga de Buri pra
Cunha Pora?"), entao em vez de pedido e volta ha uma COPIA.

1. **As TELAS** (`volta`, a cada minuto, so com `olivia.ve_fretes` ligada): buscam a lista no ERP e trocam a
   copia inteira numa transacao. O ERP fora mantem a copia anterior, com a hora.
2. **O RECEPCIONISTA** (a ferramenta `ver_fretes`): le a copia e devolve o TEXTO que vai ao modelo. O recepcionista,
   que a internet alcanca, nao le o ERP (#971): le so esta tabela.

O VALOR ANTT NAO VAI AO MODELO (decisao do dono, 04/12: "pode ler o valor para deixar pronto o degrau, mas nao pode
falar na etapa 1"). Ele e copiado e fica fora de `texto`. O numero inteiro do frete tambem nao vai (vai "carga 189", etapa 2): o filtro de saida
recusaria "FRT-2026-0189" (numero de 5+ digitos) e o transportador nao precisa dele.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from . import erp
from . import motor
from .banco import conexao

AJUSTE = "olivia.ve_fretes"
AJUSTE_COPIA = "fretes.copiado_em"
INTERVALO_SEGUNDOS = 60
VELHA = timedelta(minutes=10)
MAX_PRODUTOS = 4

SEM_LISTA = ("Não consigo conferir a lista de cargas agora. Não confirme nem negue a carga: ofereça o botão do "
             "setor de Fretes para a pessoa falar com quem atende.")
NENHUMA = ("Nenhuma carga liberada agora. Diga que essa carga não está aberta conosco agora e ofereça o botão do "
           "setor de Fretes do mesmo jeito: quem atende confere.")


def ligado(con) -> bool:
    return motor._ajuste(con, AJUSTE, False) is True


# ── as TELAS ─────────────────────────────────────────────────────────────────

def _trocar(con, fretes: list[dict]) -> None:
    con.execute("DELETE FROM atendimento.fretes_liberados")
    for f in fretes:
        con.execute(
            """INSERT INTO atendimento.fretes_liberados (numero, origem, paradas, destino, data_frete, distancia_km,
                                                         produtos, peso_kg, valor_antt, liberado_em,
                                                         entregas, bags, paletes, granel, caminhao, direcao)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (f["numero"], f.get("origem") or "", list(f.get("paradas") or []), f.get("destino") or "",
             f.get("data_frete"), f.get("distancia_km"), list(f.get("produtos") or []), f.get("peso_kg"),
             f.get("valor_antt"), f["liberado_em"],
             # #2423 (etapa 2): a carga em numeros; o ERP sem ela manda nada, e fica nulo
             f.get("entregas"), f.get("bags"), f.get("paletes"), bool(f.get("granel")), f.get("caminhao") or "",
             # #2491: a coleta (entrada) também vem; o ERP sem a direção manda só saída
             "ENTRADA" if f.get("direcao") == "ENTRADA" else "SAIDA"))
    con.execute("""INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, to_jsonb(now()::text))
                   ON CONFLICT (chave) DO UPDATE SET valor = excluded.valor, atualizado_em = now()""", (AJUSTE_COPIA,))


def volta(cfg, buscar=erp.fretes_liberados, token=erp.token_do_relatorio) -> dict:
    """Uma volta das TELAS. {"fretes": n} ou {"erro": motivo}; desligada, {"desligada": True} e nada muda."""
    with conexao(cfg) as con:
        if not ligado(con):
            return {"desligada": True}
    if not cfg.erp_segredo:
        return {"erro": "a ligação com o ERP não está ligada"}
    try:
        fretes = buscar(cfg, token(cfg))
    except erp.ErpIndisponivel as e:
        return {"erro": str(e)}
    with conexao(cfg) as con:
        _trocar(con, fretes)
    return {"fretes": len(fretes)}


def laco(cfg, parar) -> None:
    """O laco das TELAS (main.py), a cada minuto. Nunca derruba as telas."""
    while True:
        try:
            r = volta(cfg)
            if "erro" in r:
                print("fretes: %s" % r["erro"], flush=True)
        except Exception as falha:  # noqa: BLE001
            print("fretes: %s" % type(falha).__name__, flush=True)
        try:   # #2520 (D7): os fretes em andamento, na mesma volta e em tentativa propria
            from . import fretes_andamento
            r = fretes_andamento.volta(cfg)
            if "erro" in r:
                print("fretes em andamento: %s" % r["erro"], flush=True)
        except Exception as falha:  # noqa: BLE001
            print("fretes em andamento: %s" % type(falha).__name__, flush=True)
        if parar.wait(INTERVALO_SEGUNDOS):
            return


# ── o RECEPCIONISTA: o texto da ferramenta ───────────────────────────────────

_CLASSE = re.compile(r"\s+S\d\b.*$|\s+\d{2}/\d{2}\s*$", re.IGNORECASE)   # "... S2 25/25": a classe e a safra


def _produto(nome: str) -> str:
    """"SEMENTES DE CENTEIO IPR 89 S2 25/25" -> "sementes de centeio IPR 89": sem a classe e a safra (o transportador
    nao precisa, e "25/25" so confunde)."""
    n = _CLASSE.sub("", (nome or "").strip())
    return " ".join(p if any(c.isdigit() for c in p) or len(p) <= 3 and p.isupper() and p not in ("DE", "DA", "DO")
                    else p.lower() for p in n.split())


def _peso(kg) -> str:
    if kg is None:
        return ""
    kg = float(kg)
    if kg >= 1000:
        t = round(kg / 1000)
        return "cerca de %d tonelada%s" % (t, "" if t == 1 else "s")
    return "cerca de %d kg" % round(kg)


def referencia(numero: str) -> str:
    """#2128 etapa 2: "carga 189" para FRT-2026-0189 -- o numero sem o ano e sem zeros. Estavel entre as copias, e
    passa no filtro de saida (menos de 5 digitos). A ficha ao Benedito leva o numero inteiro."""
    final = (numero or "").rsplit("-", 1)[-1].lstrip("0") or (numero or "?")
    return "carga %s" % final


def referencias(con) -> dict:
    """{"carga 189": linha da copia} -- o enum fechado da ferramenta anotar_proposta_frete."""
    return {referencia(f["numero"]): dict(f) for f in con.execute(
        "SELECT * FROM atendimento.fretes_liberados ORDER BY data_frete NULLS LAST, liberado_em").fetchall()}


def resumo(f: dict) -> str:
    """A rota e a data, para a ficha (congeladas na proposta)."""
    r = "%s → %s" % (f.get("origem") or "?", f.get("destino") or "?")
    if f.get("data_frete"):
        r += ", %s" % f["data_frete"].strftime("%d/%m")
    return r


def _linha(i: int, f: dict) -> str:
    rota = "de %s para %s" % (f["origem"] or "(origem não informada)", f["destino"] or "(destino não informado)")
    meio = [c for c in (f["paradas"] or []) if c and c not in (f["destino"], f["origem"])]
    if meio:
        rota += ", passando por " + ", ".join(meio)
    if f.get("direcao") == "ENTRADA":
        # #2491: a coleta -- buscar na lavoura ou no fornecedor e trazer até a nossa unidade
        rota = "coleta " + rota + " (buscar e trazer até a nossa unidade)"
    partes = [rota]
    if f["data_frete"]:
        partes.append("carregamento em %s" % f["data_frete"].strftime("%d/%m"))
    produtos = [_produto(p) for p in (f["produtos"] or [])]
    if produtos:
        partes.append(", ".join(produtos[:MAX_PRODUTOS]) + (" e outros" if len(produtos) > MAX_PRODUTOS else ""))
    if f["peso_kg"] is not None:
        partes.append(_peso(f["peso_kg"]))
    # #2423 (etapa 2): a carga em numeros, quando o ERP a manda
    if f.get("entregas"):
        partes.append("%d entrega%s" % (f["entregas"], "" if f["entregas"] == 1 else "s"))
    volumes = [("%d big bag%s" % (f["bags"], "" if f["bags"] == 1 else "s")) if f.get("bags") else "",
               ("%d palete%s de sacaria" % (f["paletes"], "" if f["paletes"] == 1 else "s")) if f.get("paletes") else "",
               "granel" if f.get("granel") else ""]
    if any(volumes):
        partes.append(" e ".join(v for v in volumes if v))
    if f.get("caminhao"):
        partes.append("caminhão sugerido: %s" % f["caminhao"])
    if f["distancia_km"]:
        # #2491: o ERP manda a distância de ESTRADA (a linha reta saiu, dono 08/12)
        partes.append("cerca de %d km de estrada" % round(float(f["distancia_km"])))
    return "- %s: %s." % (referencia(f["numero"]).capitalize() if f.get("numero") else "Carga %d" % i,
                           "; ".join(partes))


def texto(con, agora: datetime | None = None) -> str:
    """O que `ver_fretes` devolve ao modelo. Sem valor ANTT e sem numero do frete (ver o cabecalho)."""
    agora = agora or datetime.now(timezone.utc)
    copia = con.execute("SELECT atualizado_em FROM atendimento.ajustes WHERE chave = %s AND valor <> 'null'::jsonb",
                        (AJUSTE_COPIA,)).fetchone()
    if not copia or agora - copia["atualizado_em"] > VELHA:
        return SEM_LISTA
    fretes = con.execute(
        """SELECT numero, origem, paradas, destino, data_frete, distancia_km, produtos, peso_kg,
                  entregas, bags, paletes, granel, caminhao, direcao
             FROM atendimento.fretes_liberados ORDER BY data_frete NULLS LAST, liberado_em""").fetchall()
    if not fretes:
        return NENHUMA
    return ("CARGAS LIBERADAS PARA CARGA (a lista da Logística; confirme só o que está aqui):\n"
            + "\n".join(_linha(i, dict(f)) for i, f in enumerate(fretes, 1)))
