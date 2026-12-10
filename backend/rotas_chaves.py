"""A TELA CHAVES (#2436): o que esta ligado e desligado no atendimento, e o botao de ligar e desligar.

Spec e plano: docs/specs/2026-12-06-painel-de-chaves*.md; manual docs/manuais/chaves.md. So no processo das
TELAS, e so para quem esta em `AXIAATENDE_CHAVES_LOGINS` (D1, no molde de Custos): para os outros, as rotas
respondem 403 e a tela nao aparece no menu.

O QUE ELA NAO FAZ, de proposito: nao muda numero nem texto (so mostra), com a excecao das fichas com `edita_na_tela`
(#2594, D8: os numeros do anuncio de cooperantes e o destino da ficha, por `chaves.editar_na_tela`); nao muda chave de ambiente (D7: a voz
da OlivIA, o porteiro e o termo de reprovacao so mudam no servidor, com arquivo e restart -- aqui o estado vem
do `/saude` do recepcionista, e nunca o arquivo); nao mostra o estado interno (cursor, marca, vigia). Ligar e
desligar passa por `chaves.mudar`, o mesmo caminho dos scripts (D6).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Body, Depends, HTTPException

from . import chaves
from .banco import conexao

DIAS_RECENTES = 7
ULTIMAS = 20


def _ler_saude(cfg) -> dict:
    import httpx
    r = httpx.get(cfg.recepcionista_url.rstrip("/") + "/saude", timeout=3.0)
    return r.json()


def _resumo(valor, limite: int = 80) -> str:
    """O valor de um numero, texto ou lista como a tela mostra: inteiro o numero; dos textos, o comeco."""
    if valor is None:
        return ""
    if isinstance(valor, bool):
        return "ligada" if valor else "desligada"
    if isinstance(valor, (int, float)):
        return ("%g" % valor).replace(".", ",")
    if isinstance(valor, list):
        texto = ", ".join(str(x.get("rotulo", x) if isinstance(x, dict) else x) for x in valor)
    elif isinstance(valor, dict):
        texto = "; ".join("%s: %s" % (k, v) for k, v in valor.items())
    else:
        texto = " ".join(str(valor).split())
    return texto if len(texto) <= limite else texto[:limite].rsplit(" ", 1)[0] + "…"


def _iso(d):
    return d.isoformat() if d else None


def montar(con, saude) -> dict:
    """O que a tela mostra. `saude` e uma funcao que devolve o `/saude` do recepcionista (ou levanta)."""
    agora = datetime.now(timezone.utc)
    recente = agora - timedelta(days=DIAS_RECENTES)
    grupos = {g: [] for g in chaves.GRUPOS}
    numeros = []
    ligadas = desligadas = mudaram = 0
    for e in chaves.estado(con):
        f = e["ficha"]
        if f.tipo == chaves.ESTADO:
            continue
        u = e["ultima"]
        if f.tipo != chaves.LIGA:
            item = {"chave": f.chave, "nome": f.nome, "faz": f.faz, "grupo": f.grupo, "tipo": f.tipo,
                    "valor": _resumo(e["valor"]), "padrao": e["padrao"], "chamado": f.chamado}
            if f.edita_na_tela:   # #2594 (D8): o valor inteiro, para o editor
                item.update(edita=True, bruto=e["valor"])
            numeros.append(item)
            continue
        quando = (u or {}).get("em") or e["atualizado_em"]
        item = {"chave": f.chave, "nome": f.nome, "faz": f.faz, "requisito": f.requisito, "chamado": f.chamado,
                "ligada": e["ligada"], "padrao": e["padrao"],
                "desde": {"em": _iso(quando), "quem": (u or {}).get("quem") or "", "por": (u or {}).get("por") or
                          ("" if e["padrao"] else "script"), "registrado": u is not None},
                "ao_ligar": f.ao_ligar, "ao_desligar": f.ao_desligar,
                "liga_so_no_servidor": f.liga_so_no_servidor, "muda_em": f.muda_em}
        grupos[f.grupo].append(item)
        if f.muda_em:
            continue   # o "Segurar tudo" e da tela Envios: aparece, mas nao conta
        if e["ligada"]:
            ligadas += 1
        else:
            desligadas += 1
        if quando and quando >= recente:
            mudaram += 1
            item["recente"] = True
    servidor = {"lido": False, "erro": "", "subiu_em": None, "chaves": []}
    try:
        s = saude()
        servidor.update(lido=True, subiu_em=s.get("subiu_em"))
    except Exception as erro:  # noqa: BLE001 -- o recepcionista fora do ar nao derruba a tela
        s = {}
        servidor["erro"] = "não consegui ler o recepcionista (%s)" % type(erro).__name__
    for a in chaves.AMBIENTE:
        v = s.get(a["saude"])
        servidor["chaves"].append({"chave": a["chave"], "nome": a["nome"], "faz": a["faz"], "chamado": a["chamado"],
                                   "estado": v if v in ("ligada", "desligada") else None})
    mudancas = []
    for r in con.execute("""SELECT chave, antes, depois, quem, por, em FROM atendimento.chaves_mudancas
                             ORDER BY em DESC, id DESC LIMIT %s""", (ULTIMAS,)):
        f = chaves.FICHAS.get(r["chave"])
        mudancas.append({"chave": r["chave"], "nome": f.nome if f else r["chave"], "antes": _resumo(r["antes"], 30),
                         "depois": _resumo(r["depois"], 30), "quem": r["quem"], "por": r["por"], "em": _iso(r["em"])})
    # #2594 (D8): os destinos ativos, para o editor do destino da ficha de cooperante
    destinos = [{"id": d["id"], "nome": d["nome"]} for d in con.execute(
        "SELECT id, nome FROM atendimento.destinos WHERE ativo AND whatsapp <> '' ORDER BY nome")]
    return {"grupos": [{"nome": g, "chaves": grupos[g]} for g in chaves.GRUPOS if grupos[g]], "destinos": destinos,
            "servidor": servidor, "numeros": numeros, "mudancas": mudancas,
            "contagem": {"ligadas": ligadas, "desligadas": desligadas, "mudaram": mudaram,
                         "servidor": len(chaves.AMBIENTE)}}


def rotas(cfg, usuario, ler_saude=None) -> APIRouter:
    r = APIRouter(dependencies=[Depends(usuario)])
    saude = ler_saude or (lambda: _ler_saude(cfg))

    def liberado(u: dict) -> bool:
        return (u.get("login") or "").lower() in cfg.chaves_logins

    def dono(u: dict = Depends(usuario)) -> dict:
        if not liberado(u):
            raise HTTPException(status_code=403, detail="a tela Chaves não está liberada para o seu usuário")
        return u

    @r.get("/chaves/permitido")
    def permitido(u: dict = Depends(usuario)):
        return {"permitido": liberado(u)}

    @r.get("/chaves")
    def ver(u: dict = Depends(dono)):
        with conexao(cfg) as con:
            return montar(con, saude)

    def _mudar(chave: str, ligar: bool, u: dict) -> dict:
        quem = u.get("nome") or u.get("login") or "?"
        with conexao(cfg) as con:
            motivo = chaves.mudar(con, chave, ligar, quem, "tela", cfg=cfg)
        if motivo:
            raise HTTPException(status_code=422, detail=motivo)
        return {"chave": chave, "ligada": ligar}

    @r.post("/chaves/{chave}/ligar")
    def ligar(chave: str, u: dict = Depends(dono)):
        return _mudar(chave, True, u)

    @r.post("/chaves/{chave}/desligar")
    def desligar(chave: str, u: dict = Depends(dono)):
        return _mudar(chave, False, u)

    @r.put("/chaves/{chave}/valor")
    def editar(chave: str, corpo: dict = Body(...), u: dict = Depends(dono)):
        """#2594 (D8): o numero ou a lista das fichas com `edita_na_tela` (hoje, as duas do cooperante)."""
        quem = u.get("nome") or u.get("login") or "?"
        with conexao(cfg) as con:
            motivo = chaves.editar_na_tela(con, chave, corpo.get("valor"), quem)
        if motivo:
            raise HTTPException(status_code=422, detail=motivo)
        return {"chave": chave}

    return r
