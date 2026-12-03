"""#2147: a OlivIA oferece o relatorio de produtos ao cliente da carteira, e o sistema envia o PDF -- a migracao
083, o cliente da porta do ERP (#2148), a ferramenta, a instrucao e a trava de fala, a volta das telas, o envio do
recepcionista, a ficha, a chave, o /saude e o vigia.
Spec: docs/specs/2026-12-01-olivia-envia-o-relatorio-de-produtos-ao-cliente.md; plano, passos 1 a 8."""
import io
import json
import os
import time
import urllib.error
from dataclasses import replace
from datetime import datetime, timedelta

import psycopg
import pytest

from backend import erp, interesse, migracoes, relatorio_erp
from backend import olivia as O
from backend.banco import conexao
from tests.saida_falsa import IAFalsa, SaidaFalsa
from tests.test_2129_carteira_sempre import AGORA, SO_CADASTRO, _script, env, na_agenda, sempre  # noqa: F401
from tests.test_olivia_carteira import base, imagens, janela_do, ler, ligada, resumos  # noqa: F401
from tests.test_olivia_carteira import escrever

ANA = "5549912340000"
_S = {}   # uma saida falsa por teste: cada SaidaFalsa nova repete os mesmos wamid
PDF = b"%PDF-1.7 relatorio de mentira"


@pytest.fixture
def com_relatorio(sempre, tmp_path):
    with conexao(sempre) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'true'::jsonb WHERE chave = %s", (relatorio_erp.AJUSTE,))
    _S["s"] = SaidaFalsa()
    return replace(sempre, envios_pasta=tmp_path / "envios", erp_segredo="segredo-de-teste", erp_agente="ATENDIMENTO")


def _pedir(cfg, numero=SO_CADASTRO, agora=AGORA, wamid="wamid.pede", resp=("Ana Souza", ANA), agenda=True):
    if agenda:
        na_agenda(cfg, numero, resp=resp)
        janela_do(cfg, ANA, agora - timedelta(hours=1))
    janela_do(cfg, numero, agora)
    s, ia = _S["s"], IAFalsa()
    ia.conversa = [{"ferramentas": [("enviar_relatorio_de_produtos", {})]}, {"texto": "Chega aqui em instantes."}]
    escrever(cfg, s, env(), numero, "quero sim, manda o relatório", ia, agora=agora, wamid=wamid)
    return s, ia


def _pedidos(cfg):
    return ler(cfg, "SELECT * FROM atendimento.relatorios_pedidos ORDER BY id")


def _volta(cfg, resposta=("pdf", PDF), agora=AGORA, devolver=None):
    vistos = []

    def buscar(c, token, codigo):
        vistos.append(codigo)
        if isinstance(resposta, Exception):
            raise resposta
        return resposta
    r = relatorio_erp.volta(cfg, buscar=buscar, devolver=devolver or (lambda *a: {"ok": True, "novo": True}),
                            token=lambda c: "tk", agora=agora)
    return r, vistos


# ── passo 1: a migracao ─────────────────────────────────────────────────────

def test_a_083_nasce_desligada_e_a_volta_tira_tudo(cfg):
    with conexao(cfg) as con:
        assert relatorio_erp.ligado(con) is False
        con.execute((migracoes.PASTA / "083_relatorio_de_produtos_VOLTA.sql").read_text(encoding="utf-8"))
        assert con.execute("SELECT to_regclass('atendimento.relatorios_pedidos') AS t").fetchone()["t"] is None
        assert con.execute("SELECT 1 FROM atendimento.ajustes WHERE chave = %s", (relatorio_erp.AJUSTE,)).fetchone() is None
    assert migracoes.aplicar(cfg) == ["083_relatorio_de_produtos.sql"]
    with conexao(cfg) as con:
        assert relatorio_erp.ligado(con) is False
        d = con.execute("""SELECT pg_get_constraintdef(oid) AS d FROM pg_constraint
                            WHERE conname = 'relatorios_pedidos_estado'""").fetchone()["d"]
    for estado in ("pedido", "pronto", "enviado", "sem_compra", "falhou", "expirou"):
        assert "'%s'" % estado in d
    assert psycopg   # o import fica para quem testar a escrita


# ── passo 2: o cliente da porta ─────────────────────────────────────────────

