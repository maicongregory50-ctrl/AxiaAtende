"""#2284: a Recepcao nova -- o que cada linha mostra.

Puro, sem banco (como `fila_envios.py` para a tela de Envios): o assunto (D5), quem atendeu (D6), como terminou
(D7), os seis sinais de atencao (D8, na hora, pela mesma `terminou_bem` do vigia: D9) e o tipo de pessoa (D4).
A rota `GET /recepcao` (rotas_telas.py) traz da conversa os campos que estas funcoes leem. Spec e planos:
docs/specs/2026-12-02-tela-de-recepcao-quem-chamou-quem-atendeu-e-o-que-pede-atencao.md e
docs/specs/2026-12-03-recepcao-entrega-2-colunas-sinais-filtros-plano.md.

Os campos da conversa (alem das colunas de `atendimento.conversas`): `olivia_falou`, `destino_nome`, `motivo`
(a chave do menu pela primeira opcao do caminho), `ramo` e `raiz` (a opcao de primeiro nivel e a raiz do menu,
pelo no atual), `curriculo`, `ficha_da_carteira`, `interesse_id`, `interesse_enviada_em`, `interesse_erro`,
`interesse_responsavel`, `interesse_culturas`, `campanha`, `lead_id`, `lead_enviada_em`, `lead_erro`,
`lead_destino`, `relatorio_estado`, `relatorio_enviado_em`, `recusada`, `falhou`.
"""
from datetime import datetime

from .desfecho import PARADA, terminou_bem
from .fila_envios import campanha_curta

#: D5 -- o ramo do menu (a opcao de primeiro nivel) e o assunto que ele e
ASSUNTO_DO_RAMO = {"comercial": "compra", "fretes": "frete", "fornecedores": "fornecedor", "trabalhe": "vaga",
                   "interna.campo": "campo"}
ASSUNTOS = ("vaga", "carteira", "compra", "fornecedor", "frete", "logistica", "cooperante", "campo", "outro")

#: D8 -- os sinais (seis, e o setimo do #2543): (rotulo, o motivo por extenso, forte). O "parou no meio" do menu e o mais fraco (cinza).
SINAIS = {
    "sem_saida": ("OlivIA sem saída", "a OlivIA conversou e a pessoa ficou sem contato, sem ficha e sem resposta final", True),
    "recusada": ("fala recusada", "a OlivIA ia dizer algo que não pode, e o sistema trocou a frase", True),
    "nao_saiu": ("algo não saiu", "uma mensagem, uma ficha ou um relatório nosso não chegou", True),
    "nao_atendido": ("não foi atendido", "respondeu Não à pesquisa, ou avaliou Ruim", True),
    "voltou_parou": ("voltou e parou", "cliente da carteira que respondeu a um envio e não continuou, sem ficha e sem relatório", True),
    "cadastro_a_conferir": ("cadastro a conferir", "a pessoa disse ser outra que não o contato do cadastro, e a conversa terminou sem ir a um setor", True),   # #2543 (D5)
    "parou_menu": ("parou no meio", "entrou no menu e não escolheu até o fim", False),
}
RELATORIO_COM_ERRO = ("falhou", "expirou", "fora_do_cadastro")
NOTA = {3: "Bom", 2: "Normal", 1: "Ruim"}
PAPEIS = ("equipe", "representante", "cliente", "produtor", "transportadora", "fornecedor")   # #2520: a transportadora


def _parada(l, agora: datetime) -> bool:
    toque = l["ultimo_toque_em"] or l["iniciada_em"]
    return toque is None or agora - toque >= PARADA


def assunto(l) -> dict:
    """D5: {codigo, rotulo}. A carteira leva a campanha curta quando a pessoa voltou de um envio (CAM-0008)."""
    ramo = l["ramo"] or l["motivo"] or ""
    if l["trabalhe"] or ramo == "trabalhe" or l["curriculo"]:
        cod = "vaga"
    elif l["situacao"] in ("imagem_recebida", "logo_recebida") or ramo == "interna.campo":
        cod = "campo"
    elif l.get("logistica"):
        cod = "logistica"   # #2520 (D13): a conversa do modo logistica
    elif l.get("cooperante"):
        cod = "cooperante"  # #2594 (D11): o produtor do anuncio de cooperantes (a ficha e a de `leads`)
    elif l["interesse_id"] or l["raiz"] == "raiz_carteira":
        cod = "carteira"
    elif l["lead_id"]:
        cod = "compra"
    else:
        cod = ASSUNTO_DO_RAMO.get(ramo, "outro")
    rotulo = cod
    if cod == "carteira" and l["campanha"]:
        rotulo = "carteira · " + campanha_curta(l["campanha"])[1]
    return {"codigo": cod, "rotulo": rotulo}


def _pessoa(l) -> str:
    """Para quem a conversa foi passada: a ficha da carteira, a ficha do produtor, ou o contato do menu."""
    if l["interesse_enviada_em"] and l["interesse_responsavel"]:
        return l["interesse_responsavel"]
    if l.get("logistica_enviada_em") and l.get("logistica_destino"):
        return l["logistica_destino"]   # #2520 (D13): a ficha de logistica a quem cuida de fretes
    if l["lead_enviada_em"] and l["lead_destino"]:
        return l["lead_destino"]
    if (l["link_em"] or l["situacao"] == "com_link") and l["destino_nome"]:
        return l["destino_nome"]
    return ""


