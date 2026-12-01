"""#2129: o cliente do cadastro fala sempre com a OlivIA -- a migracao 082, a agenda com o responsavel, quem e
cliente do cadastro e quem cuida dele (D7), a conversa e a ficha, a entrada no motor (com o portao como rede), o
que ela sabe, a chave, o /saude e o vigia.
Spec: docs/specs/2026-12-01-o-cliente-do-cadastro-fala-sempre-com-a-olivia.md; plano, passos 1 a 7."""
import importlib.util
from datetime import timedelta
from pathlib import Path

import psycopg
import pytest

from backend import agenda, interesse, migracoes
from backend import olivia as O
from backend.banco import conexao
from backend.envio import Envio, com_nove
from tests.saida_falsa import IAFalsa, SaidaFalsa
from tests.test_envio import QUINTA_10H, destinatarios
from tests.test_olivia_carteira import (PARCERIA_TEXTO, REP, base, escrever, imagens, janela_do, ler,  # noqa: F401
                                        ligada, mandar, resumos)

SO_CADASTRO = "5549988776655"      # cliente do cadastro, sem envio nenhum
AGORA = QUINTA_10H + timedelta(days=10)


@pytest.fixture
def sempre(ligada):
    with conexao(ligada) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'true'::jsonb WHERE chave = 'olivia.carteira_sempre'")
    return ligada