class _Resposta(io.BytesIO):
    def __init__(self, dados, tipo):
        super().__init__(dados)
        self.headers = {"Content-Type": tipo}

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _http(codigo, detalhe=None):
    corpo = io.BytesIO(json.dumps({"detail": detalhe}).encode() if detalhe else b"")
    return urllib.error.HTTPError("http://x", codigo, "erro", {}, corpo)


@pytest.mark.parametrize("resposta,esperado", [
    ((PDF, "application/pdf"), ("pdf", PDF)),
    ((b'{"motivo": "sem_compra"}', "application/json"), ("sem_compra", None)),
])
def test_o_cliente_le_o_pdf_e_o_sem_compra(cfg, monkeypatch, resposta, esperado):
    monkeypatch.setattr(erp.urllib.request, "urlopen", lambda *a, **k: _Resposta(*resposta))
    assert erp.relatorio_de_produtos(cfg, "tk", 7) == esperado


@pytest.mark.parametrize("falha,frase", [
    (_http(403), "CRM.REL"), (_http(500), "respondeu 500"), (TimeoutError(), "não respondeu"),
    (_http(404, "cadastro não é cliente ativo"), "não é cliente ativo"), (_http(404, "Not Found"), "#2148"),
])
def test_o_cliente_traduz_cada_falha(cfg, monkeypatch, falha, frase):
    def abrir(*a, **k):
        raise falha
    monkeypatch.setattr(erp.urllib.request, "urlopen", abrir)
    with pytest.raises(erp.ErpIndisponivel, match=frase):
        erp.relatorio_de_produtos(cfg, "tk", 7)


def test_o_cliente_recusa_resposta_estranha_e_nao_tenta_sem_segredo(cfg, monkeypatch):
    monkeypatch.setattr(erp.urllib.request, "urlopen", lambda *a, **k: _Resposta(b"<html>", "text/html"))
    with pytest.raises(erp.ErpIndisponivel, match="inesperado"):
        erp.relatorio_de_produtos(cfg, "tk", 7)
    with pytest.raises(erp.ErpIndisponivel, match="não está ligada"):
        erp.token_do_relatorio(replace(cfg, erp_segredo=""))


def test_a_conferencia_aceita_o_404_do_cadastro_e_recusa_a_rota_ausente(cfg, monkeypatch):
    ligado = replace(cfg, erp_segredo="s", erp_agente="ATENDIMENTO")
    monkeypatch.setattr(erp, "_token", lambda c: "tk")
    monkeypatch.setattr(erp.urllib.request, "urlopen",
                        lambda *a, **k: (_ for _ in ()).throw(_http(404, "cadastro não é cliente ativo")))
    assert erp.conferir_relatorio(ligado) == ""
    monkeypatch.setattr(erp.urllib.request, "urlopen", lambda *a, **k: (_ for _ in ()).throw(_http(404, "Not Found")))
    assert "#2148" in erp.conferir_relatorio(ligado)


# ── passo 3: a ferramenta ───────────────────────────────────────────────────

def test_aceitou_grava_um_pedido_e_ela_diz_que_chega(com_relatorio):
    s, ia = _pedir(com_relatorio)
    assert "enviar_relatorio_de_produtos" in ia.chamadas[0]["ferramentas"]
    (p,) = _pedidos(com_relatorio)
    assert (p["estado"], p["erp_codigo"], p["numero"], p["cliente_nome"]) == ("pedido", 5475, SO_CADASTRO,
                                                                            "AGRO REAL INSUMOS LTDA")
    assert p["interesse_id"] is not None
    assert "Pedido registrado" in ia.chamadas[1]["mensagens"][-1]["content"][0]["content"]
    assert s.ultima[2] == "Chega aqui em instantes."


def test_em_curso_ou_ja_enviado_hoje_nao_grava_outro(com_relatorio):
    _pedir(com_relatorio)
    _, ia = _pedir(com_relatorio, agora=AGORA + timedelta(minutes=1), wamid="wamid.2", agenda=False)
    assert len(_pedidos(com_relatorio)) == 1 and "a caminho" in ia.chamadas[1]["mensagens"][-1]["content"][0]["content"]
    with conexao(com_relatorio) as con:
        con.execute("""UPDATE atendimento.relatorios_pedidos SET estado = 'enviado', enviado_em = %s""",
                    (AGORA + timedelta(minutes=2),))
    _, ia = _pedir(com_relatorio, agora=AGORA + timedelta(hours=3), wamid="wamid.3", agenda=False)
    assert len(_pedidos(com_relatorio)) == 1
    assert "JÁ FOI enviado" in ia.chamadas[1]["mensagens"][-1]["content"][0]["content"]


