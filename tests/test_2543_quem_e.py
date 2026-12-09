"""#2543: toda conversa comeca confrontando o cadastro -- a ficha unica (D1), a ordem (D2), o ponto de partida pela
finalidade (D3), o que ela sabe (D4, D6, D7, D8), a troca de contato (D5), a chave (D9), o caminho no motor, a
ficha ao setor e o sinal da Recepcao.
Spec: docs/specs/2026-12-08-toda-conversa-comeca-confrontando-o-cadastro.md; plano, passos 2 a 10."""
from datetime import timedelta

import pytest

from backend import quem_e
from backend.banco import conexao
from backend.envio import com_nove
from tests.saida_falsa import IAFalsa, SaidaFalsa
from tests.test_envio import QUINTA_10H
from tests.test_olivia_carteira import base, escrever, ler, ligada, resumos  # noqa: F401
from tests.test_2129_carteira_sempre import env

AGORA = QUINTA_10H + timedelta(days=10)
COMPRADOR, FINANC, ENTREGA, FORNEC = "5549911110001", "5549911110002", "5549911110003", "5549911110004"
VARIOS, SEM_FIN, LEGAL_E_REL = "5549911110005", "5549911110006", "5549911110007"


def na_agenda(cfg, numero, codigo, nome="RENOVAGRO LTDA", papeis=("cliente",), contato="Carla Souza",
              finalidades=(), faixa="", grupo=""):
    with conexao(cfg) as con:
        con.execute("""INSERT INTO atendimento.agenda (numero, codigo, nome, papeis, contato_nome, finalidades, faixa,
                                                       grupo)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                    (com_nove(numero), codigo, nome, list(papeis), contato, list(finalidades), faixa, grupo))


@pytest.fixture
def agenda(cfg):
    na_agenda(cfg, COMPRADOR, 1, nome="BORTOLUZZI", contato="Pedro", finalidades=("relacionamento",), faixa="A+")
    na_agenda(cfg, FINANC, 2, finalidades=("fiscal_financeiro",), faixa="A")
    na_agenda(cfg, ENTREGA, 3, finalidades=("assinatura_entrega",))
    na_agenda(cfg, FORNEC, 4, nome="ADUBOS SUL", papeis=("fornecedor",), finalidades=("fiscal_financeiro",))
    na_agenda(cfg, VARIOS, 5, nome="UM", finalidades=("fiscal_financeiro",), grupo="g1")
    na_agenda(cfg, VARIOS, 6, nome="OUTRO", finalidades=("fiscal_financeiro",), grupo="g2")
    na_agenda(cfg, SEM_FIN, 7)
    na_agenda(cfg, LEGAL_E_REL, 8, finalidades=("legal", "relacionamento", "fiscal_financeiro"))
    return cfg


def ligar(cfg, chave=quem_e.AJUSTE, valor="true"):
    with conexao(cfg) as con:
        con.execute("""INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, %s::jsonb)
                       ON CONFLICT (chave) DO UPDATE SET valor = EXCLUDED.valor""", (chave, valor))


# ── passo 4: a ficha e o ponto de partida ───────────────────────────────────

def test_a_chave_nasce_ausente_e_desligada(cfg):
    with conexao(cfg) as con:
        assert con.execute("SELECT 1 FROM atendimento.ajustes WHERE chave = %s", (quem_e.AJUSTE,)).fetchone() is None
        assert quem_e.ligado(con) is False


def test_o_ponto_de_partida_pela_finalidade(agenda):
    with conexao(agenda) as con:
        def p(n):
            return quem_e.partida(quem_e.ficha(con, n, AGORA))
        assert p(COMPRADOR) == quem_e.RELACIONAMENTO
        assert p(FINANC) == quem_e.FINANCEIRO
        assert p(ENTREGA) == quem_e.SAUDACAO
        assert p(FORNEC) == quem_e.FINANCEIRO        # o fornecedor do financeiro parte do Financeiro
        assert p(VARIOS) == quem_e.FINANCEIRO        # D7 muda o tratamento, nao o caminho
        assert p(SEM_FIN) == quem_e.RELACIONAMENTO   # cliente sem finalidade: como antes (plano, leitura 1)
        assert p(LEGAL_E_REL) == quem_e.RELACIONAMENTO   # varias: parte da de relacionamento
        assert p("5549900000000") == ""              # fora do cadastro: de fora


def test_so_fornecedor_sem_finalidade_e_o_fornecedor(cfg):
    na_agenda(cfg, FORNEC, 4, nome="ADUBOS SUL", papeis=("fornecedor",))
    with conexao(cfg) as con:
        assert quem_e.partida(quem_e.ficha(con, FORNEC, AGORA)) == quem_e.FORNECEDOR


def test_a_ficha_diz_quem_e(agenda):
    with conexao(agenda) as con:
        f = quem_e.ficha(con, COMPRADOR, AGORA)
        assert (f["no_cadastro"], f["codigo"], f["empresa"], f["contato_nome"], f["faixa"]) == (
            True, 1, "BORTOLUZZI", "Pedro", "A+")
        v = quem_e.ficha(con, VARIOS, AGORA)
        assert v["varios_grupos"] is True and v["empresa"] == "" and v["codigo"] is None
        fora = quem_e.ficha(con, "5549900000000", AGORA)
        assert fora["no_cadastro"] is False


def test_sem_agenda_carregada_nao_se_afirma_nada(cfg):
    with conexao(cfg) as con:
        assert quem_e.ficha(con, COMPRADOR, AGORA) is None
        assert quem_e.partida(None) == ""


def test_equipe_e_casa_antes_de_tudo(cfg):
    na_agenda(cfg, COMPRADOR, 1, papeis=("cliente",), finalidades=("relacionamento",))
    na_agenda(cfg, COMPRADOR, 9, papeis=("equipe",))
    with conexao(cfg) as con:
        assert quem_e.partida(quem_e.ficha(con, COMPRADOR, AGORA)) == quem_e.CASA


# ── passo 6: a nota ─────────────────────────────────────────────────────────

def test_a_nota_do_financeiro_e_dos_varios(agenda):
    with conexao(agenda) as con:
        n = quem_e.nota(quem_e.ficha(con, FINANC, AGORA), quem_e.FINANCEIRO)
        assert "Carla" in n and "RENOVAGRO" in n and "ofereça o Financeiro" in n
        assert "NUNCA diga a faixa" in n and "Faixa do cliente: A" in n
        assert "NÃO pergunte se é produtor ou empresa" in n
        v = quem_e.nota(quem_e.ficha(con, VARIOS, AGORA), quem_e.FINANCEIRO)
        assert "EMPRESAS DIFERENTES" in v and "UM" not in v.split("COMO COMEÇAR")[0].replace("Nome do contato", "")
        d = quem_e.nota(quem_e.ficha(con, FINANC, AGORA), quem_e.FINANCEIRO, nome_dito="Joana Lima")
        assert "Trate-a por Joana" in d and "Nome do contato: Joana" in d


def test_a_trava_da_faixa():
    for fala in ("Você é cliente A+ da casa!", "Sua faixa é ótima", "cliente A− ainda", "Como cliente A, você"):
        assert quem_e.diz_faixa(fala), fala
    for fala in ("Bom dia, Carla! Posso te passar ao Financeiro?", "o cliente a qualquer hora", "Aveia A-Z"):
        assert not quem_e.diz_faixa(fala), fala



# ── passos 5 a 9: o caminho real (recepcionista -> motor -> OlivIA) ────────

SETOR = "5549955550000"


@pytest.fixture
def sempre(ligada):
    """A carteira e a carteira sempre ligadas, como em producao em 08/12."""
    with conexao(ligada) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'true'::jsonb WHERE chave = 'olivia.carteira_sempre'")
    return ligada


def _setor_no_financeiro(cfg):
    with conexao(cfg) as con:
        d = con.execute("INSERT INTO atendimento.destinos (nome, whatsapp, ativo) VALUES ('Setor Financeiro', %s, true) "
                        "RETURNING id", (SETOR,)).fetchone()["id"]
        con.execute("UPDATE atendimento.menu SET destino_id = %s WHERE chave = 'financeiro.pagamentos'", (d,))


def test_chave_desligada_o_financeiro_do_cliente_continua_na_carteira(sempre):
    na_agenda(sempre, FINANC, 2, finalidades=("fiscal_financeiro",), faixa="A")
    ia = IAFalsa()
    ia.conversa = [{"texto": "Oi, Carla!"}]
    escrever(sempre, SaidaFalsa(), env(), FINANC, "bom dia", ia, agora=AGORA)
    vista = ia.chamadas[0]
    assert "CLIENTE DA CARTEIRA" in vista["sistema"] and "QUEM ESCREVE" not in vista["extra"]
    assert "Faixa" not in vista["extra"] and "anotar_quem_fala" not in vista["ferramentas"]
    c = ler(sempre, "SELECT finalidade_reconhecida, nome_dito FROM atendimento.conversas")[0]
    assert (c["finalidade_reconhecida"], c["nome_dito"]) == ("", "")


def test_ligada_o_financeiro_parte_do_financeiro_com_a_ficha(sempre):
    ligar(sempre)
    na_agenda(sempre, FINANC, 2, finalidades=("fiscal_financeiro",), faixa="A")
    ia = IAFalsa()
    ia.conversa = [{"texto": "Bom dia, Carla, da Renovagro! Posso te passar ao Financeiro?"}]
    escrever(sempre, SaidaFalsa(), env(), FINANC, "bom dia", ia, agora=AGORA)
    vista = ia.chamadas[0]
    assert "CLIENTE DA CARTEIRA" not in vista["sistema"]
    assert "QUEM ESCREVE" in vista["extra"] and "ofereça o Financeiro" in vista["extra"]
    assert "Faixa do cliente: A" in vista["extra"]
    assert "anotar_quem_fala" in vista["ferramentas"] and "oferecer_opcao_do_menu" in vista["ferramentas"]
    assert not any(r.startswith("portao do cliente") for r in resumos(sempre))
    assert ler(sempre, "SELECT * FROM atendimento.interesses") == []
    c = ler(sempre, "SELECT finalidade_reconhecida FROM atendimento.conversas")[0]
    assert c["finalidade_reconhecida"] == quem_e.FINANCEIRO


def test_ligada_o_comprador_continua_na_carteira_com_a_faixa_nos_fatos(sempre):
    ligar(sempre)
    na_agenda(sempre, COMPRADOR, 1, nome="BORTOLUZZI", contato="Pedro", finalidades=("relacionamento",), faixa="A+")
    ia = IAFalsa()
    ia.conversa = [{"texto": "Oi, Pedro!"}]
    escrever(sempre, SaidaFalsa(), env(), COMPRADOR, "bom dia", ia, agora=AGORA)
    vista = ia.chamadas[0]
    assert "CLIENTE DA CARTEIRA" in vista["sistema"]
    assert "Faixa do cliente: A+" in vista["extra"] and "NUNCA diga a faixa" in vista["extra"]
    assert "anotar_quem_fala" in vista["ferramentas"]
    c = ler(sempre, "SELECT finalidade_reconhecida FROM atendimento.conversas")[0]
    assert c["finalidade_reconhecida"] == quem_e.RELACIONAMENTO


def test_a_instrucao_em_cache_nao_muda_com_a_chave(sempre):
    from backend import olivia as O
    with conexao(sempre) as con:
        antes = (O.instrucao(con), O.instrucao_da_carteira(con))
    ligar(sempre)
    with conexao(sempre) as con:
        assert (O.instrucao(con), O.instrucao_da_carteira(con)) == antes


def test_a_fala_com_a_faixa_e_trocada(sempre):
    ligar(sempre)
    na_agenda(sempre, FINANC, 2, finalidades=("fiscal_financeiro",), faixa="A+")
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Bom dia, Carla! Você é cliente A+ da casa."}]
    escrever(sempre, s, env(), FINANC, "bom dia", ia, agora=AGORA)
    assert "A+" not in s.ultima[2]
    assert any(r == "olivia: recusada: faixa" for r in resumos(sempre))


def test_o_contato_mudou_vai_na_conversa_e_nao_no_cadastro(sempre):
    ligar(sempre)
    na_agenda(sempre, FINANC, 2, finalidades=("fiscal_financeiro",))
    ia = IAFalsa()
    ia.conversa = [{"texto": "", "ferramentas": [("anotar_quem_fala", {"nome": "Joana Lima"})]},
                   {"texto": "Combinado, Joana! Posso te passar ao Financeiro?"}]
    s = SaidaFalsa()
    escrever(sempre, s, env(), FINANC, "a Carla saiu, agora sou eu, Joana Lima", ia, agora=AGORA)
    c = ler(sempre, "SELECT nome_dito FROM atendimento.conversas")[0]
    assert c["nome_dito"] == "Joana Lima"
    assert ler(sempre, "SELECT contato_nome FROM atendimento.agenda WHERE codigo = 2")[0]["contato_nome"] == "Carla Souza"
    ia.conversa = [{"texto": "Claro, Joana."}]
    escrever(sempre, s, env(), FINANC, "e a nota?", ia, agora=AGORA + timedelta(minutes=2), wamid="w.2")
    assert "Trate-a por Joana" in d and "Nome do contato: Joana" in d


def test_a_trava_da_faixa():
    for fala in ("Você é cliente A+ da casa!", "Sua faixa é ótima", "cliente A− ainda", "Como cliente A, você"):
        assert quem_e.diz_faixa(fala), fala
    for fala in ("Bom dia, Carla! Posso te passar ao Financeiro?", "o cliente a qualquer hora", "Aveia A-Z"):
        assert not quem_e.diz_faixa(fala), fala



# ── passos 5 a 9: o caminho real (recepcionista -> motor -> OlivIA) ────────

SETOR = "5549955550000"


@pytest.fixture
def sempre(ligada):
    """A carteira e a carteira sempre ligadas, como em producao em 08/12."""
    with conexao(ligada) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'true'::jsonb WHERE chave = 'olivia.carteira_sempre'")
    return ligada


def _setor_no_financeiro(cfg):
    with conexao(cfg) as con:
        d = con.execute("INSERT INTO atendimento.destinos (nome, whatsapp, ativo) VALUES ('Setor Financeiro', %s, true) "
                        "RETURNING id", (SETOR,)).fetchone()["id"]
        con.execute("UPDATE atendimento.menu SET destino_id = %s WHERE chave = 'financeiro.pagamentos'", (d,))


def test_chave_desligada_o_financeiro_do_cliente_continua_na_carteira(sempre):
    na_agenda(sempre, FINANC, 2, finalidades=("fiscal_financeiro",), faixa="A")
    ia = IAFalsa()
    ia.conversa = [{"texto": "Oi, Carla!"}]
    escrever(sempre, SaidaFalsa(), env(), FINANC, "bom dia", ia, agora=AGORA)
    vista = ia.chamadas[0]
    assert "CLIENTE DA CARTEIRA" in vista["sistema"] and "QUEM ESCREVE" not in vista["extra"]
    assert "Faixa" not in vista["extra"] and "anotar_quem_fala" not in vista["ferramentas"]
    c = ler(sempre, "SELECT finalidade_reconhecida, nome_dito FROM atendimento.conversas")[0]
    assert (c["finalidade_reconhecida"], c["nome_dito"]) == ("", "")


def test_ligada_o_financeiro_parte_do_financeiro_com_a_ficha(sempre):
    ligar(sempre)
    na_agenda(sempre, FINANC, 2, finalidades=("fiscal_financeiro",), faixa="A")
    ia = IAFalsa()
    ia.conversa = [{"texto": "Bom dia, Carla, da Renovagro! Posso te passar ao Financeiro?"}]
    escrever(sempre, SaidaFalsa(), env(), FINANC, "bom dia", ia, agora=AGORA)
    vista = ia.chamadas[0]
    assert "CLIENTE DA CARTEIRA" not in vista["sistema"]
    assert "QUEM ESCREVE" in vista["extra"] and "ofereça o Financeiro" in vista["extra"]
    assert "Faixa do cliente: A" in vista["extra"]
    assert "anotar_quem_fala" in vista["ferramentas"] and "oferecer_opcao_do_menu" in vista["ferramentas"]
    assert not any(r.startswith("portao do cliente") for r in resumos(sempre))
    assert ler(sempre, "SELECT * FROM atendimento.interesses") == []
    c = ler(sempre, "SELECT finalidade_reconhecida FROM atendimento.conversas")[0]
    assert c["finalidade_reconhecida"] == quem_e.FINANCEIRO


def test_ligada_o_comprador_continua_na_carteira_com_a_faixa_nos_fatos(sempre):
    ligar(sempre)
    na_agenda(sempre, COMPRADOR, 1, nome="BORTOLUZZI", contato="Pedro", finalidades=("relacionamento",), faixa="A+")
    ia = IAFalsa()
    ia.conversa = [{"texto": "Oi, Pedro!"}]
    escrever(sempre, SaidaFalsa(), env(), COMPRADOR, "bom dia", ia, agora=AGORA)
    vista = ia.chamadas[0]
    assert "CLIENTE DA CARTEIRA" in vista["sistema"]
    assert "Faixa do cliente: A+" in vista["extra"] and "NUNCA diga a faixa" in vista["extra"]
    assert "anotar_quem_fala" in vista["ferramentas"]
    c = ler(sempre, "SELECT finalidade_reconhecida FROM atendimento.conversas")[0]
    assert c["finalidade_reconhecida"] == quem_e.RELACIONAMENTO


def test_a_instrucao_em_cache_nao_muda_com_a_chave(sempre):
    from backend import olivia as O
    with conexao(sempre) as con:
        antes = (O.instrucao(con), O.instrucao_da_carteira(con))
    ligar(sempre)
    with conexao(sempre) as con:
        assert (O.instrucao(con), O.instrucao_da_carteira(con)) == antes


def test_a_fala_com_a_faixa_e_trocada(sempre):
    ligar(sempre)
    na_agenda(sempre, FINANC, 2, finalidades=("fiscal_financeiro",), faixa="A+")
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Bom dia, Carla! Você é cliente A+ da casa."}]
    escrever(sempre, s, env(), FINANC, "bom dia", ia, agora=AGORA)
    assert "A+" not in s.ultima[2]
    assert any(r == "olivia: recusada: faixa" for r in resumos(sempre))


def test_o_contato_mudou_vai_na_conversa_e_nao_no_cadastro(sempre):
    ligar(sempre)
    na_agenda(sempre, FINANC, 2, finalidades=("fiscal_financeiro",))
    ia = IAFalsa()
    ia.conversa = [{"texto": "", "ferramentas": [("anotar_quem_fala", {"nome": "Joana Lima"})]},
                   {"texto": "Combinado, Joana! Posso te passar ao Financeiro?"}]
    s = SaidaFalsa()
    escrever(sempre, s, env(), FINANC, "a Carla saiu, agora sou eu, Joana Lima", ia, agora=AGORA)
    c = ler(sempre, "SELECT nome_dito FROM atendimento.conversas")[0]
    assert c["nome_dito"] == "Joana Lima"
    assert ler(sempre, "SELECT contato_nome FROM atendimento.agenda WHERE codigo = 2")[0]["contato_nome"] == "Carla Souza"
    ia.conversa = [{"texto": "Claro, Joana."}]
    escrever(sempre, s, env(), FINANC, "e a nota?", ia, agora=AGORA + timedelta(minutes=2), wamid="w.2")
    import json
    open(r"C:\AxiaAtende\tmp\dbg_2543.json", "w", encoding="utf-8").write(json.dumps(
        [(c["extra"][-400:], [str(m["content"])[:200] for m in c["mensagens"]]) for c in ia.chamadas] + [resumos(sempre)],
        ensure_ascii=False, indent=1))
    assert "Trate-a por Joana" in ia.chamadas[-1]["extra"]


def test_a_ficha_vai_ao_setor_antes_do_cartao_uma_vez(sempre):
    ligar(sempre)
    _setor_no_financeiro(sempre)
    na_agenda(sempre, FINANC, 2, finalidades=("fiscal_financeiro",), faixa="A")
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "", "ferramentas": [("anotar_quem_fala", {"nome": "Joana Lima"})]},
                   {"texto": "Bom dia, Joana!", "ferramentas": [("oferecer_opcao_do_menu", {"chave": "financeiro.pagamentos"})]}]
    escrever(sempre, s, env(), FINANC, "sou a Joana, quero falar com o financeiro", ia, agora=AGORA)
    from tests.avisos_meta import aviso
    from backend import recepcionista as R
    msg = {"from": FINANC, "id": "w.toque", "timestamp": "1760040000", "type": "interactive",
           "interactive": {"type": "button_reply", "button_reply": {"id": "ia:sim:financeiro.pagamentos", "title": "Sim"}}}
    R.gravar(sempre, aviso([msg], numero=FINANC, bsuid="BR." + FINANC))
    R.processar_pendentes(sempre, s, ia, envio=env(), agora=AGORA + timedelta(minutes=1))
    fichas = ler(sempre, "SELECT para, resumo FROM atendimento.enviadas WHERE resumo LIKE 'quem_e:%%'")
    assert len(fichas) == 1 and fichas[0]["para"] == SETOR
    corpo = str([m for m in s.enviadas if m[1] == SETOR])   # fora da janela do setor: o modelo
    assert "Cadastro a conferir" in corpo and "Joana Lima" in corpo and "Carla Souza" in corpo and "faixa: A" in corpo
    from backend import quem_e as Q
    with conexao(sempre) as con:
        f = Q.ficha(con, FINANC, AGORA)
    texto = Q.texto_da_ficha(f, "Joana Lima", FINANC)   # dentro da janela: o texto inteiro
    assert "Faixa: A" in texto and "Cadastro a conferir: o contato no ERP é Carla Souza; a pessoa diz ser Joana Lima" in texto
    linha = Q.linha_da_ficha(f, "Joana Lima", FINANC)
    assert chr(10) not in linha and len(linha) <= Q.LINHA_ATE


# ── passo 10: a Recepcao ────────────────────────────────────────────────────

def test_o_sinal_cadastro_a_conferir():
    from backend import recepcao_linhas as RL
    base_l = {"nome_dito": "Joana Lima", "erp_contato_nome": "Carla Souza", "destino_id": None,
              "interesse_enviada_em": None, "lead_enviada_em": None}
    assert "o contato no ERP é Carla Souza; a pessoa diz ser Joana Lima" in RL.a_conferir(base_l)
    assert RL.a_conferir(dict(base_l, destino_id=3)) == ""
    assert RL.a_conferir(dict(base_l, nome_dito="")) == ""
    assert RL.a_conferir(dict(base_l, nome_dito="carla souza")) == ""
    assert "cadastro_a_conferir" in RL.SINAIS


# ── passo 2: a migracao, ida e volta ────────────────────────────────────────

def test_a_095_vai_e_volta(cfg):
    from backend import migracoes
    volta = (migracoes.PASTA / "095_confronta_cadastro_VOLTA.sql").read_text(encoding="utf-8")
    with conexao(cfg) as con:
        con.execute(volta)
        cols = {r["column_name"] for r in con.execute(
            "SELECT column_name FROM information_schema.columns WHERE table_schema = 'atendimento' "
            "AND table_name = 'conversas'").fetchall()}
        assert "nome_dito" not in cols and "finalidade_reconhecida" not in cols
    assert migracoes.aplicar(cfg) == ["095_confronta_cadastro.sql"]
