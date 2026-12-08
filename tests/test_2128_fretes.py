"""#2128: a OlivIA le os fretes liberados no ERP (#2416) -- a migracao 087, a copia das TELAS, o texto da ferramenta
(sem valor ANTT e sem o numero do frete), a chave, a regra na instrucao e a ferramenta numa conversa.
Spec: docs/specs/2026-12-04-olivia-le-os-fretes-liberados.md; plano, passos 2 a 5."""
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone

import pytest

from backend import erp, fretes_erp
from backend import olivia as O
from backend.banco import conexao
from tests.avisos_meta import texto
from tests.saida_falsa import IAFalsa, SaidaFalsa
from tests.test_olivia import AGORA, passo

LIBERADO = datetime(2026, 12, 4, 10, 0, tzinfo=timezone.utc)
CARGA = {"numero": "FRT-2026-0189", "origem": "Cunha Porã/SC", "paradas": ["Buri/SP", "Itapeva/SP", "Itapeva/SP"],
         "destino": "Itapeva/SP", "data_frete": "2026-12-05", "distancia_km": 812.4,
         "produtos": ["SEMENTES DE CENTEIO IPR 89 S2 25/25", "SEMENTES DE AVEIA PRETA IAPAR 61 (IBIPORÃ) S2 25/25"],
         "peso_kg": 25610, "valor_antt": 4321.5, "liberado_em": LIBERADO.isoformat()}
AVULSO = {"numero": "FRT-2026-0200", "origem": "Cunha Porã/SC", "paradas": [], "destino": "Erechim/RS",
          "data_frete": None, "distancia_km": None, "produtos": [], "peso_kg": None, "valor_antt": None,
          "liberado_em": LIBERADO.isoformat()}


def _ligar(cfg, ligar=True):
    with conexao(cfg) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = %s::jsonb WHERE chave = %s",
                    ("true" if ligar else "false", fretes_erp.AJUSTE))


def _com_erp(cfg):
    return replace(cfg, erp_segredo="segredo-de-teste", erp_agente="ATENDIMENTO")


def _copia(cfg, fretes):
    return fretes_erp.volta(_com_erp(cfg), buscar=lambda c, t: fretes, token=lambda c: "tk")


def _texto(cfg, agora=None):
    with conexao(cfg) as con:
        return fretes_erp.texto(con, agora or datetime.now(timezone.utc))


def _ler(cfg, sql):
    with conexao(cfg) as con:
        return con.execute(sql).fetchall()


# ── a migracao e a chave ──────────────────────────────────────────────────────

def test_a_chave_nasce_desligada_e_a_copia_vazia(cfg):
    with conexao(cfg) as con:
        assert not fretes_erp.ligado(con)
    assert _ler(cfg, "SELECT * FROM atendimento.fretes_liberados") == []


# ── a copia das TELAS ─────────────────────────────────────────────────────────

def test_desligada_nao_busca_nada(cfg):
    def nao_pode(*a):
        raise AssertionError("buscou com a chave desligada")
    assert fretes_erp.volta(_com_erp(cfg), buscar=nao_pode, token=nao_pode) == {"desligada": True}


def test_ligada_troca_a_lista_inteira(cfg):
    _ligar(cfg)
    assert _copia(cfg, [CARGA, AVULSO]) == {"fretes": 2}
    assert _copia(cfg, [AVULSO]) == {"fretes": 1}                 # a carga ganhou frota no ERP: sai da copia
    (f,) = _ler(cfg, "SELECT * FROM atendimento.fretes_liberados")
    assert f["numero"] == "FRT-2026-0200"
    assert _copia(cfg, []) == {"fretes": 0}
    assert _ler(cfg, "SELECT * FROM atendimento.fretes_liberados") == []


def test_o_valor_antt_e_copiado(cfg):
    _ligar(cfg)
    _copia(cfg, [CARGA])
    (f,) = _ler(cfg, "SELECT valor_antt FROM atendimento.fretes_liberados")
    assert float(f["valor_antt"]) == 4321.5


def test_erp_fora_mantem_a_copia_anterior(cfg):
    _ligar(cfg)
    _copia(cfg, [CARGA])

    def fora(c, t):
        raise erp.ErpIndisponivel("o ERP não respondeu")
    r = fretes_erp.volta(_com_erp(cfg), buscar=fora, token=lambda c: "tk")
    assert r == {"erro": "o ERP não respondeu"}
    assert len(_ler(cfg, "SELECT * FROM atendimento.fretes_liberados")) == 1


def test_sem_segredo_nao_tenta(cfg):
    _ligar(cfg)
    assert "erro" in fretes_erp.volta(replace(cfg, erp_segredo=""), buscar=None, token=None)


# ── o texto da ferramenta ─────────────────────────────────────────────────────

