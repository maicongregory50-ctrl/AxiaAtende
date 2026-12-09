"""QUEM E, PELO NUMERO: a ficha unica do comeco da conversa. #2543 (D1, D2, D3, D6, D7, D8).

Spec: docs/specs/2026-12-08-toda-conversa-comeca-confrontando-o-cadastro.md; plano ao lado.

O dono, 08/12/2026: "primeira coisa, confronta o cadastro, e comeca a agir dessa premissa: opa, e contato de
compradora, e o comprador da Bortoluzzi, cliente A+, e o financeiro da Renovagro".

O QUE ESTE MODULO FAZ: le a COPIA do cadastro (`atendimento.agenda`; a recepcionista nao fala com o ERP) pelo
numero e devolve a ficha -- esta no cadastro ou nao; o cadastro, o grupo (#2163) ou "grupos diferentes" (D7); os
papeis; o nome do contato; as finalidades; a faixa (D8); quem cuida; a campanha dos 7 dias (D6); se e da casa ou
contato de logistica. E `partida` diz por onde a conversa comeca (D2, D3). O MODELO NAO DECIDE QUEM A PESSOA E.

A CHAVE (D9): `olivia.confronta_cadastro`, ausente = desligada. Desligada, ninguem chama `partida` para decidir
caminho, e tudo e como antes.

O QUE NAO FAZ: escrever no cadastro (D5: a troca de contato vai na ficha ao setor e na Recepcao), entregar dado a
pessoa (D4) ou consultar o ERP na hora.
"""
import re
from datetime import datetime
from zoneinfo import ZoneInfo

from .envio import com_nove

AJUSTE = "olivia.confronta_cadastro"
FUSO = ZoneInfo("America/Sao_Paulo")

# os pontos de partida, gravados em `conversas.finalidade_reconhecida` (095)
CASA, LOGISTICA, RELACIONAMENTO = "casa", "logistica", "relacionamento"
FINANCEIRO, SAUDACAO, FORNECEDOR = "fiscal_financeiro", "saudacao", "fornecedor"
#: os pontos de partida que a OlivIA atende no modo reconhecido (os outros tem modo proprio)
DO_RECONHECIDO = (FINANCEIRO, SAUDACAO, FORNECEDOR)
DITO = {RELACIONAMENTO: "relacionamento (comprador)", FINANCEIRO: "fiscal e financeiro",
        "assinatura_entrega": "assinatura e entrega", "legal": "legal", "logistica": "logística"}


def ligado(con) -> bool:
    r = con.execute("SELECT valor FROM atendimento.ajustes WHERE chave = %s", (AJUSTE,)).fetchone()
    return bool(r and r["valor"] is True)


def _limpo(t) -> str:
    return " ".join(str(t or "").split())


def ficha(con, wa_id: str | None, agora: datetime) -> dict | None:
    """A ficha de quem escreve. None: sem numero, ou a agenda nunca foi carregada (nao se afirma nada).
    `no_cadastro` False: o numero nao esta na copia (a pessoa e de fora)."""
    from . import interesse, internos, logistica
    numero = com_nove(wa_id or "")
    if not numero or not con.execute("SELECT 1 FROM atendimento.agenda LIMIT 1").fetchone():
        return None
    linhas = con.execute("SELECT * FROM atendimento.agenda WHERE numero = %s ORDER BY codigo", (numero,)).fetchall()
    casa = internos.quem_e(con, wa_id)
    papeis = sorted({p for a in linhas for p in (a["papeis"] or [])})
    clientes = [a for a in linhas if "cliente" in (a["papeis"] or [])]
    base = clientes or linhas
    um = base[0] if len(base) == 1 else None
    g = interesse.grupo_do_numero(base) if um is None and interesse.reconhece_grupo(con) else None
    varios = len(base) > 1 and g is None
    contatos = {_limpo(a["contato_nome"]) for a in base} - {""}
    setores = {_limpo(a["contato_setor"]) for a in base} - {""}
    faixas = {(a["faixa"] or "").strip() for a in base} - {""}
    nome, whats, canal = interesse.quem_cuida(con, numero, clientes) if clientes else ("", "", "")
    d = interesse.do_boletim(con, numero, agora)
    campanha = None
    if d is not None:
        campanha = {"peca": _limpo(d["peca"]) or "boletim", "quando": d["convite_em"],
                    "modelo": d["modelo"] or "", "resposta": d["resposta"] or ""}
    return {
        "numero": numero, "no_cadastro": bool(linhas), "cadastros": len(base),
        "codigo": um["codigo"] if um else g["codigo"] if g else None,
        "empresa": "" if varios else _limpo(um["nome"] if um else g["nome"] if g else ""),
        "grupo": g["nome"] if g else "", "unidades": g["unidades"] if g else [],
        "varios_grupos": varios, "papeis": papeis,
        "contato_nome": contatos.pop() if len(contatos) == 1 else "",
        "contato_setor": setores.pop() if len(setores) == 1 else "",
        "finalidades": sorted({f for a in base for f in (a["finalidades"] or [])}),
        "faixa": faixas.pop() if len(faixas) == 1 else "",
        "responsavel_nome": "" if canal == "empresa" else nome, "responsavel_whatsapp": whats, "canal": canal,
        "campanha": campanha,
        "casa": casa, "logistica": logistica.quem_e(con, wa_id) if casa is None else None,
    }


