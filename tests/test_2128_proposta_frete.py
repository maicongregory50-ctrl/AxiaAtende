"""#2128 etapa 2: a OlivIA colhe a proposta do transportador e manda a ficha a quem cuida dos fretes -- a migracao 088,
a carga em numeros na copia e no texto (#2423), a referencia curta, a ficha, a chave, a ferramenta e a regra.
Spec: docs/specs/2026-12-04-olivia-colhe-a-proposta-de-frete.md; plano, passos 1 a 6."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from backend import fretes_erp
from backend import olivia as O
from backend import proposta_frete as PF
from backend.banco import conexao
from tests.avisos_meta import texto
from tests.saida_falsa import IAFalsa, SaidaFalsa
from tests.test_2128_fretes import AVULSO, CARGA, _copia, _ler, _ligar  # noqa: F401
from tests.test_olivia import passo
from tests.test_olivia_carteira import janela_do

BENEDITO = "5549999190249"
CARGA2 = {**CARGA, "entregas": 2, "bags": 18, "paletes": 12, "granel": False, "caminhao": "carreta"}


def _com_erp(cfg):
    return replace(cfg, erp_segredo="segredo-de-teste", erp_agente="ATENDIMENTO")


def _ligar_proposta(cfg, ligar=True):
    with conexao(cfg) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = %s::jsonb WHERE chave = %s",
                    ("true" if ligar else "false", PF.AJUSTE))


def _benedito_em_fretes(cfg):
    with conexao(cfg) as con:
        d = con.execute("INSERT INTO atendimento.destinos (nome, whatsapp, ativo) VALUES ('Benedito', %s, true) "
                        "RETURNING id", (BENEDITO,)).fetchone()["id"]
        con.execute("UPDATE atendimento.menu SET destino_id = %s WHERE chave = 'fretes'", (d,))


# ── a referencia curta e o texto com a carga em numeros ──────────────────────

@pytest.mark.parametrize("numero,ref", [("FRT-2026-0189", "carga 189"), ("FRT-2026-0200", "carga 200"),
                                        ("FRT-2026-1234", "carga 1234")])
def test_a_referencia_curta(numero, ref):
    assert fretes_erp.referencia(numero) == ref
    assert O.frase_permitida("Temos a %s aberta." % ref) == (True, "")


def test_o_texto_traz_a_carga_em_numeros(cfg):
    _ligar(cfg)
    _copia(cfg, [CARGA2])
    with conexao(cfg) as con:
        t = fretes_erp.texto(con, datetime.now(timezone.utc))
    assert "Carga 189:" in t and "2 entregas" in t and "18 big bags e 12 paletes de sacaria" in t
    assert "caminhão sugerido: carreta" in t
    assert "4321" not in t and "FRT" not in t
    for linha in t.splitlines()[1:]:
        assert O.frase_permitida(linha) == (True, ""), linha


def test_sem_a_carga_em_numeros_o_texto_e_o_da_etapa_1(cfg):
    _ligar(cfg)
    _copia(cfg, [CARGA])
    with conexao(cfg) as con:
        t = fretes_erp.texto(con, datetime.now(timezone.utc))
    assert "entregas" not in t and "caminhão sugerido" not in t and "Carga 189:" in t


# ── a ficha ──────────────────────────────────────────────────────────────────

P = {"id": 1, "frete_numero": "FRT-2026-0189", "frete_resumo": "Cunha Porã/SC → Itapeva/SP, 05/12",
     "nome": "Rodrigo", "empresa": "RPK Transportes", "valor_pedido": "2.800", "caminhao": "bitruck",
     "quando": "amanhã cedo", "observacao": ""}


def test_a_ficha_tem_o_que_o_benedito_precisa():
    t = PF.texto_da_ficha(P, "5549988881111")
    assert "FRT-2026-0189 · Cunha Porã/SC → Itapeva/SP, 05/12" in t
    assert "Rodrigo (RPK Transportes)" in t and "Pede: 2.800" in t and "Caminhão: bitruck" in t
    assert "Carrega: amanhã cedo" in t and "https://wa.me/5549988881111" in t
    linha = PF.linha_da_ficha({**P, "valor_pedido": ""}, "5549988881111")
    assert "\n" not in linha and "pede não disse" in linha and "+55 49 98888-1111" in linha


# ── a chave e a ferramenta ───────────────────────────────────────────────────

def test_so_com_as_duas_chaves(cfg):
    with conexao(cfg) as con:
        assert "anotar_proposta_frete" not in [f["name"] for f in O.ferramentas(con)]
    _ligar_proposta(cfg)
    with conexao(cfg) as con:   # a proposta sem os fretes liberados: nada
        assert not PF.ligado(con)
        assert "anotar_proposta_frete" not in [f["name"] for f in O.ferramentas(con)]
        assert "PROPOSTA DE FRETE" not in O.instrucao(con)
    _ligar(cfg)
    _copia(cfg, [CARGA2, AVULSO])
    with conexao(cfg) as con:
        (f,) = [f for f in O.ferramentas(con) if f["name"] == "anotar_proposta_frete"]
        assert f["input_schema"]["properties"]["carga"]["enum"] == ["carga 189", "carga 200"] or \
            set(f["input_schema"]["properties"]["carga"]["enum"]) == {"carga 189", "carga 200"}
        assert "PROPOSTA DE FRETE" in O.instrucao(con)


def test_desligar_a_proposta_deixa_a_etapa_1(cfg):
    _ligar(cfg)
    _ligar_proposta(cfg)
    _ligar_proposta(cfg, False)
    with conexao(cfg) as con:
        nomes = [f["name"] for f in O.ferramentas(con)]
        assert "ver_fretes" in nomes and "anotar_proposta_frete" not in nomes


# ── a conversa ───────────────────────────────────────────────────────────────

@pytest.fixture
def ligada(cfg, tmp_path):
    c = replace(cfg, responde=True, olivia_fala=True, campo_pasta=tmp_path / "campo")
    _ligar(c)
    _ligar_proposta(c)
    _benedito_em_fretes(c)
    _copia(c, [CARGA2])
    return c


def test_o_transportador_procura_carga_e_a_proposta_vai_ao_benedito(ligada):
    agora = datetime.now(timezone.utc)
    janela_do(ligada, BENEDITO, agora - timedelta(hours=1))
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [("ver_fretes", {})]},
                   {"ferramentas": [("anotar_proposta_frete", {"carga": "carga 189", "nome": "Rodrigo",
                                                               "valor_pedido": "2.800", "caminhao": "carreta",
                                                               "quando": "amanhã cedo"})]},
                   {"texto": "Passei sua proposta ao Benedito, que cuida dos fretes. Ele te retorna."}]
    passo(ligada, s, texto("w1", "tem carga pra carreta? faço a de itapeva por 2800, carrego amanhã"), ia=ia,
          agora=agora)
    (p,) = _ler(ligada, "SELECT * FROM atendimento.propostas_frete")
    assert p["frete_numero"] == "FRT-2026-0189" and p["valor_pedido"] == "2.800" and p["enviada_em"] is not None
    fichas = [x for x in s.enviadas if x[1] == BENEDITO]
    assert fichas and "Pede: 2.800" in fichas[0][2] and "FRT-2026-0189" in fichas[0][2]
    # a fala dela nao tem valor, e o contato de Fretes sai depois da fala
    falas = [x[2] for x in s.enviadas if x[1] != BENEDITO and x[0] == "texto"]
    assert falas and not any("2.800" in f or "R$" in f for f in falas)
    assert "anotar_proposta_frete" in ia.chamadas[0]["ferramentas"]


def test_carga_que_saiu_da_lista_nao_manda_ficha(ligada):
    agora = datetime.now(timezone.utc)
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [("anotar_proposta_frete", {"carga": "carga 189", "valor_pedido": "3000"})]},
                   {"texto": "Essa carga não está mais aberta."}]
    _copia(ligada, [])   # a Logistica escolheu a frota: a carga saiu
    passo(ligada, s, texto("w1", "quero a carga 189"), ia=ia, agora=agora)
    assert _ler(ligada, "SELECT * FROM atendimento.propostas_frete") == []
    assert not [x for x in s.enviadas if x[1] == BENEDITO]


def test_o_boletim_conta_as_propostas(cfg):
    assert "propostas de frete: 2 passadas, 1 sem envio" in O.resumo_do_dia(
        3, 3, [], 0, [], propostas={"enviadas": 2, "com_erro": 1})
    assert "propostas de frete" not in O.resumo_do_dia(3, 3, [], 0, [], propostas={"enviadas": 0, "com_erro": 0})