def test_sem_copia_ou_copia_velha_nao_confirma_nada(cfg):
    _ligar(cfg)
    assert _texto(cfg) == fretes_erp.SEM_LISTA
    _copia(cfg, [CARGA])
    assert "Carga 189" in _texto(cfg)
    assert _texto(cfg, datetime.now(timezone.utc) + timedelta(minutes=11)) == fretes_erp.SEM_LISTA


def test_lista_vazia_diz_que_nao_ha_carga_aberta(cfg):
    _ligar(cfg)
    _copia(cfg, [])
    assert _texto(cfg) == fretes_erp.NENHUMA


def test_o_texto_tem_rota_data_produto_e_peso_e_nao_tem_valor_nem_numero(cfg):
    _ligar(cfg)
    _copia(cfg, [CARGA, AVULSO])
    t = _texto(cfg)
    assert "de Cunha Porã/SC para Itapeva/SP, passando por Buri/SP" in t
    assert "carregamento em 05/12" in t
    assert "sementes de centeio IPR 89" in t and "25/25" not in t
    assert "cerca de 26 toneladas" in t and "cerca de 812 km em linha reta" in t
    assert "Carga 200: de Cunha Porã/SC para Erechim/RS." in t
    # o valor ANTT e o numero do frete NUNCA vao ao modelo
    assert "4321" not in t and "4.321" not in t and "R$" not in t and "FRT" not in t and "2026-0189" not in t
    # cada linha passaria pelo filtro de saida se o modelo a repetisse
    for linha in t.splitlines()[1:]:
        assert O.frase_permitida(linha) == (True, ""), linha


@pytest.mark.parametrize("kg,dito", [(25610, "cerca de 26 toneladas"), (1000, "cerca de 1 tonelada"),
                                     (900, "cerca de 900 kg"), (None, "")])
def test_peso(kg, dito):
    assert fretes_erp._peso(kg) == dito


# ── a OlivIA: a ferramenta e a regra so com a chave ───────────────────────────

def test_desligada_nao_ha_ferramenta_nem_regra(cfg):
    with conexao(cfg) as con:
        assert "ver_fretes" not in [f["name"] for f in O.ferramentas(con)]
        assert "FRETES LIBERADOS" not in O.instrucao(con)


def test_ligada_ha_ferramenta_e_regra(cfg):
    _ligar(cfg)
    with conexao(cfg) as con:
        assert "ver_fretes" in [f["name"] for f in O.ferramentas(con)]
        i = O.instrucao(con)
        assert "FRETES LIBERADOS" in i and "A exceção são os FRETES LIBERADOS" in i


@pytest.fixture
def ligada(cfg, tmp_path):
    return replace(cfg, responde=True, olivia_fala=True, campo_pasta=tmp_path / "campo")


def test_o_transportador_pergunta_e_ela_ve_a_lista_sem_valor(ligada):
    _ligar(ligada)
    _copia(ligada, [CARGA])
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [("ver_fretes", {})]},
                   {"texto": "Sim, temos essa carga: de Cunha Porã/SC para Itapeva/SP, carregamento em 05/12, "
                             "cerca de 26 toneladas de sementes."}]
    passo(ligada, s, texto("w1", "vi no fretebras o frete de cunha pora pra itapeva, ainda ta aberto?"), ia=ia,
          agora=datetime.now(timezone.utc))
    visto = str(ia.chamadas[1]["mensagens"])
    assert "Carga 189: de Cunha Porã/SC para Itapeva/SP" in visto
    assert "4321" not in visto and "FRT-2026-0189" not in visto
    assert "ver_fretes" in ia.chamadas[0]["ferramentas"]
    assert s.enviadas[-1][2].startswith("Sim, temos essa carga")


# ── #2491: a coleta (frete de ENTRADA) tambem vai a OlivIA ───────────────────

COLETA = {"numero": "FRT-2026-0456", "direcao": "ENTRADA", "origem": "Imbituva/PR", "paradas": [],
          "destino": "Cunha Porã/SC", "data_frete": "2026-12-10", "distancia_km": 316, "produtos": ["Aveia preta"],
          "peso_kg": 35000, "granel": True, "caminhao": "graneleiro", "valor_antt": 3800,
          "liberado_em": LIBERADO.isoformat()}


def test_a_coleta_e_copiada_com_a_direcao_e_dita_como_coleta(cfg):
    _ligar(cfg)
    _copia(cfg, [CARGA, COLETA])
    direcoes = {r["numero"]: r["direcao"] for r in _ler(cfg, "SELECT numero, direcao FROM atendimento.fretes_liberados")}
    assert direcoes == {"FRT-2026-0189": "SAIDA", "FRT-2026-0456": "ENTRADA"}   # o ERP sem a direcao vale SAIDA
    t = _texto(cfg)
    assert "Carga 456: coleta de Imbituva/PR para Cunha Porã/SC" in t and "granel" in t
    assert "Carga 189: de Cunha Porã/SC" in t
    assert "3800" not in t and "FRT-2026" not in t