def test_numero_em_dois_cadastros_ou_chave_desligada_a_ferramenta_nao_existe(com_relatorio):
    na_agenda(com_relatorio, "5549911112222", codigo=1, nome="UM")
    na_agenda(com_relatorio, "5549911112222", codigo=2, nome="DOIS")
    ia = IAFalsa()
    ia.conversa = [{"texto": "Oi!"}]
    escrever(com_relatorio, SaidaFalsa(), env(), "5549911112222", "bom dia", ia, agora=AGORA)
    assert "enviar_relatorio_de_produtos" not in ia.chamadas[0]["ferramentas"]
    na_agenda(com_relatorio, SO_CADASTRO)
    with conexao(com_relatorio) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'false'::jsonb WHERE chave = %s", (relatorio_erp.AJUSTE,))
    ia = IAFalsa()
    ia.conversa = [{"texto": "Oi!"}]
    escrever(com_relatorio, SaidaFalsa(), env(), SO_CADASTRO, "bom dia", ia, agora=AGORA, wamid="wamid.x")
    assert "enviar_relatorio_de_produtos" not in ia.chamadas[0]["ferramentas"]
    assert "RELATÓRIO DE PRODUTOS" not in ia.chamadas[0]["sistema"]


# ── passo 4: a instrucao e a trava ──────────────────────────────────────────

def test_quem_veio_pelo_boletim_recebe_mesmo_com_o_numero_em_dois_cadastros(com_relatorio):
    """A ponte de 02/12/2026 (ate o #2163): o do boletim traz o cadastro do envio; o do cadastro continua barrado."""
    na_agenda(com_relatorio, "5549911112222", codigo=1, nome="UM")
    na_agenda(com_relatorio, "5549911112222", codigo=2, nome="DOIS")
    with conexao(com_relatorio) as con:
        do_boletim = {"id": 7, "erp_codigo": 2, "whatsapp": "5549911112222"}
        do_cadastro = {"id": None, "erp_codigo": 2, "whatsapp": "5549911112222"}
        assert relatorio_erp.codigo_do_relatorio(con, do_boletim) == 2
        assert relatorio_erp.codigo_do_relatorio(con, do_cadastro) is None
        assert relatorio_erp.codigo_do_relatorio(con, {"id": 7, "erp_codigo": None, "whatsapp": "5549911112222"}) is None


def test_quem_escreve_em_resposta_ao_boletim_tem_a_ferramenta_do_relatorio(com_relatorio, imagens):
    """Vigia do Boletim 2 (03/12/2026, Copermap e Verdes Campos): o cliente que ESCREVE em vez de tocar ouviu a
    oferta do contato, e nao a do relatorio. A ferramenta tem de estar na lista dele tambem."""
    from tests.test_olivia_carteira import QUINTA_10H, mandar
    s, env, numero = mandar(com_relatorio, imagens)
    ia = IAFalsa()
    ia.conversa = [{"ferramentas": [("mandar_material", {})]}, {"texto": "Oi! Mandei as páginas."}]
    escrever(com_relatorio, s, env, numero, "Oi", ia, agora=QUINTA_10H + timedelta(hours=7))
    assert "enviar_relatorio_de_produtos" in ia.chamadas[0]["ferramentas"]
    assert "13. RELATÓRIO DE PRODUTOS" in ia.chamadas[0]["sistema"]
    assert "RELATÓRIO VEM ANTES DO CONTATO" in ia.chamadas[0]["sistema"]
    volta = ia.chamadas[1]["mensagens"][-1]["content"][0]["content"]   # o que a ferramenta mandou dizer
    assert "ofereça o RELATÓRIO" in volta and "NÃO ofereça o contato" in volta


