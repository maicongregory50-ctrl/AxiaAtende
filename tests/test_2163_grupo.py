"""#2163: o cliente de varias unidades e reconhecido pelo grupo, e o relatorio cobre as unidades do numero -- a
migracao 084, a agenda com o grupo, o reconhecimento, os fatos da OlivIA, a ficha, o pedido ao ERP com o numero, a
chave e o /saude. Spec: docs/specs/2026-12-02-o-cliente-de-varias-unidades-e-reconhecido-pelo-grupo.md."""
from datetime import timedelta

import pytest

from backend import agenda, erp, interesse, migracoes, relatorio_erp
from backend import olivia as O
from backend.banco import conexao
from backend.envio import com_nove
from tests.saida_falsa import IAFalsa, SaidaFalsa
from tests.test_2129_carteira_sempre import AGORA, _script, env, na_agenda, sempre  # noqa: F401
from tests.test_2147_relatorio import PDF, _http, _pedidos, _Resposta, _S, com_relatorio  # noqa: F401
from tests.test_olivia_carteira import base, janela_do, ler, ligada  # noqa: F401
from tests.test_olivia_carteira import escrever

COMPRADOR = "5549933334444"
MISTO = "5549955556666"


def unidade(cfg, numero, codigo, nome, grupo="12345678", grupo_nome="COOP REGIONAL", ativo=None, papeis=("cliente",)):
    with conexao(cfg) as con:
        con.execute("""INSERT INTO atendimento.agenda (numero, codigo, nome, papeis, contato_setor, contato_nome,
                                                       grupo, grupo_nome, grupo_unidades, ativo)
                       VALUES (%s, %s, %s, %s, 'compras', 'Carla', %s, %s, 3, %s)""",
                    (com_nove(numero), codigo, nome, list(papeis), grupo, grupo_nome, ativo))


def chave(cfg, ligada=True):
    with conexao(cfg) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = %s::jsonb WHERE chave = %s",
                    ("true" if ligada else "false", interesse.AJUSTE_GRUPO))


def tres_unidades(cfg, numero=COMPRADOR):
    unidade(cfg, numero, 30, "COOP REGIONAL XAXIM")
    unidade(cfg, numero, 10, "COOP REGIONAL MATRIZ", ativo=False)
    unidade(cfg, numero, 20, "COOP REGIONAL CHAPECO")


# ── passo 1: a migracao ─────────────────────────────────────────────────────

def test_a_084_nasce_desligada_e_a_volta_tira_tudo(cfg):
    with conexao(cfg) as con:
        assert interesse.reconhece_grupo(con) is False
        con.execute((migracoes.PASTA / "084_grupo_na_agenda_VOLTA.sql").read_text(encoding="utf-8"))
        assert con.execute("SELECT 1 FROM atendimento.ajustes WHERE chave = %s",
                           (interesse.AJUSTE_GRUPO,)).fetchone() is None
        assert con.execute("""SELECT 1 FROM information_schema.columns WHERE table_schema = 'atendimento'
                                AND table_name = 'agenda' AND column_name = 'grupo'""").fetchone() is None
    assert migracoes.aplicar(cfg) == ["084_grupo_na_agenda.sql"]
    with conexao(cfg) as con:
        assert interesse.reconhece_grupo(con) is False
        d = con.execute("""SELECT pg_get_constraintdef(oid) AS d FROM pg_constraint
                            WHERE conname = 'relatorios_pedidos_estado'""").fetchone()["d"]
    assert "'fora_do_cadastro'" in d and "'expirou'" in d


# ── passo 2: a agenda grava o grupo ─────────────────────────────────────────

def test_a_agenda_grava_o_grupo_e_sem_ele_vazio(base):
    linhas = [{"numero": "5549933334444", "codigo": 1, "nome": "A", "papeis": ["cliente"],
               "grupo": "12345678", "grupo_nome": "  COOP   REGIONAL ", "grupo_unidades": 19, "ativo": False},
              {"numero": "5549933335555", "codigo": 2, "nome": "B", "papeis": ["cliente"]}]
    from dataclasses import replace
    assert agenda.atualizar(replace(base, erp_segredo="s"), buscar=lambda c: linhas) == {"linhas": 2}
    r = {x["codigo"]: x for x in ler(base, "SELECT * FROM atendimento.agenda")}
    assert (r[1]["grupo"], r[1]["grupo_nome"], r[1]["grupo_unidades"], r[1]["ativo"]) == \
        ("12345678", "COOP REGIONAL", 19, False)
    assert (r[2]["grupo"], r[2]["grupo_nome"], r[2]["grupo_unidades"], r[2]["ativo"]) == ("", "", 0, None)