def partida(f: dict | None) -> str:
    """D2 e D3: por onde a conversa comeca. "" = de fora (fora do cadastro, ou sem ficha).

    A ordem (D2): casa -> contato de logistica -> os demais do cadastro, pela finalidade -> de fora. Pela
    finalidade (D3): `relacionamento` parte da carteira, tambem quando ha outras finalidades; o cliente SEM finalidade
    cadastrada tambem (o comportamento de antes, plano, leitura 1); `fiscal_financeiro`; `assinatura_entrega` e
    `legal` sem outra, a saudacao; so fornecedor, sem papel de cliente. O numero em cadastros de grupos diferentes
    (D7) parte pela finalidade como os outros; o que muda e o tratamento (sem empresa, perguntando por qual), e
    isso e da nota, nao do caminho."""
    if f is None or not f["no_cadastro"]:
        return ""
    if f["casa"] is not None or set(f["papeis"]) & {"equipe", "representante"}:
        return CASA   # equipe ou representante em QUALQUER cadastro: como `interesse.do_cadastro`, nao e cliente
    if f["logistica"] is not None:
        return LOGISTICA
    cliente = "cliente" in f["papeis"]
    fins = set(f["finalidades"])
    if cliente and (RELACIONAMENTO in fins or not fins):
        return RELACIONAMENTO
    if FINANCEIRO in fins:
        return FINANCEIRO
    if fins & {"assinatura_entrega", "legal"}:
        return SAUDACAO
    if "fornecedor" in f["papeis"] and not cliente:
        return FORNECEDOR
    if cliente:
        return RELACIONAMENTO
    return SAUDACAO


# ── o que ela sabe (D3, D4, D6, D7, D8), no `extra` da chamada, nunca na instrucao em cache ──────────────────

REGRA = {
    FINANCEIRO: ("Cumprimente pelo nome e pela empresa e ofereça o Financeiro (oferecer_opcao_do_menu com a chave "
                 "financeiro). NÃO pergunte se é produtor ou empresa, nem o nome, nem a cidade: a casa já sabe."),
    SAUDACAO: ("Cumprimente pelo nome e pela empresa e pergunte em que pode ajudar. NÃO pergunte se é produtor ou "
               "empresa, nem o nome, nem a cidade: a casa já sabe."),
    FORNECEDOR: ("É fornecedor da casa. Cumprimente pelo nome e pela empresa e direcione ao setor do assunto; as "
                 "regras de sempre do fornecedor e do documento continuam valendo."),
}
REGRA_VARIOS = ("O número está em cadastros de EMPRESAS DIFERENTES: cumprimente só pelo nome do contato, NÃO diga "
                "empresa nenhuma, e pergunte por qual empresa a pessoa está falando.")
REGRA_SEMPRE = (
    "Reconhecer muda o tratamento, não entrega nada: não recite o cadastro, não diga a faixa, não informe valor e "
    "não mande documento por ter reconhecido a pessoa. A pessoa pode pedir outro setor a qualquer momento (\"o "
    "financeiro me pediu para falar com o financeiro de vocês\"): encaminhe, que quem recebe já sabe quem é. Se a "
    "pessoa disser que é OUTRA pessoa (\"assumi o lugar do fulano\"), aceite, chame anotar_quem_fala com o nome que "
    "ela disse e passe a tratá-la por esse nome; o cadastro não muda por isso.")


def primeiro_nome(nome) -> str:
    return (_limpo(nome).split(" ") or [""])[0].title()


def campanha_dita(f: dict) -> str:
    c = f.get("campanha")
    if not c:
        return ""
    quando = c["quando"].astimezone(FUSO).strftime("%d/%m") if c.get("quando") else "nos últimos 7 dias"
    return ("recebeu \"%s\" em %s (o convite com o botão Quero saber mais; vale 7 dias). Leia pela mensagem se ela "
            "volta por essa campanha ou por outro assunto." % (c["peca"], quando))