def test_a_regra_do_relatorio_so_com_a_chave(sempre):
    with conexao(sempre) as con:
        assert "RELATÓRIO DE PRODUTOS" not in O.instrucao_da_carteira(con)
        con.execute("UPDATE atendimento.ajustes SET valor = 'true'::jsonb WHERE chave = %s", (relatorio_erp.AJUSTE,))
        t = O.instrucao_da_carteira(con)
    assert "13. RELATÓRIO DE PRODUTOS" in t and "boleto, carga, nota ou qualidade" in t and "BASE DA EMPRESA" in t


def test_enviei_o_relatorio_sem_envio_e_trocado_e_contado(com_relatorio):
    na_agenda(com_relatorio, SO_CADASTRO)
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Pronto, enviei o relatório para você!"}]
    escrever(com_relatorio, s, env(), SO_CADASTRO, "manda o relatório", ia, agora=AGORA)
    assert s.ultima[2] == relatorio_erp.A_CAMINHO
    assert O.RECUSADA_RELATORIO in resumos(com_relatorio)


def test_a_frase_de_a_caminho_nao_cai_na_trava():
    assert not relatorio_erp.PROMETEU.search(O._sem_acento(relatorio_erp.A_CAMINHO))
    assert not relatorio_erp.PROMETEU.search(O._sem_acento("Quer que eu te mande o relatório do que comprou?"))
    assert relatorio_erp.PROMETEU.search(O._sem_acento("Segue o relatório, João."))


# ── passo 5: a volta das telas ──────────────────────────────────────────────

def test_a_volta_grava_o_pdf_e_marca_pronto(com_relatorio):
    _pedir(com_relatorio)
    r, vistos = _volta(com_relatorio)
    (p,) = _pedidos(com_relatorio)
    assert vistos == [5475] and r["prontos"] == 1 and p["estado"] == "pronto"
    assert p["arquivo"].endswith("%d-relatorio-de-produtos.pdf" % p["id"])
    assert open(p["arquivo"], "rb").read() == PDF


def test_sem_compra_e_tres_falhas(com_relatorio):
    _pedir(com_relatorio)
    _volta(com_relatorio, resposta=("sem_compra", None))
    assert _pedidos(com_relatorio)[0]["estado"] == "sem_compra"
    with conexao(com_relatorio) as con:
        con.execute("UPDATE atendimento.relatorios_pedidos SET estado = 'pedido'")
    for n in (1, 2):
        _volta(com_relatorio, resposta=erp.ErpIndisponivel("o ERP não respondeu"))
        p = _pedidos(com_relatorio)[0]
        assert (p["estado"], p["tentativas"]) == ("pedido", n)
    _volta(com_relatorio, resposta=erp.ErpIndisponivel("o ERP não respondeu"))
    p = _pedidos(com_relatorio)[0]
    assert (p["estado"], p["tentativas"], p["erro"]) == ("falhou", 3, "o ERP não respondeu")


def test_devolve_o_enviado_ao_erp_uma_vez_e_aceita_a_recusa(com_relatorio):
    _pedir(com_relatorio)
    with conexao(com_relatorio) as con:
        con.execute("""UPDATE atendimento.relatorios_pedidos SET estado = 'enviado', enviado_em = %s, wamid = 'wamid.doc'""",
                    (AGORA,))
    devolvidos = []
    _volta(com_relatorio, devolver=lambda *a: devolvidos.append(a[2:]) or {"ok": True})
    _volta(com_relatorio, devolver=lambda *a: devolvidos.append(a[2:]) or {"ok": True})
    assert [(c, datetime.fromisoformat(q), n, w) for c, q, n, w in devolvidos] == [(5475, AGORA, SO_CADASTRO, "wamid.doc")]
    with conexao(com_relatorio) as con:
        con.execute("UPDATE atendimento.relatorios_pedidos SET devolvido_em = NULL")

    def recusa(*a):
        raise erp.ErpRecusou("cadastro não é cliente ativo")
    _volta(com_relatorio, devolver=recusa)
    p = _pedidos(com_relatorio)[0]
    assert p["devolvido_em"] is not None and "recusou" in p["erro"]


