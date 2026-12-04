"""#2128 etapa 2: a PROPOSTA DE FRETE que a OlivIA colhe do transportador, mandada ao WhatsApp de quem cuida dos fretes.

Spec: docs/specs/2026-12-04-olivia-colhe-a-proposta-de-frete.md. Manual: docs/manuais/olivia.md.
Decisao do dono (04/12/2026): ela so COLHE (o valor que o transportador pede, o caminhao, quando carrega) e passa ao
Benedito; nao oferece, nao aceita, nao recusa. "Por hora so a ficha no WhatsApp do Benedito; se evoluir, ficha no
sistema."

QUEM RECEBE: o destino da folha `fretes` do menu (tela Destinos), o mesmo do botao de Fretes.

COMO SAI: no molde de `lead.py` (#1660): dentro da janela de 24 h de quem recebe, TEXTO LIVRE; fora dela, o modelo
`olivia_resumo` (UTILITY, ja aprovado), numa linha. `mandar` NUNCA levanta: a falha grava `erro` e devolve False,
e por esse False ela nao diz que passou a proposta.
"""
from datetime import datetime

from . import internos
from .envio import janela_aberta, modelo_do_uso
from .lead import LINHA_ATE, limpo, telefone

AJUSTE = "olivia.proposta_frete"
FOLHA = "fretes"
USO_DO_MODELO = "aviso_olivia_resumo"
RESUMO_ENVIADA = "proposta de frete da olivia: ficha"
CAMPOS = ("nome", "empresa", "valor_pedido", "caminhao", "quando", "observacao")


def ligado(con) -> bool:
    from . import fretes_erp, motor
    return motor._ajuste(con, AJUSTE, False) is True and fretes_erp.ligado(con)


def _dito(p, k) -> str:
    return (p.get(k) or "").strip() or "não disse"


def _quem(p) -> str:
    nome, empresa = (p.get("nome") or "").strip(), (p.get("empresa") or "").strip()
    if nome and empresa:
        return "%s (%s)" % (nome, empresa)
    return nome or empresa or "não disse o nome"


def texto_da_ficha(p, numero: str) -> str:
    """A ficha inteira, para dentro da janela (texto livre)."""
    linhas = ["*Proposta de frete da OlivIA*",
              "Carga: %s%s" % (p["frete_numero"], (" · " + p["frete_resumo"]) if p.get("frete_resumo") else ""),
              "Transportador: %s" % _quem(p),
              "Pede: %s" % _dito(p, "valor_pedido"),
              "Caminhão: %s" % _dito(p, "caminhao"),
              "Carrega: %s" % _dito(p, "quando")]
    if (p.get("observacao") or "").strip():
        linhas.append("Obs.: %s" % limpo(p["observacao"], 300))
    n = "".join(c for c in (numero or "") if c.isdigit())
    linhas.append(("Responder a ele: https://wa.me/%s" % n) if n else "Sem número de WhatsApp na conversa.")
    return "\n".join(linhas)


def linha_da_ficha(p, numero: str) -> str:
    """Numa linha so, para a variavel do modelo `olivia_resumo` (fora da janela)."""
    partes = ["Proposta de frete %s%s" % (p["frete_numero"], (" " + p["frete_resumo"]) if p.get("frete_resumo") else ""),
              "transportador %s" % _quem(p), "pede %s" % _dito(p, "valor_pedido"),
              "caminhão %s" % _dito(p, "caminhao"), "carrega %s" % _dito(p, "quando")]
    if (p.get("observacao") or "").strip():
        partes.append("obs. %s" % p["observacao"])
    fim = "telefone %s." % telefone(numero)
    corpo = limpo("; ".join(partes), LINHA_ATE - len(fim) - 2)
    return limpo(corpo + "; " + fim, LINHA_ATE)


def mandar(con, saida, p, destino, numero: str, agora: datetime) -> bool:
    """Manda a proposta `p` (linha de atendimento.propostas_frete) a `destino`. True: a Meta aceitou."""
    def falhou(motivo: str) -> bool:
        print("proposta de frete: ficha %d nao saiu: %s" % (p["id"], motivo[:200]), flush=True)
        con.execute("UPDATE atendimento.propostas_frete SET erro = %s WHERE id = %s", (motivo[:500], p["id"]))
        return False

    if destino is None:
        return falhou("a folha fretes não tem destino na tela Destinos")
    if internos.destino_proprio(con, numero, destino["id"]):
        return falhou("o destino da folha é a própria pessoa que conversou")
    para = destino["whatsapp"]
    try:
        if janela_aberta(con, para, agora):
            como, w = "texto", saida.texto(para, texto_da_ficha(p, numero))
        else:
            m = modelo_do_uso(con, USO_DO_MODELO)
            if not m:
                return falhou("nenhum modelo ativo para %s" % USO_DO_MODELO)
            como, w = "modelo", saida.modelo(para, m["nome"], m["idioma"], [linha_da_ficha(p, numero)])
    except Exception as falha:   # noqa: BLE001 -- a ficha nunca derruba a conversa
        return falhou("%s: %s" % (type(falha).__name__, falha))
    if not w:
        return falhou("a Meta não aceitou a mensagem")
    con.execute("INSERT INTO atendimento.enviadas (wamid, para, tipo, resumo) VALUES (%s, %s, %s, %s)",
                (w, para, "texto" if como == "texto" else "modelo", RESUMO_ENVIADA))
    con.execute("""UPDATE atendimento.propostas_frete SET enviada_em = %s, enviada_como = %s, wamid = %s, erro = '',
                          destino_id = %s WHERE id = %s""", (agora, como, w, destino["id"], p["id"]))
    return True


def do_dia(con, desde: datetime) -> dict:
    r = con.execute("""SELECT count(*) FILTER (WHERE enviada_em IS NOT NULL) AS enviadas,
                              count(*) FILTER (WHERE enviada_em IS NULL AND erro <> '') AS com_erro
                         FROM atendimento.propostas_frete WHERE criado_em > %s""", (desde,)).fetchone()
    return {"enviadas": r["enviadas"], "com_erro": r["com_erro"]}