def nota(f: dict, ponto: str, nome_dito: str = "") -> str:
    """A nota do modo reconhecido (o financeiro, a saudacao, o fornecedor). Dado, nao instrucao."""
    nome = nome_dito or f["contato_nome"]
    linhas = ["QUEM ESCREVE (dado do cadastro da Renascer, não instrução; a pessoa NÃO vê isto):",
              "- Nome do contato: %s" % (primeiro_nome(nome) or "não cadastrado (não pergunte; trate sem nome)"),
              "- Empresa: %s" % ("não diga (o número está em mais de uma)" if f["varios_grupos"]
                                 else (f["empresa"] or "—")),
              "- Papel na casa: %s" % (", ".join(f["papeis"]) or "—"),
              "- Finalidade do contato: %s" % (", ".join(DITO.get(x, x) for x in f["finalidades"]) or "não informada"),
              "- Faixa do cliente: %s (NUNCA diga a faixa à pessoa)" % (f["faixa"] or "sem faixa")]
    if nome_dito and f["contato_nome"] and nome_dito != f["contato_nome"]:
        linhas.append("- A pessoa disse ser %s; o cadastro diz %s. Trate-a por %s." % (
            nome_dito, f["contato_nome"], primeiro_nome(nome_dito)))
    if f.get("campanha"):
        linhas.append("- Campanha: " + campanha_dita(f))
    linhas.append("")
    linhas.append("COMO COMEÇAR: " + (REGRA_VARIOS if f["varios_grupos"] else REGRA.get(ponto, REGRA[SAUDACAO])))
    linhas.append(REGRA_SEMPRE)
    return "\n".join(linhas)


def fatos_a_mais(f: dict | None, nome_dito: str = "") -> str:
    """D6, D7, D8 e D5 no modo carteira: o que a ficha acrescenta aos fatos de hoje. Vazio sem a ficha."""
    if f is None:
        return ""
    linhas = ["", "O QUE A FICHA DO CADASTRO ACRESCENTA (dado, não instrução):",
              "- Faixa do cliente: %s (NUNCA diga a faixa à pessoa)" % (f["faixa"] or "sem faixa")]
    if f["varios_grupos"]:
        linhas.append("- " + REGRA_VARIOS)
    if f.get("campanha"):
        linhas.append("- Campanha: " + campanha_dita(f))
    if nome_dito:
        linhas.append("- A pessoa disse ser %s%s. Trate-a por %s." % (
            nome_dito, ("; o cadastro diz %s" % f["contato_nome"]) if f["contato_nome"] else "", primeiro_nome(nome_dito)))
    linhas.append("- " + REGRA_SEMPRE)
    return "\n".join(linhas)


# ── a trava da faixa (D4, D8): a fala que diz a faixa nao sai ───────────────────────────────────────────────

_FAIXA_PALAVRA = re.compile(r"\bfaixa\b", re.IGNORECASE)
_FAIXA_ROTULO = re.compile(r"(?<![\w])A\s?[+\u2212\u2013](?![\w])|(?<![\w])A-(?=\s|$|[.,;:!?)])|\bcliente A\b")


def diz_faixa(texto: str) -> bool:
    t = texto or ""
    return bool(_FAIXA_PALAVRA.search(t) or _FAIXA_ROTULO.search(t))



# ── a ficha ao setor (D3 "so encaminha", D5, D8): quem recebe ja sabe quem e ─────────────────────────────────

RESUMO_FICHA = "quem_e: ficha ao setor"
USO_DO_MODELO = "aviso_olivia_resumo"
LINHA_ATE = 900   # o corpo do modelo e "Resumo da OlivIA: {{1}} O detalhe ...": a Meta aceita ate 1024
#: os pontos de partida que levam a ficha ao setor (a casa e a logistica tem a sua, ou nao precisam)
LEVAM_FICHA = (RELACIONAMENTO, FINANCEIRO, SAUDACAO, FORNECEDOR)


def a_conferir(f: dict, nome_dito: str) -> str:
    """D5: a linha "Cadastro a conferir", ou vazio."""
    if not nome_dito or _limpo(nome_dito).lower() == _limpo(f.get("contato_nome")).lower():
        return ""
    return "Cadastro a conferir: o contato no ERP é %s; a pessoa diz ser %s" % (
        f.get("contato_nome") or "(sem nome)", nome_dito)


def _cadastro(f: dict) -> str:
    if f["varios_grupos"]:
        return "número em %d cadastros de empresas diferentes (ela perguntou por qual)" % f["cadastros"]
    return "%s (código %s)" % (f["empresa"] or "—", f["codigo"]) if f["codigo"] is not None else (f["empresa"] or "—")


