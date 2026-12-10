"""#2436: as rotas da tela Chaves -- so para os logins liberados, ligar e desligar com historico e recusa com o
motivo, as chaves de ambiente so lidas do /saude, o estado interno fora da resposta."""
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from backend import rotas_chaves, seguranca
from backend.banco import conexao
from backend.main import CABECALHO_DA_TELA, criar_app

SAUDE = {"de_pe": True, "olivia": "ligada", "porteiro": "desligada", "termo_reprovacao": "ligada",
         "subiu_em": "2026-12-06T16:11:00+00:00"}


def _usuarios(cfg):
    with conexao(cfg) as con:
        con.execute("INSERT INTO casa.usuarios (login, nome, senha_hash) VALUES ('maicon', 'Maicon', %s), "
                    "('fran', 'Fran', %s)", (seguranca.gerar_hash("senha-de-teste-1"),
                                             seguranca.gerar_hash("senha-de-teste-1")))
    seguranca.limpar_erros("maicon")
    seguranca.limpar_erros("fran")


@pytest.fixture
def tela(cfg, monkeypatch):
    _usuarios(cfg)
    monkeypatch.setattr(rotas_chaves, "_ler_saude", lambda c: dict(SAUDE))
    abertos = []

    def entrar(login, **trocas):
        c = TestClient(criar_app(replace(cfg, **{"erp_segredo": "", "chaves_logins": ("maicon",), **trocas})),
                       headers={CABECALHO_DA_TELA: "1"})
        c.__enter__()
        abertos.append(c)
        assert c.post("/api/entrar", json={"login": login, "senha": "senha-de-teste-1"}).status_code == 200
        return c
    yield entrar
    for c in abertos:
        c.__exit__(None, None, None)


def test_fora_da_lista_toma_403_nas_tres_rotas(tela):
    c = tela("fran")
    assert c.get("/api/chaves/permitido").json() == {"permitido": False}
    assert c.get("/api/chaves").status_code == 403
    assert c.post("/api/chaves/boletos.receber/ligar").status_code == 403
    assert c.post("/api/chaves/boletos.receber/desligar").status_code == 403


def test_sem_a_variavel_ninguem_entra(cfg, tela):
    c = tela("maicon", chaves_logins=())
    assert c.get("/api/chaves/permitido").json() == {"permitido": False}
    assert c.get("/api/chaves").status_code == 403


def test_a_tela_mostra_os_grupos_o_servidor_e_esconde_o_estado_interno(cfg, tela):
    c = tela("maicon")
    assert c.get("/api/chaves/permitido").json() == {"permitido": True}
    d = c.get("/api/chaves").json()
    nomes = [g["nome"] for g in d["grupos"]]
    assert nomes == ["OlivIA", "Envios e material", "Chamados no WhatsApp", "Recepção", "Campo e clientes"]
    todas = {k["chave"]: k for g in d["grupos"] for k in g["chaves"]}
    assert todas["olivia.sonda_distante"]["padrao"] is True and todas["olivia.sonda_distante"]["ligada"] is True
    assert todas["envio.segurar"]["muda_em"] == "a tela Envios"
    assert "ligar no servidor" not in todas["material.personalizado"]["liga_so_no_servidor"]
    assert todas["material.personalizado"]["liga_so_no_servidor"]
    # 34 desde o #1288 (envio.responsavel_segue_erp)
    assert d["contagem"]["ligadas"] + d["contagem"]["desligadas"] == 40 and d["contagem"]["servidor"] == 3   # #2594: olivia.atende_cooperante; #1927: + 2; #2543: olivia.confronta_cadastro
    assert {s["chave"]: s["estado"] for s in d["servidor"]["chaves"]} == {
        "OLIVIA_FALA": "ligada", "AXIAATENDE_PORTEIRO": "desligada", "TERMO_REPROVACAO_ATIVO": "ligada"}
    numeros = {n["chave"] for n in d["numeros"]}
    assert "olivia.espera_rajada_s" in numeros and "boas_vindas" in numeros
    texto = repr(d)
    for interno in ("pendencias.cursor", "olivia.vigia_dia", "fretes.copiado_em", "campo.produtos"):
        assert interno not in texto