# ── passo 3: quem e reconhecido pelo grupo ──────────────────────────────────

def test_mesmo_grupo_com_a_chave_e_o_grupo(sempre):
    tres_unidades(sempre)
    chave(sempre)
    with conexao(sempre) as con:
        d = interesse.do_cadastro(con, COMPRADOR, AGORA)
    assert d["nome"] == "COOP REGIONAL" and d["grupo"] == "COOP REGIONAL"
    assert d["erp_codigo"] == 20   # o menor ATIVO: o 10 esta inativo
    assert d["unidades"] == ["COOP REGIONAL MATRIZ", "COOP REGIONAL CHAPECO", "COOP REGIONAL XAXIM"]


def test_sem_a_chave_grupos_diferentes_ou_sem_grupo_como_hoje(sempre):
    tres_unidades(sempre)
    with conexao(sempre) as con:
        assert interesse.do_cadastro(con, COMPRADOR, AGORA)["erp_codigo"] is None   # chave desligada
    chave(sempre)
    unidade(sempre, MISTO, 40, "PLANTAGRO", grupo="111")
    unidade(sempre, MISTO, 41, "PG INSUMOS", grupo="222")
    unidade(sempre, "5549977778888", 50, "SEM GRUPO A", grupo="")
    unidade(sempre, "5549977778888", 51, "SEM GRUPO B", grupo="")
    with conexao(sempre) as con:
        for numero in (MISTO, "5549977778888"):
            d = interesse.do_cadastro(con, numero, AGORA)
            assert d["erp_codigo"] is None and d["grupo"] == "" and d["unidades"] == []


def test_uma_unidade_so_continua_pelo_cadastro(sempre):
    chave(sempre)
    unidade(sempre, COMPRADOR, 30, "COOP REGIONAL XAXIM")
    with conexao(sempre) as con:
        d = interesse.do_cadastro(con, COMPRADOR, AGORA)
    assert (d["nome"], d["erp_codigo"], d["grupo"]) == ("COOP REGIONAL XAXIM", 30, "")


def test_sem_nome_do_grupo_vale_o_nome_do_menor_codigo(sempre):
    chave(sempre)
    unidade(sempre, COMPRADOR, 30, "COOP XAXIM", grupo_nome="")
    unidade(sempre, COMPRADOR, 20, "COOP CHAPECO", grupo_nome="")
    with conexao(sempre) as con:
        assert interesse.do_cadastro(con, COMPRADOR, AGORA)["nome"] == "COOP CHAPECO"


# ── passos 4 e 5: o que ela sabe e a ficha ──────────────────────────────────

def test_os_fatos_dizem_por_quantas_unidades_ela_fala(sempre):
    tres_unidades(sempre)
    chave(sempre)
    with conexao(sempre) as con:
        d = interesse.do_cadastro(con, COMPRADOR, AGORA)
    fatos = O._fatos_do_cadastro(d, None)
    assert "Cadastro: COOP REGIONAL (fala por 3 unidades)" in fatos
    assert "não identificado" not in fatos


def test_a_ficha_diz_o_grupo_e_lista_ate_cinco():
    d = {"nome": "COOP REGIONAL", "contato_nome": "", "erp_codigo": 20, "cidade": "", "uf": "",
         "grupo": "COOP REGIONAL", "unidades": ["A", "B", "C"]}
    assert interesse._quem(d) == "COOP REGIONAL (3 unidades; código 20) — unidades: A; B; C"
    d["unidades"] = list("ABCDEF")
    assert interesse._quem(d) == "COOP REGIONAL (6 unidades; código 20)"
    d.update(grupo="", unidades=[])
    assert interesse._quem(d) == "COOP REGIONAL (código 20)"
    d["erp_codigo"] = None
    assert "cadastro não identificado" in interesse._quem(d)