def atendeu(l) -> dict:
    """D6: Menu ou OlivIA, e "→ <pessoa>" quando ela passou o contato ou a ficha a alguem."""
    quem = "OlivIA" if l["olivia_falou"] else "Menu"
    pessoa = _pessoa(l)
    return {"quem": quem, "pessoa": pessoa, "rotulo": quem + (" → " + pessoa if pessoa else "")}


def terminou(l, agora: datetime) -> dict:
    """D7: {codigo, rotulo}. "Em andamento" e a ultima mensagem ha menos de 30 minutos, sem desfecho ainda."""
    pessoa = _pessoa(l)
    s = l["situacao"]
    if l["relatorio_enviado_em"]:
        cod, rot = "relatorio", "relatório enviado"
    elif l["interesse_enviada_em"] or l["lead_enviada_em"] or l.get("logistica_enviada_em"):
        cod, rot = "ficha", "ficha enviada" + (" a " + pessoa if pessoa else "")
    elif l["link_em"] or s == "com_link":
        cod, rot = "contato", "recebeu o contato" + (" de " + pessoa if pessoa else "")
    elif l["curriculo"] or s == "curriculo_recebido":
        cod, rot = "curriculo", "currículo recebido"
    elif s == "imagem_recebida":
        cod, rot = "imagem", "imagem recebida"
    elif s == "logo_recebida":
        cod, rot = "imagem", "logo recebida"
    elif s == "sem_curriculo":
        cod, rot = "sem_curriculo", "sem currículo"
    elif s == "encerrada":
        cod, rot = "encerrou", "encerrou"
    elif not _parada(l, agora):
        cod, rot = "andamento", "em andamento"
    else:
        cod, rot = "parou", "parou no meio"
    return {"codigo": cod, "rotulo": rot}


def pesquisa(l) -> str:
    """D7: a resposta da pesquisa ao lado (Sim, Não, Bom, Normal, Ruim), ou ""."""
    partes = []
    if l["recebeu"] is True:
        partes.append("Sim")
    elif l["recebeu"] is False:
        partes.append("Não")
    if l["satisfacao"] in NOTA:
        partes.append(NOTA[l["satisfacao"]])
    return " · ".join(partes)


def sinais(l, agora: datetime, falhas_do_numero: int = 0) -> list[str]:
    """D8: os codigos dos sinais da linha, na ordem de SINAIS. `falhas_do_numero`: mensagens nossas a este numero
    que a Meta nao entregou no periodo (fora de conversa tambem contam)."""
    out = []
    parada = _parada(l, agora)
    if l["olivia_falou"] and parada and (l["saida"] == "sem_saida" or (l["saida"] is None and not terminou_bem(l))):
        out.append("sem_saida")
    if l["recusada"]:
        out.append("recusada")
    if (l["falhou"] or falhas_do_numero or (l["interesse_erro"] and not l["interesse_enviada_em"])
            or (l["lead_erro"] and not l["lead_enviada_em"]) or l["relatorio_estado"] in RELATORIO_COM_ERRO
            or (l.get("logistica_erro") and not l.get("logistica_enviada_em"))):
        out.append("nao_saiu")
    if l["recebeu"] is False or l["satisfacao"] == 1:
        out.append("nao_atendido")
    if (l["interesse_id"] and parada and not l["interesse_enviada_em"] and not l["relatorio_estado"]
            and not l["interesse_culturas"]):
        out.append("voltou_parou")
    if a_conferir(l) and (parada or l["situacao"] == "encerrada"):
        out.append("cadastro_a_conferir")
    if not l["olivia_falou"] and s_parou(l) and parada:
        out.append("parou_menu")
    return out


def a_conferir(l) -> str:
    """#2543 (D5): a pessoa disse ser outra e a conversa nao foi a setor nenhum (sem destino e sem ficha que saiu).
    O texto que a tela mostra no selo, ou vazio. Quem foi a um setor ja levou a linha na ficha."""
    dito = (l.get("nome_dito") or "").strip()
    if not dito or l.get("destino_id") or l.get("interesse_enviada_em") or l.get("lead_enviada_em"):
        return ""
    erp = (l.get("erp_contato_nome") or "").strip()
    if erp and erp.lower() == dito.lower():
        return ""
    return "Cadastro a conferir: o contato no ERP é %s; a pessoa diz ser %s. Corrija o contato no ERP." % (
        erp or "(sem nome)", dito)


def s_parou(l) -> bool:
    return l["situacao"] == "parou_no_meio"


def tipo(cadastro: dict | None, cadastros, candidato: bool, cooperante: bool = False) -> str:
    """D4: o tipo de pessoa. Fora do cadastro e de vaga: candidato. Fora do cadastro e da conversa de cooperante
    (#2594, D11): cooperante."""
    if cadastro:
        papeis = cadastro.get("papeis") or []
        if "logistica" in (cadastro.get("finalidades") or []) and not {"equipe", "representante"} & set(papeis):
            # #2520 (D13): o contato de logistica do cadastro
            return "transportadora" if "transportadora" in papeis else "logística"
        return next((p for p in PAPEIS if p in papeis), "cadastro sem papel")
    if cadastros and cadastros > 1:
        return "vários cadastros"
    if cooperante:
        return "cooperante"
    return "candidato" if candidato else "fora do cadastro"