def test_ligar_e_desligar_gravam_o_historico_com_o_nome(cfg, tela):
    c = tela("maicon")
    assert c.post("/api/chaves/boletos.receber/ligar").json() == {"chave": "boletos.receber", "ligada": True}
    assert c.post("/api/chaves/boletos.receber/desligar").status_code == 200
    d = c.get("/api/chaves").json()
    m = d["mudancas"]
    assert [(x["chave"], x["antes"], x["depois"], x["quem"], x["por"]) for x in m] == [
        ("boletos.receber", "ligada", "desligada", "Maicon", "tela"), ("boletos.receber", "", "ligada", "Maicon", "tela")]
    item = {k["chave"]: k for g in d["grupos"] for k in g["chaves"]}["boletos.receber"]
    assert item["desde"]["quem"] == "Maicon" and item["desde"]["registrado"] is True and item["ligada"] is False


def test_pre_requisito_faltando_responde_recusa_com_o_motivo(cfg, tela):
    c = tela("maicon")
    with conexao(cfg) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'false'::jsonb WHERE chave = 'olivia.conduz_venda'")
    r = c.post("/api/chaves/olivia.qualifica_produtor/ligar")
    assert r.status_code == 422 and "ligue-a antes" in r.json()["detail"]
    with conexao(cfg) as con:
        assert con.execute("SELECT count(*) AS n FROM atendimento.chaves_mudancas").fetchone()["n"] == 0


@pytest.mark.parametrize("chave", ["OLIVIA_FALA", "olivia.espera_rajada_s", "pendencias.cursor", "envio.segurar"])
def test_ambiente_numero_e_estado_sao_recusados(cfg, tela, chave):
    c = tela("maicon")
    assert c.post("/api/chaves/%s/ligar" % chave).status_code == 422


def test_material_liga_so_no_servidor(cfg, tela):
    c = tela("maicon")
    r = c.post("/api/chaves/material.personalizado/ligar")
    assert r.status_code == 422 and "ligar no servidor" in r.json()["detail"]


def test_recepcionista_fora_do_ar_nao_derruba_a_tela(cfg, tela, monkeypatch):
    def fora(c):
        raise ConnectionError("recusada")
    monkeypatch.setattr(rotas_chaves, "_ler_saude", fora)
    c = tela("maicon")
    d = c.get("/api/chaves").json()
    assert d["servidor"]["lido"] is False and "não consegui ler" in d["servidor"]["erro"]
    assert all(s["estado"] is None for s in d["servidor"]["chaves"]) and d["grupos"]


def test_o_canal_de_campo_da_tela_destinos_entra_no_historico(cfg, tela):
    c = tela("fran")
    assert c.put("/api/ajustes/campo", json={"ligado": True}).json() == {"campo_ligado": True}
    with conexao(cfg) as con:
        r = con.execute("SELECT chave, depois, quem, por FROM atendimento.chaves_mudancas").fetchone()
    assert dict(r) == {"chave": "campo.ligado", "depois": True, "quem": "Fran", "por": "tela"}


def test_2594_o_editor_de_valor_so_nas_fichas_editaveis(cfg, tela):
    """#2594 (D8): o PUT grava a lista do anuncio de cooperantes com historico; recusa o que nao e editavel e o
    numero que nao e so digito; o GET traz o valor inteiro e os destinos ativos para o editor."""
    c = tela("maicon")
    r = c.put("/api/chaves/olivia.cooperante_anuncios/valor", json={"valor": ["120214000000000001"]})
    assert r.status_code == 200
    assert c.put("/api/chaves/olivia.cooperante_anuncios/valor", json={"valor": ["x1"]}).status_code == 422
    assert c.put("/api/chaves/olivia.qualifica_estados/valor", json={"valor": ["SC"]}).status_code == 422
    d = c.get("/api/chaves").json()
    item = next(n for n in d["numeros"] if n["chave"] == "olivia.cooperante_anuncios")
    assert item["edita"] is True and item["bruto"] == ["120214000000000001"]
    assert any(x["nome"] == "Djeison de Oliveira" for x in d["destinos"])
    assert tela("fran").put("/api/chaves/olivia.cooperante_anuncios/valor", json={"valor": []}).status_code == 403