def test_a_limpeza_apaga_o_enviado_e_o_velho_e_expira_a_janela_fechada(com_relatorio):
    _pedir(com_relatorio)
    _volta(com_relatorio)
    arquivo = _pedidos(com_relatorio)[0]["arquivo"]
    with conexao(com_relatorio) as con:
        con.execute("UPDATE atendimento.relatorios_pedidos SET estado = 'enviado', enviado_em = %s", (AGORA,))
    velho = com_relatorio.envios_pasta / relatorio_erp.PASTA / "99-relatorio-de-produtos.pdf"
    velho.write_bytes(PDF)
    antes = time.time() - 25 * 3600
    os.utime(velho, (antes, antes))
    r, _ = _volta(com_relatorio, agora=AGORA + timedelta(minutes=5))
    assert r["apagados"] == 2 and not os.path.exists(arquivo) and not velho.exists()
    assert _pedidos(com_relatorio)[0]["arquivo"] == ""
    _pedir(com_relatorio, agora=AGORA + timedelta(hours=25), wamid="wamid.novo", agenda=False)
    r, _ = _volta(com_relatorio, agora=AGORA + timedelta(hours=50))
    assert r["expirados"] == 1 and _pedidos(com_relatorio)[-1]["estado"] == "expirou"


# ── passo 6 e 7: o envio e a ficha ──────────────────────────────────────────

class _Novas:
    """O que saiu nesta chamada (a saida falsa e a do teste inteiro)."""
    def __init__(self, s, desde):
        self.enviadas, self.documentos = s.enviadas[desde[0]:], getattr(s, "documentos", [])[desde[1]:]


def _mandar(cfg, agora=AGORA + timedelta(minutes=2)):
    s = _S["s"]
    desde = (len(s.enviadas), len(getattr(s, "documentos", [])))
    with conexao(cfg) as con:
        n = relatorio_erp.mandar(con, s, agora)
    return _Novas(s, desde), n


def test_pronto_com_a_janela_aberta_sai_o_documento_e_a_ficha(com_relatorio):
    _pedir(com_relatorio)
    _volta(com_relatorio)
    s, n = _mandar(com_relatorio)
    assert n == 1
    (doc,) = [x for x in s.enviadas if x[0] == "documento"]
    assert doc[1] == SO_CADASTRO and doc[2] == "Relatório de produtos · AGRO REAL INSUMOS LTDA"
    assert s.documentos[0][1] == PDF and s.documentos[0][2] == "relatorio-de-produtos.pdf"
    p = _pedidos(com_relatorio)[0]
    assert p["estado"] == "enviado" and p["wamid"] and p["dito_em"] is not None
    assert relatorio_erp.RESUMO_ENVIO in resumos(com_relatorio)
    ficha = next(x for x in s.enviadas if x[1] == ANA and x[0] == "texto")[2]
    assert "Relatório de produtos: enviado em " in ficha and "(conversa com a OlivIA, atualizada)" not in ficha
    i = ler(com_relatorio, "SELECT relatorio FROM atendimento.interesses")[0]
    assert i["relatorio"].startswith("enviado em ")
    assert _mandar(com_relatorio)[1] == 0   # nada sai de novo


def test_janela_fechada_nada_sai_e_a_ficha_diz(com_relatorio):
    _pedir(com_relatorio)
    _volta(com_relatorio)
    s, n = _mandar(com_relatorio, agora=AGORA + timedelta(hours=25))
    assert n == 0 and not [x for x in s.enviadas if x[1] == SO_CADASTRO]
    assert _pedidos(com_relatorio)[0]["estado"] == "expirou"
    janela_do(com_relatorio, ANA, AGORA + timedelta(hours=24, minutes=30))
    s, _ = _mandar(com_relatorio, agora=AGORA + timedelta(hours=25))
    assert not [x for x in s.enviadas if x[1] == SO_CADASTRO]
    assert "janela de 24 h" in ler(com_relatorio, "SELECT relatorio FROM atendimento.interesses")[0]["relatorio"]


def test_sem_compra_diz_a_linha_fixa_uma_vez(com_relatorio):
    _pedir(com_relatorio)
    _volta(com_relatorio, resposta=("sem_compra", None))
    s, _ = _mandar(com_relatorio)
    assert [x[2] for x in s.enviadas if x[1] == SO_CADASTRO] == [relatorio_erp.SEM_COMPRA]
    ficha = next(x for x in s.enviadas if x[1] == ANA)[2]
    assert "Relatório de produtos: pedido; não enviado: sem compra no período" in ficha
    s, _ = _mandar(com_relatorio)
    assert not s.enviadas


