"""#2436: a lista unica das chaves (D2), o historico (089, D8) e o caminho unico de gravar (D6, D9)."""
import json

import pytest

from backend import chaves, migracoes, motor
from backend.banco import conexao


def _valor(con, chave):
    r = con.execute("SELECT valor FROM atendimento.ajustes WHERE chave = %s", (chave,)).fetchone()
    return None if r is None else r["valor"]


def _historico(con, chave=None):
    sql = "SELECT chave, antes, depois, quem, por FROM atendimento.chaves_mudancas"
    args = ()
    if chave:
        sql += " WHERE chave = %s"
        args = (chave,)
    return [dict(r) for r in con.execute(sql + " ORDER BY id", args)]


@pytest.fixture
def banco(cfg):
    """O banco recem-migrado, sem os dois ajustes que o conftest poe para os testes de antes."""
    with conexao(cfg) as con:
        con.execute("DELETE FROM atendimento.ajustes WHERE chave IN ('olivia.espera_rajada_s', "
                    "'olivia.filtra_fornecedor')")
    return cfg


# ── a lista ──────────────────────────────────────────────────────────────────────────────────────────────

def test_toda_ficha_tem_o_essencial_e_grupo_conhecido():
    assert len(chaves.FICHAS) == len(chaves.FICHAS_LISTA)   # nenhuma chave repetida
    for f in chaves.FICHAS_LISTA:
        assert f.nome and f.faz and f.chamado.startswith("#"), f.chave
        assert f.grupo in chaves.GRUPOS and f.tipo in (chaves.LIGA, chaves.NUMERO, chaves.TEXTO, chaves.LISTA,
                                                         chaves.ESTADO), f.chave
        if f.tipo == chaves.LIGA and not f.muda_em:
            assert f.ao_desligar and f.ao_ligar and f.origem, f.chave
            assert isinstance(f.padrao, bool), f.chave
    for chave in chaves.REQUISITOS:
        assert chaves.FICHAS[chave].requisito, chave


def test_o_estado_de_um_banco_recem_migrado(banco):
    """32 chaves de liga/desliga com botao; as tres sem migracao valem o padrao, ligadas."""
    with conexao(banco) as con:
        est = chaves.estado(con)
        liga = [e for e in est if e["ficha"].tipo == chaves.LIGA and not e["ficha"].muda_em]
        assert len(liga) == 40   # #2594: olivia.atende_cooperante; #1927: pedido.envio_ao_comprador e pedido.com_imagem; #2445: logistica.envia_banner; #1288: envio.responsavel_segue_erp; #2520: as duas da logistica; #2543: olivia.confronta_cadastro
        por_chave = {e["ficha"].chave: e for e in est}
        for k in ("olivia.ficha_de_empresa", "olivia.filtra_fornecedor", "olivia.sonda_distante"):
            assert por_chave[k]["padrao"] is True and por_chave[k]["ligada"] is True
        # o valor em vigor bate com o codigo que le cada chave
        from backend import (boletos, campo, casa, clientes_do_dia, cooperante, envio, fretes_erp, interesse,
                             internos, olivia, proposta_frete, relatorio_erp, roteador, textos_do_envio)
        leitores = {
            "olivia.atende_carteira": interesse.ligado, "olivia.carteira_sempre": interesse.sempre_ligado,
            "olivia.reconhece_grupo": interesse.reconhece_grupo, "olivia.envia_relatorio": relatorio_erp.ligado,
            "olivia.textos_do_envio": textos_do_envio.ligada, "olivia.conduz_vaga": olivia.conduz_vaga,
            "olivia.conduz_venda": olivia.conduz_venda, "olivia.ve_fretes": fretes_erp.ligado,
            "boletos.receber": boletos.ligado if hasattr(boletos, "ligado") else None,
            "material.personalizado": envio.material_personalizado, "resumo.espera_calado": envio.resumo_espera_calado,
            "campo.ligado": campo.ligado, "campo.lote_pelo_envio": campo.lote_pelo_envio,
            "clientes.ligado": clientes_do_dia.ligado, "cooperante.resposta_padrao": cooperante.ligado,
            "interno.ligado": internos.ligado, "roteador.ligado": roteador.ligado,
            "olivia.filtra_fornecedor": olivia.filtra_fornecedor,
        }
        for k, ler in leitores.items():
            if ler is not None:
                assert por_chave[k]["ligada"] is bool(ler(con)), k
        assert por_chave["olivia.atende_casa"]["ligada"] is (motor._ajuste(con, casa.AJUSTE, False) is True)
        assert por_chave["olivia.proposta_frete"]["ligada"] is (motor._ajuste(con, proposta_frete.AJUSTE, False) is True)
        assert por_chave["portao.ligado"]["ligada"] is (motor._ajuste(con, "portao.ligado", True) is not False)


def test_nasce_na_bate_com_o_banco_recem_migrado(banco):
    """Ficha com `nasce_na` tem linha num banco recem-migrado; sem `nasce_na`, nao tem (vale o padrao)."""
    with conexao(banco) as con:
        presentes = {r["chave"] for r in con.execute("SELECT chave FROM atendimento.ajustes")}
    erradas = [(f.chave, f.nasce_na) for f in chaves.FICHAS_LISTA
               if f.tipo != chaves.ESTADO and bool(f.nasce_na) != (f.chave in presentes)]
    assert erradas == []


# ── a migracao ───────────────────────────────────────────────────────────────────────────────────────────

