"""#2284: as regras da Recepcao nova (puras, sem banco) -- assunto, quem atendeu, como terminou, os seis sinais
e o tipo de pessoa. E a D9: o vigia e a tela usam a mesma `terminou_bem`."""
from datetime import datetime, timedelta, timezone

from backend import desfecho, olivia, recepcao_linhas as RL

AGORA = datetime(2026, 12, 3, 15, 0, tzinfo=timezone.utc)
VELHA = AGORA - timedelta(hours=2)


def conversa(**k):
    base = {"olivia_falou": False, "destino_nome": None, "motivo": None, "ramo": None, "raiz": None, "curriculo": False,
            "ficha_da_carteira": None, "interesse_id": None, "interesse_enviada_em": None, "interesse_erro": None,
            "interesse_responsavel": None, "interesse_culturas": None, "campanha": None, "lead_id": None,
            "lead_enviada_em": None, "lead_erro": None, "lead_destino": None, "relatorio_estado": None,
            "relatorio_enviado_em": None, "recusada": False, "falhou": False, "trabalhe": False,
            "conduzida_por": "menu", "situacao": "parou_no_meio", "ia_confirmou": None, "link_em": None,
            "ultimo_toque_em": VELHA, "iniciada_em": VELHA, "saida": None, "recebeu": None, "satisfacao": None}
    base.update(k)
    return base


def test_o_vigia_usa_a_mesma_regra():
    import inspect
    assert "terminou_bem(c)" in inspect.getsource(olivia.fechar_dia)
    assert desfecho.terminou_bem(conversa(situacao="com_link"))
    assert not desfecho.terminou_bem(conversa(trabalhe=True, conduzida_por="olivia", situacao="com_link"))
    assert desfecho.terminou_bem(conversa(ficha_da_carteira=True))


def test_assunto():
    assert RL.assunto(conversa(trabalhe=True))["codigo"] == "vaga"
    assert RL.assunto(conversa(ramo="fretes"))["codigo"] == "frete"
    assert RL.assunto(conversa(motivo="fornecedores"))["codigo"] == "fornecedor"
    assert RL.assunto(conversa(ramo="comercial"))["codigo"] == "compra"
    assert RL.assunto(conversa(lead_id=1))["codigo"] == "compra"
    assert RL.assunto(conversa(situacao="logo_recebida"))["codigo"] == "campo"
    assert RL.assunto(conversa(raiz="raiz_carteira"))["codigo"] == "carteira"
    a = RL.assunto(conversa(interesse_id=7, campanha="CAM-0008 · Boletim de safra nº 2"))
    assert a == {"codigo": "carteira", "rotulo": "carteira · CAM-0008"}
    assert RL.assunto(conversa())["codigo"] == "outro"


def test_quem_atendeu_e_como_terminou():
    c = conversa(olivia_falou=True, situacao="com_link", link_em=VELHA, destino_nome="Benedito")
    assert RL.atendeu(c)["rotulo"] == "OlivIA → Benedito"
    assert RL.terminou(c, AGORA)["rotulo"] == "recebeu o contato de Benedito"
    f = conversa(olivia_falou=True, interesse_id=1, interesse_enviada_em=VELHA, interesse_responsavel="Djeison")
    assert RL.terminou(f, AGORA)["rotulo"] == "ficha enviada a Djeison" and RL.atendeu(f)["pessoa"] == "Djeison"
    assert RL.terminou(conversa(relatorio_enviado_em=VELHA), AGORA)["codigo"] == "relatorio"
    assert RL.atendeu(conversa())["rotulo"] == "Menu"
    assert RL.terminou(conversa(ultimo_toque_em=AGORA - timedelta(minutes=5)), AGORA)["codigo"] == "andamento"
    assert RL.terminou(conversa(), AGORA)["codigo"] == "parou"
    assert RL.pesquisa(conversa(recebeu=False, satisfacao=1)) == "Não · Ruim"


def test_os_seis_sinais():
    sem = conversa(olivia_falou=True, conduzida_por="olivia")
    assert RL.sinais(sem, AGORA) == ["sem_saida"]                       # na hora, sem esperar as 23:40
    assert RL.sinais({**sem, "ultimo_toque_em": AGORA - timedelta(minutes=10)}, AGORA) == []   # ainda em andamento
    assert RL.sinais({**sem, "saida": "bem"}, AGORA) == []               # o que o vigia gravou vale
    assert "recusada" in RL.sinais(conversa(recusada=True, situacao="encerrada"), AGORA)
    assert "nao_saiu" in RL.sinais(conversa(situacao="encerrada"), AGORA, falhas_do_numero=1)
    assert "nao_saiu" in RL.sinais(conversa(situacao="encerrada", relatorio_estado="falhou"), AGORA)
    assert "nao_atendido" in RL.sinais(conversa(situacao="com_link", recebeu=False), AGORA)
    voltou = conversa(olivia_falou=True, conduzida_por="olivia", interesse_id=3, ficha_da_carteira=False)
    assert RL.sinais(voltou, AGORA) == ["sem_saida", "voltou_parou"]
    assert "voltou_parou" not in RL.sinais({**voltou, "interesse_culturas": 2}, AGORA)
    assert RL.sinais(conversa(), AGORA) == ["parou_menu"]                # o menu: o selo cinza
    assert all(s in RL.SINAIS for s in ("sem_saida", "recusada", "nao_saiu", "nao_atendido", "voltou_parou", "parou_menu"))


def test_tipo_de_pessoa():
    assert RL.tipo({"papeis": ["representante", "cliente"]}, 1, False) == "representante"
    assert RL.tipo({"papeis": ["cliente", "fornecedor"]}, 1, False) == "cliente"
    assert RL.tipo(None, 0, True) == "candidato"
    assert RL.tipo(None, 0, False) == "fora do cadastro"
    assert RL.tipo(None, 2, False) == "vários cadastros"