def test_falhou_diz_que_avisou_so_com_a_ficha(com_relatorio):
    _pedir(com_relatorio)
    with conexao(com_relatorio) as con:
        con.execute("UPDATE atendimento.relatorios_pedidos SET estado = 'falhou', erro = 'o ERP não respondeu'")
    s, _ = _mandar(com_relatorio)
    assert [x[2] for x in s.enviadas if x[1] == SO_CADASTRO] == [relatorio_erp.FALHOU % relatorio_erp.FALHOU_AVISADO]


def test_a_chave_desligada_nao_manda(com_relatorio):
    _pedir(com_relatorio)
    _volta(com_relatorio)
    with conexao(com_relatorio) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'false'::jsonb WHERE chave = %s", (relatorio_erp.AJUSTE,))
    s, n = _mandar(com_relatorio)
    assert n == 0 and not s.enviadas


def test_a_ficha_com_e_sem_relatorio():
    d = {"id": 7, "nome": "JOAO DA SILVA", "erp_codigo": 30, "cidade": "Lages", "uf": "SC", "culturas": []}
    sem = {"papel": "comprador", "culturas": [], "fora_da_linha": []}
    com = {**sem, "relatorio": "enviado em 01/12 às 15:02"}
    assert "Relatório" not in interesse.texto_da_ficha(d, sem, "oi", "5549999990000")
    assert "Relatório" not in interesse.texto_da_ficha(d, {**sem, "relatorio": ""}, "oi", "5549999990000")
    t = interesse.texto_da_ficha(d, com, "oi", "5549999990000").split("\n")
    assert t[-2] == "Relatório de produtos: enviado em 01/12 às 15:02" and t[-1].startswith("Conversar com ele")
    assert "relatório de produtos: enviado em 01/12 às 15:02" in interesse.linha_da_ficha(d, com, "oi", "5549999990000")


# ── passo 8: a chave, a saude e o vigia ─────────────────────────────────────

def test_o_script_recusa_ligar_sem_a_porta_e_liga_com_ela(base, monkeypatch, capsys):
    script = _script()
    monkeypatch.setattr(script.config, "carregar", lambda *a, **k: base)
    monkeypatch.setattr(script.erp, "conferir_relatorio", lambda c: "o ERP não respondeu")
    monkeypatch.setattr("sys.argv", ["olivia.py", "ligar-relatorio"])
    assert script.main() == 1 and "RECUSADO" in capsys.readouterr().out
    with conexao(base) as con:
        assert relatorio_erp.ligado(con) is False
    monkeypatch.setattr(script.erp, "conferir_relatorio", lambda c: "")
    assert script.main() == 0 and "relatorio de produtos ao cliente da carteira (#2147): LIGADO" in capsys.readouterr().out
    monkeypatch.setattr("sys.argv", ["olivia.py", "desligar-relatorio"])
    assert script.main() == 0
    with conexao(base) as con:
        assert relatorio_erp.ligado(con) is False


def test_a_saude_publica_a_chave(com_relatorio):
    from fastapi.testclient import TestClient
    from backend import recepcionista as R
    with TestClient(R.criar_app(com_relatorio, saida=SaidaFalsa(), trabalhador=False)) as t:
        assert t.get("/saude").json()["olivia_relatorio"] == "ligada"


def test_o_vigia_conta_os_relatorios(com_relatorio):
    _pedir(com_relatorio)
    _pedir(com_relatorio, numero="5549900001111", wamid="wamid.b", resp=("", ""))
    with conexao(com_relatorio) as con:
        con.execute("UPDATE atendimento.relatorios_pedidos SET estado = 'sem_compra' WHERE numero = '5549900001111'")
        con.execute("UPDATE atendimento.relatorios_pedidos SET estado = 'enviado', enviado_em = %s WHERE numero = %s",
                    (AGORA, SO_CADASTRO))
        assert relatorio_erp.do_dia(con, AGORA - timedelta(hours=1)) == {"enviados": 1, "sem_compra": 1, "com_erro": 0}
    t = O.resumo_do_dia(2, 2, [], 0, [], relatorios={"enviados": 1, "sem_compra": 1, "com_erro": 2})
    assert "relatórios: 1 enviado, 1 sem compra, 2 com erro" in t