def na_agenda(cfg, numero, codigo=5475, nome="AGRO REAL INSUMOS LTDA", papeis=("cliente",), contato="João Pedro",
              setor="comercial", resp=("", "")):
    with conexao(cfg) as con:
        con.execute("""INSERT INTO atendimento.agenda (numero, codigo, nome, papeis, contato_setor, contato_nome,
                                                       responsavel_nome, responsavel_whatsapp)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                    (com_nove(numero), codigo, nome, list(papeis), setor, contato, resp[0], resp[1]))


def empresa(cfg):
    with conexao(cfg) as con:
        return interesse._destino_da_empresa(con)


def env():
    return Envio(ler_nota=lambda: "GREEN")


# ── passo 1: a migracao ─────────────────────────────────────────────────────

def test_a_082_nasce_desligada_e_a_volta_recusa_com_conversa_do_cadastro(sempre, cfg):
    with conexao(cfg) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'false'::jsonb WHERE chave = 'olivia.carteira_sempre'")
        assert interesse.sempre_ligado(con) is False and interesse.sempre(con) is False
    na_agenda(sempre, SO_CADASTRO)
    with conexao(cfg) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'true'::jsonb WHERE chave = 'olivia.carteira_sempre'")
    ia = IAFalsa()
    ia.conversa = [{"texto": "Oi, João!"}]
    escrever(sempre, SaidaFalsa(), env(), SO_CADASTRO, "bom dia", ia, agora=AGORA)
    volta = (migracoes.PASTA / "082_carteira_sempre_VOLTA.sql").read_text(encoding="utf-8")
    with pytest.raises(psycopg.errors.RaiseException, match="VOLTA da 082"):
        with conexao(cfg) as con:
            con.execute(volta)
    with conexao(cfg) as con:
        con.execute("DELETE FROM atendimento.interesses WHERE destinatario_id IS NULL")
        con.execute(volta)
        assert con.execute("SELECT 1 FROM atendimento.ajustes WHERE chave = 'olivia.carteira_sempre'").fetchone() is None
    with pytest.raises(psycopg.errors.NotNullViolation):   # o NOT NULL voltou
        with conexao(cfg) as con:
            con.execute("""INSERT INTO atendimento.interesses (destinatario_id, conversa_id, entrada)
                           VALUES (NULL, (SELECT max(id) FROM atendimento.conversas), 'texto')""")
    assert migracoes.aplicar(cfg) == ["082_carteira_sempre.sql"]   # e a ida volta inteira
    with conexao(cfg) as con:
        assert interesse.sempre_ligado(con) is False
    with pytest.raises(psycopg.errors.CheckViolation):   # o boletim exige a linha do envio
        with conexao(cfg) as con:
            con.execute("""INSERT INTO atendimento.interesses (destinatario_id, conversa_id, entrada, origem)
                           VALUES (NULL, (SELECT max(id) FROM atendimento.conversas), 'texto', 'boletim')""")


# ── passo 2: a agenda le o responsavel quando vier ──────────────────────────

def test_a_agenda_grava_vazio_sem_os_campos_e_o_responsavel_com_eles(cfg):
    from dataclasses import replace
    ligado = replace(cfg, erp_segredo="segredo-de-teste")
    hoje = [{"numero": "5549999990000", "codigo": 1, "nome": "A", "papeis": ["cliente"], "contato_setor": "",
             "contato_nome": ""}]
    amanha = [dict(hoje[0], responsavel_nome="Djeison de Oliveira", responsavel_whatsapp="554999567572",
                   responsavel_canal="pessoa")]
    agenda.atualizar(ligado, buscar=lambda c: hoje, agora=AGORA)
    a = ler(cfg, "SELECT * FROM atendimento.agenda")[0]
    assert (a["responsavel_nome"], a["responsavel_whatsapp"], a["responsavel_canal"]) == ("", "", "")
    agenda.atualizar(ligado, buscar=lambda c: amanha, agora=AGORA)
    a = ler(cfg, "SELECT * FROM atendimento.agenda")[0]
    assert (a["responsavel_nome"], a["responsavel_whatsapp"], a["responsavel_canal"]) == (
        "Djeison de Oliveira", "5549999567572", "pessoa")


# ── passo 3: quem e cliente do cadastro, e quem cuida dele ──────────────────

def test_quem_e_cliente_do_cadastro(base, imagens):
    _, _, com_envio = mandar(base, imagens)
    na_agenda(base, SO_CADASTRO)                                                    # um cadastro
    na_agenda(base, "5549911112222", codigo=1, nome="UM")                           # dois cadastros
    na_agenda(base, "5549911112222", codigo=2, nome="DOIS", contato="João Pedro")
    na_agenda(base, "5549933334444", papeis=("cliente",))                           # cliente e equipe
    na_agenda(base, "5549933334444", codigo=9, papeis=("equipe",))
    na_agenda(base, "5549955556666", papeis=("cliente", "representante"))           # representante
    na_agenda(base, "5549977778888", papeis=("fornecedor",))                        # fornecedor so
    na_agenda(base, "5549900001111", resp=("Ana Souza", "5549912340000"))           # responsavel da agenda
    na_agenda(base, com_envio)                                                      # responsavel do envio
    with conexao(base) as con:
        um = interesse.do_cadastro(con, SO_CADASTRO, AGORA)
        assert (um["id"], um["origem"], um["erp_codigo"], um["nome"]) == (None, "cadastro", 5475, "AGRO REAL INSUMOS LTDA")
        assert (um["contato_nome"], um["contato_setor"], um["canal"]) == ("João Pedro", "comercial", "empresa")
        e = empresa(base)
        assert e is not None and um["responsavel_whatsapp"] == e["whatsapp"] and um["responsavel_nome"] == ""
        assert interesse.quem_atende(um) == interesse.EQUIPE_COMERCIAL
        dois = interesse.do_cadastro(con, "5549911112222", AGORA)
        assert (dois["erp_codigo"], dois["nome"], dois["cadastros"]) == (None, "", 2)
        for fora in ("5549933334444", "5549955556666", "5549977778888", "5549900009999"):
            assert interesse.do_cadastro(con, fora, AGORA) is None, fora
        ag = interesse.do_cadastro(con, "5549900001111", AGORA)
        assert (ag["responsavel_nome"], ag["responsavel_whatsapp"], ag["canal"]) == ("Ana Souza", "5549912340000", "agenda")
        ev = interesse.do_cadastro(con, com_envio, AGORA)
        assert (ev["responsavel_whatsapp"], ev["canal"]) == (REP, "envio") and "Djeison" in ev["responsavel_nome"]
        # as mesmas chaves que o modo carteira le da linha do envio
        linha = interesse._destinatario(con, destinatarios(base)[1]["id"])
        for k in ("nome", "papel", "whatsapp", "erp_codigo", "cidade", "uf", "responsavel_nome",
                  "responsavel_whatsapp", "culturas", "imagens", "imagens_envio", "imagens_enviadas", "peca"):
            assert k in linha and k in um, k


# ── passo 5: a entrada no motor, pelo caminho real ──────────────────────────

def test_a_cliente_do_cadastro_sem_envio_e_atendido_por_ela(sempre):
    na_agenda(sempre, SO_CADASTRO)
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Bom dia, João! Temos centeio na linha, sim."}]
    escrever(sempre, s, env(), SO_CADASTRO, "bom dia, tem centeio?", ia, agora=AGORA)
    assert s.ultima[2] == "Bom dia, João! Temos centeio na linha, sim."
    vista = ia.chamadas[0]
    assert "CLIENTE DA CARTEIRA" in vista["sistema"] and "recebeu o boletim de safra e quer saber mais" not in vista["sistema"]
    assert "Primeiro nome: João" in vista["extra"] and "AGRO REAL" in vista["extra"]
    assert "escreveu ao número da empresa" in vista["extra"] and "o canal Falar com a empresa" in vista["extra"]
    assert "Setor do contato: comercial" in vista["extra"] and "Material: não há" in vista["extra"]
    # #2162: ela sabe a situacao da safra (o que o boletim da vez diz) tambem para o cliente do cadastro, e sabe
    # que ELE pode nao ter recebido a publicacao. O que nao aparece e o estado de quem veio pelo boletim.
    assert "pode NÃO ter recebido essa publicação" in vista["extra"]
    assert "Quero saber mais\":" not in vista["extra"] and "em resposta ao boletim" not in vista["extra"]
    assert set(vista["ferramentas"]) == {"anotar_interesse", "passar_representante", "oferecer_opcao_da_carteira",
                                         "encerrar"}
    i = ler(sempre, "SELECT * FROM atendimento.interesses")[0]
    assert (i["origem"], i["destinatario_id"], i["erp_codigo"], i["numero"]) == ("cadastro", None, 5475, SO_CADASTRO)
    c = ler(sempre, """SELECT c.conduzida_por, m.chave FROM atendimento.conversas c
                        JOIN atendimento.menu m ON m.id = c.no_atual_id WHERE c.id = %s""", i["conversa_id"])[0]
    assert (c["conduzida_por"], c["chave"]) == ("olivia", "raiz_carteira")
    # a segunda mensagem volta a mesma conversa
    ia.conversa = [{"texto": "Claro."}]
    escrever(sempre, s, env(), SO_CADASTRO, "e aveia?", ia, agora=AGORA + timedelta(minutes=5), wamid="wamid.2")
    assert len(ler(sempre, "SELECT * FROM atendimento.interesses")) == 1


def test_b_cliente_com_envio_ha_10_dias_e_atendido_por_ela_sem_o_portao(sempre, imagens):
    s, envio, numero = mandar(sempre, imagens)
    na_agenda(sempre, numero)
    ia = IAFalsa()
    ia.conversa = [{"texto": "Oi, João! Em que posso ajudar?"}]
    escrever(sempre, s, envio, numero, "bom dia", ia, agora=AGORA)
    assert s.ultima[2] == "Oi, João! Em que posso ajudar?"
    assert not any(r.startswith("portao do cliente") for r in resumos(sempre))
    assert ler(sempre, "SELECT origem FROM atendimento.interesses")[0]["origem"] == "cadastro"
    assert destinatarios(sempre)[1]["resposta"] is None   # marcar_saber so com o boletim


def test_c_chave_desligada_b_recebe_o_portao_e_a_e_atendido_como_de_fora(ligada, imagens):
    s, envio, numero = mandar(ligada, imagens)
    na_agenda(ligada, numero)
    na_agenda(ligada, SO_CADASTRO, codigo=6000)
    ia = IAFalsa()
    escrever(ligada, s, envio, numero, "bom dia", ia, agora=AGORA)
    assert any(r.startswith("portao do cliente") for r in resumos(ligada))
    ia.conversa = [{"texto": "Olá! Você é produtor, revenda ou corretor?"}]
    escrever(ligada, s, envio, SO_CADASTRO, "bom dia", ia, agora=AGORA, wamid="wamid.2")
    assert "CLIENTE DA CARTEIRA" not in ia.chamadas[-1]["sistema"]
    assert ler(ligada, "SELECT * FROM atendimento.interesses") == []


def test_d_com_a_ia_falhando_b_recebe_o_portao(sempre, imagens):
    s, envio, numero = mandar(sempre, imagens)
    na_agenda(sempre, numero)
    escrever(sempre, s, envio, numero, "bom dia", IAFalsa(falha=True), agora=AGORA)
    assert any(r.startswith("portao do cliente") for r in resumos(sempre))
    assert ler(sempre, "SELECT * FROM atendimento.interesses") == []   # a conversa dela foi desfeita


def test_e_quem_recebeu_boletim_ha_3_dias_continua_com_a_linha_do_boletim(sempre, imagens):
    s, envio, numero = mandar(sempre, imagens)
    na_agenda(sempre, numero)
    ia = IAFalsa()
    ia.conversa = [{"texto": "Oi, João!"}]
    escrever(sempre, s, envio, numero, "vi o boletim", ia, agora=QUINTA_10H + timedelta(days=3))
    i = ler(sempre, "SELECT * FROM atendimento.interesses")[0]
    assert i["origem"] == "boletim" and i["destinatario_id"] == destinatarios(sempre)[1]["id"]
    assert "escreveu em resposta ao boletim" in ia.chamadas[0]["extra"]


def test_f_a_equipe_e_o_representante_nao_entram(sempre):
    na_agenda(sempre, "5549933334444", papeis=("cliente", "equipe"))
    na_agenda(sempre, "5549955556666", papeis=("cliente", "representante"))
    s = SaidaFalsa()
    for n in ("5549933334444", "5549955556666"):
        escrever(sempre, s, env(), n, "bom dia", IAFalsa(), agora=AGORA, wamid="wamid." + n)
    assert ler(sempre, "SELECT * FROM atendimento.interesses") == []


# ── passo 4: a ficha ────────────────────────────────────────────────────────

def _anotar(cfg, numero, s=None, envio=None, agora=AGORA, wamid="wamid.texto"):
    s, ia = s or SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [("anotar_interesse", {"culturas": ["Aveia preta", "Nabo forrageiro"],
                                                          "fora_da_linha": ""})]},
                   {"texto": "Anotei."}]
    escrever(cfg, s, envio or env(), numero, "quero reservar aveia preta e nabo", ia, agora=agora,
             wamid=wamid)
    return s, ia


def test_a_ficha_do_cadastro_vai_ao_responsavel_com_o_titulo_novo(sempre):
    na_agenda(sempre, SO_CADASTRO, setor="financeiro", resp=("Ana Souza", "5549912340000"))
    janela_do(sempre, "5549912340000", AGORA - timedelta(hours=1))
    s, ia = _anotar(sempre, SO_CADASTRO)
    ficha = next(x for x in s.enviadas if x[1] == "5549912340000" and x[0] == "texto")[2]
    assert ficha.startswith("*Interesse de cliente da carteira*")
    assert "Cliente: AGRO REAL INSUMOS LTDA (código 5475)" in ficha and "contato do cadastro (financeiro)" in ficha
    assert "Culturas: Aveia preta; Nabo forrageiro" in ficha and "boletim" not in ficha
    assert "SAIU" in ia.chamadas[1]["mensagens"][-1]["content"][0]["content"]
    assert "boletim" not in ia.chamadas[1]["mensagens"][-1]["content"][0]["content"]


def test_sem_responsavel_a_ficha_vai_ao_destino_da_empresa_e_o_contato_tambem(sempre):
    na_agenda(sempre, "5549911112222", codigo=1, nome="UM")
    na_agenda(sempre, "5549911112222", codigo=2, nome="DOIS")
    e = empresa(sempre)
    s, _ = _anotar(sempre, "5549911112222")
    m = next(x for x in s.modelos if x["para"] == e["whatsapp"] and x["nome"] == "olivia_resumo")
    assert m["corpo"][0].startswith("Interesse de cliente da carteira: ") and "cadastro não identificado" in m["corpo"][0]
    assert ler(sempre, "SELECT responsavel_whatsapp FROM atendimento.interesses")[0]["responsavel_whatsapp"] == e["whatsapp"]
    ia = IAFalsa()
    ia.conversa = [{"texto": "Claro! Te passo o contato.", "ferramentas": [("passar_representante", {})]}, {}]
    escrever(sempre, s, env(), "5549911112222", "quero falar com alguém", ia, agora=AGORA + timedelta(minutes=3),
             wamid="wamid.3")
    assert "não identificado" in ia.chamadas[0]["extra"]
    assert s.ultima[2] == "Fale direto com a nossa equipe comercial por aqui: https://wa.me/%s" % e["whatsapp"]


def test_o_responsavel_igual_a_quem_conversou_nao_recebe(sempre):
    na_agenda(sempre, SO_CADASTRO, resp=("João", SO_CADASTRO))
    _anotar(sempre, SO_CADASTRO)
    i = ler(sempre, "SELECT * FROM atendimento.interesses")[0]
    assert i["enviada_em"] is None and "própria pessoa" in i["erro"]


def test_a_ficha_do_boletim_continua_igual():
    d = {"id": 7, "nome": "JOAO DA SILVA", "erp_codigo": 30, "cidade": "Lages", "uf": "SC", "culturas": ["Aveia preta"]}
    i = {"papel": "comprador", "culturas": ["Aveia preta", "Centeio"], "fora_da_linha": ["trigo mourisco"]}
    assert interesse.texto_da_ficha(d, i, "quero aveia", "5549999990000") == (
        "*Interesse no boletim* (conversa com a OlivIA)\n"
        "Cliente: JOAO DA SILVA (código 30, Lages · SC)\n"
        "Quem falou: comprador\n"
        "Culturas: Aveia preta (do boletim); Centeio (fora do boletim); \"trigo mourisco\" (fora da linha)\n"
        "Escreveu: \"quero aveia\"\n"
        "Conversar com ele: https://wa.me/5549999990000")
    assert interesse.linha_da_ficha(d, i, "quero aveia", "5549999990000").startswith(
        "Interesse no boletim: JOAO DA SILVA (código 30, Lages · SC); falou o comprador; culturas: Aveia preta (do boletim)")


# ── passo 6: o que ela sabe ─────────────────────────────────────────────────

def test_a_instrucao_nao_diz_que_todos_vieram_do_boletim(ligada):
    with conexao(ligada) as con:
        t = O.instrucao_da_carteira(con)
    assert "recebeu o boletim de safra e quer saber mais" not in t
    assert "Sem material, não fale dele" in t and "VENDER algo à Renascer" in t and "9. Pergunta técnica" in t


# ── passo 7: a chave, a saude e o vigia ─────────────────────────────────────

def _script():
    caminho = Path(__file__).resolve().parents[1] / "scripts" / "olivia.py"
    spec = importlib.util.spec_from_file_location("script_olivia_2129", caminho)
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)
    return script


def test_o_script_recusa_sem_a_carteira_e_troca_com_ela(base, ligada, monkeypatch, capsys):
    script = _script()
    monkeypatch.setattr(script.config, "carregar", lambda *a, **k: base)
    with conexao(base) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'false'::jsonb WHERE chave = 'olivia.atende_carteira'")
    monkeypatch.setattr("sys.argv", ["olivia.py", "ligar-carteira-sempre"])
    assert script.main() == 1 and "RECUSADO" in capsys.readouterr().out
    with conexao(base) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'true'::jsonb WHERE chave = 'olivia.atende_carteira'")
    assert script.main() == 0
    with conexao(base) as con:
        assert interesse.sempre_ligado(con) is True
    monkeypatch.setattr("sys.argv", ["olivia.py", "desligar-carteira-sempre"])
    assert script.main() == 0
    with conexao(base) as con:
        assert interesse.sempre_ligado(con) is False


def test_a_saude_publica_a_chave(sempre):
    from fastapi.testclient import TestClient
    from backend import recepcionista as R
    with TestClient(R.criar_app(sempre, saida=SaidaFalsa(), trabalhador=False)) as t:
        assert t.get("/saude").json()["olivia_carteira"]["sempre"] == "ligada"


def test_o_vigia_conta_uma_conversa_de_cada_origem(sempre, imagens):
    s, envio, numero = mandar(sempre, imagens)
    ia = IAFalsa()
    ia.conversa = [{"texto": "Oi, João!"}]
    dia6 = QUINTA_10H + timedelta(days=6)
    escrever(sempre, s, envio, numero, "vi o boletim", ia, agora=dia6)
    na_agenda(sempre, SO_CADASTRO)
    _anotar(sempre, SO_CADASTRO, s, agora=dia6 + timedelta(minutes=10), wamid="wamid.cadastro")
    with conexao(sempre) as con:
        n = O.fechar_dia(con, dia6 + timedelta(hours=2))
    assert n["carteira"]["conversas"] == 2 and n["carteira"]["interesses"] == 1
