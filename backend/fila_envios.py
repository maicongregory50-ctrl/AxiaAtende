"""#2279: a tela de Envios com uma fila so -- o que cada linha mostra.

Puro, sem banco: a campanha curta (D4) e a situacao como o ultimo acontecimento, com a hora dele (D5, D6). A rota
`GET /envios/fila` (rotas_telas.py) monta as linhas com isto, e o suspender/religar por campanha (segurar.py) acha as
rajadas pela mesma chave. Spec e plano: docs/specs/2026-12-02-tela-de-envios-uma-fila-so-com-filtros*.md.
"""
import re
from datetime import datetime

CODIGO = re.compile(r"\bCAM-\d+\b", re.IGNORECASE)
PROVA = re.compile(r"^\s*PROVA\b", re.IGNORECASE)
AVULSA = re.compile(r"^\s*avulsa\s*:", re.IGNORECASE)
CURTO = 24

# Os que nao sairam, com o motivo (os valores de envio_dest_situacao, migracao 034). `sem_responsavel` com o nome do
# responsavel preenchido e o responsavel sem WhatsApp valido (#1197; envio.py grava os dois casos no mesmo valor).
NAO_SAIU = {"sem_aceite": "sem aceite", "sem_responsavel": "sem responsável", "sem_whatsapp": "sem WhatsApp",
            "ja_recebeu": "já recebeu esta peça", "recusou_antes": "recusou antes", "teto_do_mes": "teto do mês"}
VOLTOU = {"quero": "tocou em Quero receber", "saber": "tocou em Quero saber mais", "falar": "tocou em falar",
          "texto": "escreveu"}
NA_FILA_RAJADA = {"suspenso": "na fila · suspensa", "parado_nota": "na fila · parada pela nota"}


def campanha_curta(texto: str) -> tuple[str, str]:
    """D4: (chave, rotulo). O codigo quando o texto o tem ("CAM-0008"; "PROVA · CAM-0009"); "avulsa" para as avulsas;
    os 24 primeiros caracteres no resto. A chave e o proprio rotulo: duas rajadas com o mesmo codigo sao a mesma
    campanha, a prova e campanha a parte, e as avulsas ficam juntas (plano, ponto 1)."""
    texto = " ".join((texto or "").split())
    if AVULSA.match(texto):
        return "avulsa", "avulsa"
    m = CODIGO.search(texto)
    if m:
        cod = m.group(0).upper()
        rot = ("PROVA · " + cod) if PROVA.match(texto) else cod
        return rot, rot
    rot = texto[:CURTO].rstrip() or "sem campanha"
    return rot, rot


def situacao(d: dict, envio: dict) -> dict:
    """D5 e D6: o ultimo acontecimento da linha (destinatario x rajada) e a hora dele.

    `d`: a linha de envio_destinatarios; `envio`: a rajada (situacao, aprovado_em). Devolve
    {"codigo", "rotulo", "detalhe", "quando"}; `codigo` agrupa os cartoes, `rotulo` e o que a coluna e o filtro
    mostram."""
    aprovado = envio.get("aprovado_em")

    def _quando(*horas: datetime | None) -> datetime | None:
        return next((h for h in horas if h), aprovado)

    resp = d.get("resposta")
    if resp == "nao_quero":
        return _s("nao_quer", "não quer receber", "tocou em Não quero",
                  _quando(d.get("resposta_em"), d.get("lido_em"), d.get("entregue_em"), d.get("convite_em")))
    if resp in VOLTOU:
        return _s("voltou", "voltou", VOLTOU[resp],
                  _quando(d.get("resposta_em"), d.get("lido_em"), d.get("entregue_em"), d.get("convite_em")))
    sit = d.get("situacao")
    if sit == "convidado":
        if d.get("lido_em"):
            return _s("lido", "lido", "", d["lido_em"])
        if d.get("entregue_em"):
            return _s("entregue", "entregue", "", d["entregue_em"])
        return _s("enviado", "enviado", "", _quando(d.get("convite_em")))
    if sit == "falhou":
        return _s("nao_entregue", "não entregue", d.get("erro") or "", _quando(d.get("convite_em")))
    if sit == "nao_e_whatsapp":
        return _s("nao_entregue", "número não é WhatsApp", "", _quando(d.get("convite_em")))
    if sit == "aguardando":
        return _s("na_fila", NA_FILA_RAJADA.get(envio.get("situacao"), "na fila"), "", aprovado)
    if sit == "sem_responsavel" and (d.get("responsavel_nome") or "").strip():
        return _s("nao_saiu", "responsável sem WhatsApp", "não saiu", aprovado)
    return _s("nao_saiu", NAO_SAIU.get(sit, sit or "?"), "não saiu", aprovado)


def _s(codigo: str, rotulo: str, detalhe: str, quando: datetime | None) -> dict:
    return {"codigo": codigo, "rotulo": rotulo, "detalhe": detalhe, "quando": quando.isoformat() if quando else None}