# ── passo 6: o relatorio cobre as unidades do numero ────────────────────────

def test_a_ferramenta_existe_para_o_grupo_so_com_a_chave(com_relatorio):
    tres_unidades(com_relatorio)
    janela_do(com_relatorio, COMPRADOR, AGORA)
    ia = IAFalsa()
    ia.conversa = [{"texto": "Oi!"}]
    escrever(com_relatorio, SaidaFalsa(), env(), COMPRADOR, "bom dia", ia, agora=AGORA)
    assert "enviar_relatorio_de_produtos" not in ia.chamadas[0]["ferramentas"]
    chave(com_relatorio)
    ia = IAFalsa()
    ia.conversa = [{"texto": "Oi!"}]
    escrever(com_relatorio, SaidaFalsa(), env(), COMPRADOR, "bom dia de novo", ia, agora=AGORA, wamid="wamid.g2")
    assert "enviar_relatorio_de_produtos" in ia.chamadas[0]["ferramentas"]


def test_o_pedido_do_grupo_leva_o_numero_e_o_nome_do_grupo(com_relatorio):
    tres_unidades(com_relatorio)
    chave(com_relatorio)
    janela_do(com_relatorio, COMPRADOR, AGORA)
    ia = IAFalsa()
    ia.conversa = [{"ferramentas": [("enviar_relatorio_de_produtos", {})]}, {"texto": "Chega já."}]
    escrever(com_relatorio, _S["s"], env(), COMPRADOR, "manda o relatório", ia, agora=AGORA)
    p = _pedidos(com_relatorio)
    assert len(p) == 1 and (p[0]["erp_codigo"], p[0]["cliente_nome"]) == (20, "COOP REGIONAL")
    vistos = []

    def buscar(c, token, codigo, **k):
        vistos.append((codigo, k.get("numero")))
        return "pdf", PDF
    relatorio_erp.volta(com_relatorio, buscar=buscar, devolver=lambda *a: {"ok": True}, token=lambda c: "tk",
                        agora=AGORA)
    assert vistos == [(20, com_nove(COMPRADOR))]


def test_sem_a_chave_o_pedido_vai_sem_o_numero(com_relatorio):
    na_agenda(com_relatorio, COMPRADOR, codigo=30)
    janela_do(com_relatorio, COMPRADOR, AGORA)
    ia = IAFalsa()
    ia.conversa = [{"ferramentas": [("enviar_relatorio_de_produtos", {})]}, {"texto": "Chega já."}]
    escrever(com_relatorio, _S["s"], env(), COMPRADOR, "manda o relatório", ia, agora=AGORA)
    vistos = []

    def buscar(c, token, codigo, **k):
        vistos.append((codigo, k))
        return "pdf", PDF
    relatorio_erp.volta(com_relatorio, buscar=buscar, devolver=lambda *a: {"ok": True}, token=lambda c: "tk",
                        agora=AGORA)
    assert vistos == [(30, {})]


def test_o_boletim_com_a_chave_leva_o_numero(com_relatorio):
    unidade(com_relatorio, MISTO, 40, "PLANTAGRO", grupo="111")
    unidade(com_relatorio, MISTO, 41, "PG INSUMOS", grupo="222")
    chave(com_relatorio)
    with conexao(com_relatorio) as con:
        assert relatorio_erp.codigo_do_relatorio(con, {"id": 7, "erp_codigo": 41, "whatsapp": MISTO}) == 41
        assert relatorio_erp.codigo_do_relatorio(con, {"id": None, "erp_codigo": 41, "whatsapp": MISTO}) is None
        assert relatorio_erp.por_numero(con) is True