def test_a_089_vai_volta_e_vai_de_novo(cfg):
    with conexao(cfg) as con:
        antes = {r["chave"]: r["valor"] for r in con.execute("SELECT chave, valor FROM atendimento.ajustes")}
        con.execute((migracoes.PASTA / "089_chaves_mudancas_VOLTA.sql").read_text(encoding="utf-8"))
        assert con.execute("SELECT to_regclass('atendimento.chaves_mudancas') AS t").fetchone()["t"] is None
    assert migracoes.aplicar(cfg) == ["089_chaves_mudancas.sql"]
    assert migracoes.aplicar(cfg) == []
    with conexao(cfg) as con:
        depois = {r["chave"]: r["valor"] for r in con.execute("SELECT chave, valor FROM atendimento.ajustes")}
    assert depois == antes   # nenhuma linha de ajustes mudou


# ── o caminho unico de gravar ────────────────────────────────────────────────────────────────────────────

def test_desligar_e_ligar_gravam_o_historico(banco):
    with conexao(banco) as con:
        assert chaves.mudar(con, "boletos.receber", True, "Maicon", "tela") == ""   # ausente: ganha a linha
        assert _valor(con, "boletos.receber") is True
        assert chaves.mudar(con, "boletos.receber", False, "Maicon", "tela") == ""
        assert chaves.mudar(con, "boletos.receber", False, "Maicon", "tela") == ""  # igual: sem linha nova
        h = _historico(con, "boletos.receber")
    assert h == [{"chave": "boletos.receber", "antes": None, "depois": True, "quem": "Maicon", "por": "tela"},
                 {"chave": "boletos.receber", "antes": True, "depois": False, "quem": "Maicon", "por": "tela"}]


def test_chave_ausente_ligada_por_padrao_ganha_a_linha_ao_desligar(banco):
    with conexao(banco) as con:
        assert _valor(con, "olivia.sonda_distante") is None
        assert chaves.mudar(con, "olivia.sonda_distante", False, "", "script") == ""
        assert _valor(con, "olivia.sonda_distante") is False
        assert _historico(con, "olivia.sonda_distante")[0]["antes"] is None


@pytest.mark.parametrize("chave, motivo", [
    ("nao.existe", "nao esta na lista"),
    ("olivia.espera_rajada_s", "nao e de liga/desliga"),
    ("boas_vindas", "nao e de liga/desliga"),
    ("envio.segurar", "a tela Envios"),
])
def test_recusa_o_que_nao_e_chave_de_liga_desliga(banco, chave, motivo):
    with conexao(banco) as con:
        antes = _valor(con, chave)
        assert motivo in chaves.mudar(con, chave, True, "Maicon", "tela")
        assert _valor(con, chave) == antes and _historico(con) == []


def test_pre_requisito_faltando_recusa_sem_gravar_nada(banco):
    with conexao(banco) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'false'::jsonb WHERE chave = 'olivia.conduz_venda'")
        motivo = chaves.mudar(con, "olivia.qualifica_produtor", True, "Maicon", "tela")
        assert "ligue-a antes" in motivo
        assert _valor(con, "olivia.qualifica_produtor") is False and _historico(con) == []
        # desligar nunca pede pre-requisito
        assert chaves.mudar(con, "olivia.qualifica_produtor", False, "Maicon", "tela") == ""


def test_a_porta_do_erp_e_conferida_com_a_cfg_dada(banco, monkeypatch):
    from backend import erp
    vistas = []
    monkeypatch.setattr(erp, "conferir_relatorio", lambda c: vistas.append(c) or "o ERP não respondeu")
    with conexao(banco) as con:
        motivo = chaves.mudar(con, "olivia.envia_relatorio", True, "Maicon", "tela", cfg=lambda: "CFG")
        assert motivo == "a porta do relatorio no ERP nao respondeu: o ERP não respondeu" and vistas == ["CFG"]
        monkeypatch.setattr(erp, "conferir_relatorio", lambda c: "")
        assert chaves.mudar(con, "olivia.envia_relatorio", True, "Maicon", "tela", cfg=lambda: "CFG") == ""
        assert _valor(con, "olivia.envia_relatorio") is True


def test_material_liga_so_no_servidor_e_desliga_pela_tela(banco):
    with conexao(banco) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'true'::jsonb WHERE chave = 'material.personalizado'")
        assert chaves.mudar(con, "material.personalizado", False, "Maicon", "tela") == ""
        assert "ligar no servidor" in chaves.mudar(con, "material.personalizado", True, "Maicon", "tela")
        assert _valor(con, "material.personalizado") is False


def test_chave_que_nasce_na_migracao_sem_a_linha_recusa(banco):
    with conexao(banco) as con:
        con.execute("DELETE FROM atendimento.ajustes WHERE chave = 'olivia.conduz_venda'")
        assert "migracao 070" in chaves.mudar(con, "olivia.conduz_venda", True, "", "script")
        assert _valor(con, "olivia.conduz_venda") is None


def test_gravar_valor_de_numero_e_lista(banco):
    with conexao(banco) as con:
        assert chaves.gravar_valor(con, "olivia.espera_rajada_s", 8, "conta", "script") is True
        assert _valor(con, "olivia.espera_rajada_s") == 8
        assert chaves.gravar_valor(con, "olivia.culturas_da_linha", ["Aveia"], "conta", criar=False) is True
        con.execute("DELETE FROM atendimento.ajustes WHERE chave = 'pendencias.juntar_minutos'")
        assert chaves.gravar_valor(con, "pendencias.juntar_minutos", 1, "conta", criar=False) is False
        h = _historico(con)
        with pytest.raises(ValueError):
            chaves.gravar_valor(con, "boletos.receber", True, "conta")
    assert [(x["chave"], x["antes"], x["depois"]) for x in h] == [
        ("olivia.espera_rajada_s", None, 8), ("olivia.culturas_da_linha", h[1]["antes"], ["Aveia"])]
    assert json.dumps(h[1]["depois"]) == '["Aveia"]'
