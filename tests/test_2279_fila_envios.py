"""#2279: a tela de Envios com uma fila so -- a campanha curta (D4) e a situacao como ultimo acontecimento (D5, D6)."""
from datetime import datetime, timedelta, timezone

import pytest

from backend.fila_envios import campanha_curta, situacao

T0 = datetime(2026, 12, 2, 9, 0, tzinfo=timezone.utc)
ENVIO = {"situacao": "ativo", "aprovado_em": T0}


# Os textos reais das 13 rajadas de producao (lidos em 02/12/2026), com o que a coluna mostra.
@pytest.mark.parametrize("texto, rotulo", [
    ("CAM-0008 · Plano safra de inverno 26/27", "CAM-0008"),
    ("CAM-0009 · Bom te ver de novo", "CAM-0009"),
    ("CAM-0009 · Relacionamento permanente.", "CAM-0009"),
    ("PROVA - CAM-0009 · Bom te ver de novo", "PROVA · CAM-0009"),
    ("PROVA - CAM-0009 · Relacionamento permanente.", "PROVA · CAM-0009"),
    ("avulsa: pacote da revenda Campos Gerais (7724), o primeiro: a abertura", "avulsa"),
    ("avulsa: pacote da revenda Campos Gerais (7724), pedido do dono em 30/11/2026", "avulsa"),
    ("CAM-0004 · Institucional: O que, Como e Por que fazemos", "CAM-0004"),
    ("CAM-0005 · Fevereiro se decide agora: abrir a conversa", "CAM-0005"),
    ("Fevereiro se decide agora: abrir a conversa sobre o clima", "Fevereiro se decide agor"),
    ("", "sem campanha"),
])
def test_campanha_curta(texto, rotulo):
    assert campanha_curta(texto) == (rotulo, rotulo)


def _d(**k):
    base = {"situacao": "convidado", "resposta": None, "convite_em": None, "entregue_em": None, "lido_em": None,
            "resposta_em": None, "erro": ""}
    return {**base, **k}


def test_o_caminho_ate_voltou_mostra_o_ultimo_e_a_hora_dele():
    c, e, l, r = (T0 + timedelta(minutes=m) for m in (1, 2, 3, 4))
    assert situacao(_d(convite_em=c), ENVIO)["rotulo"] == "enviado"
    assert situacao(_d(convite_em=c, entregue_em=e), ENVIO) == {"codigo": "entregue", "rotulo": "entregue",
                                                                  "detalhe": "", "quando": e.isoformat()}
    assert situacao(_d(convite_em=c, entregue_em=e, lido_em=l), ENVIO)["quando"] == l.isoformat()
    for resp, detalhe in (("quero", "tocou em Quero receber"), ("saber", "tocou em Quero saber mais"),
                          ("falar", "tocou em falar"), ("texto", "escreveu")):
        s = situacao(_d(convite_em=c, entregue_em=e, lido_em=l, resposta=resp, resposta_em=r), ENVIO)
        assert (s["codigo"], s["rotulo"], s["detalhe"], s["quando"]) == ("voltou", "voltou", detalhe, r.isoformat())


def test_nao_quero_fica_fora_do_caminho():
    s = situacao(_d(convite_em=T0, resposta="nao_quero", resposta_em=T0 + timedelta(hours=1)), ENVIO)
    assert (s["codigo"], s["rotulo"]) == ("nao_quer", "não quer receber")


def test_nao_entregue_e_numero_que_nao_e_whatsapp():
    s = situacao(_d(situacao="falhou", convite_em=T0 + timedelta(minutes=5), erro="131026"), ENVIO)
    assert (s["codigo"], s["rotulo"], s["detalhe"]) == ("nao_entregue", "não entregue", "131026")
    assert s["quando"] == (T0 + timedelta(minutes=5)).isoformat()
    s = situacao(_d(situacao="nao_e_whatsapp"), ENVIO)
    assert (s["rotulo"], s["quando"]) == ("número não é WhatsApp", T0.isoformat())


@pytest.mark.parametrize("rajada, rotulo", [("ativo", "na fila"), ("concluido", "na fila"),
                                            ("suspenso", "na fila · suspensa"),
                                            ("parado_nota", "na fila · parada pela nota")])
def test_na_fila_diz_quando_a_rajada_esta_parada(rajada, rotulo):
    s = situacao(_d(situacao="aguardando"), {"situacao": rajada, "aprovado_em": T0})
    assert (s["codigo"], s["rotulo"], s["quando"]) == ("na_fila", rotulo, T0.isoformat())


@pytest.mark.parametrize("sit, rotulo", [("sem_aceite", "sem aceite"), ("sem_responsavel", "sem responsável"),
                                         ("sem_whatsapp", "sem WhatsApp"), ("ja_recebeu", "já recebeu esta peça"),
                                         ("recusou_antes", "recusou antes"), ("teto_do_mes", "teto do mês")])
def test_os_que_nao_sairam_mostram_o_motivo_e_a_hora_da_aprovacao(sit, rotulo):
    s = situacao(_d(situacao=sit), ENVIO)
    assert (s["codigo"], s["rotulo"], s["quando"]) == ("nao_saiu", rotulo, T0.isoformat())


def test_responsavel_com_nome_e_sem_whatsapp_1197():
    s = situacao(_d(situacao="sem_responsavel", responsavel_nome="Maicon Gregory"), ENVIO)
    assert (s["codigo"], s["rotulo"]) == ("nao_saiu", "responsável sem WhatsApp")