def test_numero_fora_do_grupo_nao_tenta_de_novo_e_a_ficha_diz(com_relatorio):
    tres_unidades(com_relatorio)
    chave(com_relatorio)
    janela_do(com_relatorio, COMPRADOR, AGORA)
    ia = IAFalsa()
    ia.conversa = [{"ferramentas": [("enviar_relatorio_de_produtos", {})]}, {"texto": "Chega já."}]
    escrever(com_relatorio, _S["s"], env(), COMPRADOR, "manda o relatório", ia, agora=AGORA)

    def buscar(c, token, codigo, **k):
        raise erp.NumeroForaDoGrupo("o número não está em nenhuma unidade do cadastro")
    r = relatorio_erp.volta(com_relatorio, buscar=buscar, devolver=lambda *a: {"ok": True}, token=lambda c: "tk",
                            agora=AGORA)
    assert r["fora_do_cadastro"] == 1 and r["falharam"] == 0
    p = _pedidos(com_relatorio)[0]
    assert (p["estado"], p["tentativas"]) == ("fora_do_cadastro", 0)
    s = _S["s"]   # a mesma saida do teste: uma nova repete os wamid
    with conexao(com_relatorio) as con:
        relatorio_erp.mandar(con, s, agora=AGORA + timedelta(minutes=1))
    assert any("Não foi possível gerar o seu relatório" in str(m[2]) for m in s.enviadas if m[1] == COMPRADOR)
    i = ler(com_relatorio, "SELECT relatorio FROM atendimento.interesses")[0]
    assert i["relatorio"] == relatorio_erp.FICHA_NAO["fora_do_cadastro"]


def test_o_cliente_do_erp_manda_o_numero_e_traduz_o_404_dele(cfg, monkeypatch):
    urls = []

    def abrir(pedido, **k):
        urls.append(pedido.full_url)
        return _Resposta(PDF, "application/pdf")
    monkeypatch.setattr(erp.urllib.request, "urlopen", abrir)
    assert erp.relatorio_de_produtos(cfg, "tk", 7, numero="+55 49 93333-4444") == ("pdf", PDF)
    assert erp.relatorio_de_produtos(cfg, "tk", 7) == ("pdf", PDF)
    assert urls[0].endswith("/7.pdf?numero=5549933334444") and urls[1].endswith("/7.pdf")

    def fora(*a, **k):
        raise _http(404, "O número não está em nenhuma unidade deste cliente")
    monkeypatch.setattr(erp.urllib.request, "urlopen", fora)
    with pytest.raises(erp.NumeroForaDoGrupo):
        erp.relatorio_de_produtos(cfg, "tk", 7, numero="5549933334444")
    with pytest.raises(erp.ErpIndisponivel) as e:   # sem o numero, a mesma frase nao e a recusa do numero
        erp.relatorio_de_produtos(cfg, "tk", 7)
    assert not isinstance(e.value, erp.NumeroForaDoGrupo)


# ── passo 7: a chave e o /saude ─────────────────────────────────────────────

def test_o_script_recusa_sem_o_grupo_na_agenda_e_liga_com_ele(base, monkeypatch, capsys):
    script = _script()
    monkeypatch.setattr(script.config, "carregar", lambda *a, **k: base)
    monkeypatch.setattr(script, "_cfg_das_telas", lambda: base)
    monkeypatch.setattr(script.erp, "conferir_relatorio", lambda c: "")
    monkeypatch.setattr("sys.argv", ["olivia.py", "ligar-grupo"])
    assert script.main() == 1 and "ainda nao traz o grupo" in capsys.readouterr().out
    unidade(base, COMPRADOR, 30, "COOP XAXIM")
    monkeypatch.setattr(script.erp, "conferir_relatorio", lambda c: "o ERP não respondeu")
    assert script.main() == 1 and "porta do relatorio" in capsys.readouterr().out
    monkeypatch.setattr(script.erp, "conferir_relatorio", lambda c: "")
    assert script.main() == 0 and "pelo grupo (#2163): LIGADO" in capsys.readouterr().out
    monkeypatch.setattr("sys.argv", ["olivia.py", "desligar-grupo"])
    assert script.main() == 0
    with conexao(base) as con:
        assert interesse.reconhece_grupo(con) is False


def test_a_saude_publica_a_chave_do_grupo(com_relatorio):
    from fastapi.testclient import TestClient
    from backend import recepcionista as R
    chave(com_relatorio)
    with TestClient(R.criar_app(com_relatorio, saida=SaidaFalsa(), trabalhador=False)) as t:
        assert t.get("/saude").json()["olivia_grupo"] == "ligada"