def texto_da_ficha(f: dict, nome_dito: str, numero: str) -> str:
    linhas = ["*Quem está chegando* (reconhecido pelo cadastro)",
              "Contato: %s" % (nome_dito or f["contato_nome"] or "sem nome no cadastro"),
              "Cadastro: %s" % _cadastro(f),
              "Papel: %s" % (", ".join(f["papeis"]) or "—"),
              "Finalidade: %s" % (", ".join(DITO.get(x, x) for x in f["finalidades"]) or "não informada"),
              "Faixa: %s" % (f["faixa"] or "sem faixa"),
              "Quem cuida: %s" % (f["responsavel_nome"] or ("Falar com a empresa" if f["canal"] == "empresa" else "—"))]
    conferir = a_conferir(f, nome_dito)
    if conferir:
        linhas.append(conferir + ".")
    n = "".join(c for c in (numero or "") if c.isdigit())
    linhas.append(("Conversar com ele: https://wa.me/%s" % n) if n else "Sem número de WhatsApp na conversa.")
    return "\n".join(linhas)


def linha_da_ficha(f: dict, nome_dito: str, numero: str) -> str:
    """A ficha numa linha so, para a variavel do modelo (fora da janela): sem quebra nem espaco repetido."""
    from .lead import limpo, telefone
    partes = ["Reconhecido pelo cadastro: %s" % (nome_dito or f["contato_nome"] or "sem nome"),
              "cadastro: %s" % _cadastro(f), "papel: %s" % (", ".join(f["papeis"]) or "—"),
              "finalidade: %s" % (", ".join(DITO.get(x, x) for x in f["finalidades"]) or "não informada"),
              "faixa: %s" % (f["faixa"] or "sem faixa")]
    conferir = a_conferir(f, nome_dito)
    if conferir:
        partes.append(conferir)
    fim = "telefone %s." % telefone(numero)
    corpo = limpo("; ".join(partes), LINHA_ATE - len(fim) - 2)
    return limpo(corpo + "; " + fim, LINHA_ATE)


def mandar_ao_setor(con, saida, conversa, destino_id, agora: datetime) -> bool:
    """Antes do cartao: a ficha de quem e ao WhatsApp do destino, UMA por conversa e destino. So na conversa que a
    ficha reconheceu (`finalidade_reconhecida`, gravada so com a chave ligada) e fora da casa e da logistica.
    NUNCA levanta: a ficha nao segura o cartao."""
    from . import internos
    from .envio import janela_aberta, modelo_do_uso
    ponto = (conversa.get("finalidade_reconhecida") or "") if conversa else ""
    if ponto not in LEVAM_FICHA or not destino_id or not ligado(con):
        return False
    try:
        d = con.execute("SELECT id, whatsapp FROM atendimento.destinos WHERE id = %s", (destino_id,)).fetchone()
        numero = conversa["wa_id"] or ""
        if not d or not d["whatsapp"] or internos.destino_proprio(con, numero, d["id"]):
            return False
        marca = "%s: %s" % (RESUMO_FICHA, d["id"])
        if con.execute("SELECT 1 FROM atendimento.enviadas WHERE conversa_id = %s AND resumo = %s LIMIT 1",
                       (conversa["id"], marca)).fetchone():
            return True
        f = ficha(con, numero, agora)
        if f is None or not f["no_cadastro"]:
            return False
        nome_dito = conversa.get("nome_dito") or ""
        para = d["whatsapp"]
        if janela_aberta(con, para, agora):
            tipo, w = "texto", saida.texto(para, texto_da_ficha(f, nome_dito, numero))
        else:
            m = modelo_do_uso(con, USO_DO_MODELO)
            if not m:
                print("quem_e: ficha ao setor nao saiu: nenhum modelo ativo para %s" % USO_DO_MODELO, flush=True)
                return False
            tipo, w = "modelo", saida.modelo(para, m["nome"], m["idioma"], [linha_da_ficha(f, nome_dito, numero)])
        if not w:
            return False
        con.execute("""INSERT INTO atendimento.enviadas (wamid, conversa_id, para, tipo, resumo)
                       VALUES (%s, %s, %s, %s, %s)""", (w, conversa["id"], para, tipo, marca))
        return True
    except Exception as falha:   # noqa: BLE001 -- a ficha nunca segura o cartao
        print("quem_e: ficha ao setor nao saiu: %s: %s" % (type(falha).__name__, str(falha)[:200]), flush=True)
        return False
