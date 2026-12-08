"""#2520: a logistica pela OlivIA, primeiro trecho -- o contato de logistica reconhecido, e a transportadora atendida
pelo contexto do frete. Spec e plano: docs/specs/2026-12-08-logistica-pela-olivia-degrau-1-a-transportadora*.md.
Meta, IA e ERP falsos, banco de teste. O que se prova:
- a agenda grava as finalidades (sem o campo do ERP, vazia) e e lida de hora em hora (test_agenda.py);
- a copia dos fretes em andamento: troca, ERP fora mantem, telefone so com a segunda chave, item fora do contrato fica
  de fora;
- o reconhecimento e a precedencia (D3): da casa nao; transportadora que tambem e cliente sim; dois cadastros nao;
- o modo: o que vai ao modelo e so desta transportadora, sem valor e sem telefone (D6); a ficha sai a quem cuida de
  fretes (D8); a trava de fala (D9); o PDF nao e baixado, mesmo com a recepcao de boletos ligada (caminho A);
- o cartao da outra ponta so com a segunda chave e sai pelo codigo, sem o numero no texto (D5b);
- a Recepcao, o desfecho e o vigia (D13).
"""
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone

import pytest

from backend import agenda, fretes_andamento, logistica, olivia
from backend import recepcao_linhas as RL
from backend.banco import conexao
from backend.desfecho import terminou_bem
from tests.avisos_meta import texto
from tests.saida_falsa import IAFalsa, SaidaFalsa
from tests.test_olivia import passo
from tests.test_olivia_carteira import janela_do

AGORA = datetime.now(timezone.utc)
JARDEL = "5549988887777"
CJS, OUTRA = 4321, 999
BENEDITO = "5549999190249"
CELULAR_DA_OUTRA_PONTA = "5546999112233"

# o contrato como a porta do #2521 saiu (C:\AxiaGestao\backend\schemas\logistica.py, FreteEmAndamento)
FRETE = {"transportadora": CJS, "carga": "carga 189", "direcao": "coleta", "situacao": "em rota",
         "origem": "Palmas/PR", "paradas": [], "destino": "Cunha Porã/SC", "data_frete": "2026-12-09",
         "produtos": ["SEMENTES DE AVEIA PRETA S2 25/25"], "peso_kg": 26000, "bags": 18, "paletes": None,
         "granel": False, "caminhao": "carreta",
         "outra_ponta": [{"nome": "Vilmar Biasuz", "cidade": "Palmas/PR", "endereco": "Linha São Pedro, km 4",
                          "contato_nome": "Vilmar", "contato_celular": CELULAR_DA_OUTRA_PONTA}],
         "cte": {"numero": "4512", "recebido_em": "2026-12-08T10:00:00-03:00"},
         "nota": None, "entregas": []}
ENTREGA = {**FRETE, "carga": "carga 300", "direcao": "entrega",
           "outra_ponta": [{"nome": "Agro A", "cidade": "Ipiranga/PR", "endereco": "Rua 1"},
                           {"nome": "Agro B", "cidade": "Angatuba/SP", "endereco": "Rua 2"}],
           "entregas": [{"ordem": 1, "cliente": "Agro A", "cidade": "Ipiranga/PR", "entregue": True,
                         "entregue_em": "2026-12-08T14:30:00-03:00"},
                        {"ordem": 2, "cliente": "Agro B", "cidade": "Angatuba/SP", "entregue": False,
                         "entregue_em": None}]}
DE_OUTRA = {**FRETE, "transportadora": OUTRA, "carga": "carga 200",
            "outra_ponta": [{"nome": "Cliente Secreto", "cidade": "Itapeva/SP", "endereco": "Rua X"}]}


def _ajuste(cfg, chave, valor):
    with conexao(cfg) as con:
        con.execute("""INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, %s::jsonb)
                       ON CONFLICT (chave) DO UPDATE SET valor = excluded.valor""", (chave, valor))


def _agenda(cfg, linhas):
    with conexao(cfg) as con:
        for numero, codigo, nome, papeis, finalidades, contato in linhas:
            con.execute("""INSERT INTO atendimento.agenda (numero, codigo, nome, papeis, contato_nome, finalidades)
                           VALUES (%s, %s, %s, %s, %s, %s)""", (numero, codigo, nome, papeis, contato, finalidades))


def _copia(cfg, fretes, com_contato=False):
    with conexao(cfg) as con:
        fretes_andamento._trocar(con, fretes, com_contato)


@pytest.fixture
def base(cfg, tmp_path):
    c = replace(cfg, responde=True, olivia_fala=True, campo_pasta=tmp_path / "campo",
                erp_segredo="segredo-de-teste", erp_agente="ATENDIMENTO")
    _agenda(c, [(JARDEL, CJS, "CJS TRANSPORTES LTDA", ["fornecedor", "transportadora"], ["logistica"], "Jardel Souza")])
    with conexao(c) as con:
        d = con.execute("INSERT INTO atendimento.destinos (nome, whatsapp, ativo) VALUES ('Benedito', %s, true) "
                        "RETURNING id", (BENEDITO,)).fetchone()["id"]
        con.execute("UPDATE atendimento.menu SET destino_id = %s WHERE chave = 'fretes'", (d,))
    return c


@pytest.fixture
def ligada(base):
    _ajuste(base, logistica.AJUSTE, "true")
    _copia(base, [FRETE, DE_OUTRA])
    return base


def escreve(cfg, s, ia, corpo, wamid="w1", agora=AGORA):
    passo(cfg, s, texto(wamid, corpo, numero=JARDEL), ia=ia, agora=agora, numero=JARDEL, bsuid="BR.jardel",
          nome="Jardel")


def ler(cfg, sql, *a):
    with conexao(cfg) as con:
        return con.execute(sql, a).fetchall()


def textos(s):
    return [t for (k, _, t, _) in s.enviadas if k == "texto"]


# ── a agenda (D2) ──────────────────────────────────────────────────────────────────────────────

def test_a_agenda_grava_as_finalidades_e_sem_o_campo_fica_vazia(cfg):
    c = replace(cfg, erp_segredo="segredo-de-teste")
    linhas = [{"numero": JARDEL, "codigo": CJS, "nome": "CJS", "papeis": ["transportadora"],
               "finalidades": ["Logistica", "relacionamento"]},
              {"numero": "5549900001111", "codigo": 1, "nome": "SEM CAMPO", "papeis": ["cliente"]}]
    assert agenda.atualizar(c, buscar=lambda _c: linhas) == {"linhas": 2}
    por = {r["codigo"]: r["finalidades"] for r in ler(c, "SELECT codigo, finalidades FROM atendimento.agenda")}
    assert por == {CJS: ["logistica", "relacionamento"], 1: []}
    with conexao(c) as con:
        assert agenda.reconhecer(con, JARDEL)["erp_finalidades"] == ["logistica", "relacionamento"]


# ── a copia (D7) ───────────────────────────────────────────────────────────────────────────────

def test_a_copia_desligada_nao_pede_nada(base):
    assert fretes_andamento.volta(base, buscar=lambda *a, **k: pytest.fail("pediu"), token=lambda c: "t") == {
        "desligada": True}


def test_a_copia_troca_sem_telefone_sem_a_segunda_chave(base):
    _ajuste(base, logistica.AJUSTE, "true")
    pedidos = []

    def buscar(cfg, token, com_contato=False):
        pedidos.append(com_contato)
        return [FRETE, {"carga": "sem numero", "transportadora": CJS}, {**FRETE, "carga": "carga 190", "situacao": "cancelado"}]
    assert fretes_andamento.volta(base, buscar=buscar, token=lambda c: "t") == {"fretes": 1}
    assert pedidos == [False]
    f = ler(base, "SELECT * FROM atendimento.fretes_andamento")
    assert len(f) == 1 and f[0]["contato_celular"] is None and f[0]["cte_chegou"] is True
    assert f[0]["nota_chegou"] is False and f[0]["outra_endereco"] == "Linha São Pedro, km 4"


def test_a_copia_com_a_segunda_chave_traz_o_telefone(base):
    _ajuste(base, logistica.AJUSTE, "true")
    _ajuste(base, logistica.AJUSTE_CONTATO, "true")
    pedidos = []

    def buscar(cfg, token, com_contato=False):
        pedidos.append(com_contato)
        return [FRETE]
    fretes_andamento.volta(base, buscar=buscar, token=lambda c: "t")
    assert pedidos == [True]
    assert ler(base, "SELECT contato_celular FROM atendimento.fretes_andamento")[0]["contato_celular"] == \
        CELULAR_DA_OUTRA_PONTA


def test_o_erp_fora_mantem_a_copia_e_a_lista_vazia_esvazia(base):
    from backend import erp
    _ajuste(base, logistica.AJUSTE, "true")
    _copia(base, [FRETE])

    def fora(*a, **k):
        raise erp.ErpIndisponivel("o ERP não respondeu")
    assert fretes_andamento.volta(base, buscar=fora, token=lambda c: "t") == {"erro": "o ERP não respondeu"}
    assert len(ler(base, "SELECT 1 FROM atendimento.fretes_andamento")) == 1
    assert fretes_andamento.volta(base, buscar=lambda *a, **k: [], token=lambda c: "t") == {"fretes": 0}
    assert not ler(base, "SELECT 1 FROM atendimento.fretes_andamento")


# ── o reconhecimento (D1, D3, D10) ─────────────────────────────────────────────────────────────

def test_quem_e(base):
    _agenda(base, [("5549911112222", 10, "PRODUTOR X", ["produtor"], ["logistica"], "Ana"),
                   ("5549933334444", 11, "SO CLIENTE", ["cliente"], ["logistica"], "Bia"),
                   ("5549955556666", 12, "SEM FINALIDADE", ["transportadora"], ["relacionamento"], "Caio"),
                   ("5549977778888", 13, "TRANSP A", ["transportadora"], ["logistica"], "Davi"),
                   ("5549977778888", 14, "TRANSP B", ["transportadora"], ["logistica"], "Davi"),
                   (BENEDITO, 15, "TRANSP DO BENEDITO", ["transportadora"], ["logistica"], "Benedito")])
    with conexao(base) as con:
        assert logistica.quem_e(con, JARDEL)["papel"] == "transportadora"
        assert logistica.quem_e(con, "5549911112222")["papel"] == "produtor"
        assert logistica.quem_e(con, "5549933334444") is None      # cliente: e o trecho do cliente (fora)
        assert logistica.quem_e(con, "5549955556666") is None      # sem a finalidade
        assert logistica.quem_e(con, "5549977778888") is None      # duas transportadoras: nao escolhe no chute
        assert logistica.quem_e(con, BENEDITO) is None              # da casa (destino ativo)


def test_chave_desligada_e_o_caminho_de_hoje(base):
    _copia(base, [FRETE])
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Oi! Sou a OlivIA."}]
    escreve(base, s, ia, "boa tarde, aqui é o Jardel")
    assert all("CONTATO DE LOGÍSTICA" not in ch["sistema"] for ch in getattr(ia, "chamadas", []))


def test_transportadora_que_tambem_e_cliente_fica_na_logistica(base):
    with conexao(base) as con:
        con.execute("UPDATE atendimento.agenda SET papeis = '{cliente,fornecedor,transportadora}' WHERE numero = %s",
                    (JARDEL,))
    _ajuste(base, logistica.AJUSTE, "true")
    _ajuste(base, "olivia.atende_carteira", "true")
    _ajuste(base, "olivia.carteira_sempre", "true")
    _copia(base, [FRETE])
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Oi, Jardel!"}]
    escreve(base, s, ia, "boa tarde")
    assert "CONTATO DE LOGÍSTICA" in ia.chamadas[0]["sistema"]


# ── o modo (D4, D5, D5a, D6) ───────────────────────────────────────────────────────────────────

def test_o_que_vai_ao_modelo_e_so_desta_transportadora(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Oi, Jardel! O CT-e da carga 189 já vi aqui."}]
    escreve(ligada, s, ia, "boa tarde, como ta a carga?")
    ch = ia.chamadas[0]
    assert "CONTATO DE LOGÍSTICA" in ch["sistema"]
    x = ch["extra"]
    assert "Primeiro nome: Jardel" in x and "CJS TRANSPORTES" in x and "carga 189 (EM ROTA)" in x
    assert "Linha São Pedro, km 4" in x and "O CT-e deste frete JÁ CHEGOU" in x and "número 4512" in x
    assert "A nota de Vilmar Biasuz para esta carga ainda NÃO chegou" in x
    assert "carga 200" not in x and "Cliente Secreto" not in x         # D6: frete de outra transportadora
    assert CELULAR_DA_OUTRA_PONTA not in x and "valor" not in x.lower()
    assert "passar_contato_da_outra_ponta" not in ch["ferramentas"]   # D5b: a segunda chave desligada
    assert textos(s) == ["Oi, Jardel! O CT-e da carga 189 já vi aqui."]
    assert ler(ligada, "SELECT logistica FROM atendimento.conversas")[0]["logistica"] is True


def test_a_copia_velha_ela_diz_que_nao_consegue_conferir(ligada):
    with conexao(ligada) as con:
        con.execute("UPDATE atendimento.ajustes SET atualizado_em = now() - interval '1 hour' WHERE chave = %s",
                    (fretes_andamento.AJUSTE_COPIA,))
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Não consigo conferir agora."}]
    escreve(ligada, s, ia, "e a carga?")
    x = ia.chamadas[0]["extra"]
    assert "NÃO CONSIGO CONFERIR AGORA" in x and "carga 189" not in x


def test_sem_frete_ela_ve_as_cargas_abertas(base):
    _ajuste(base, logistica.AJUSTE, "true")
    _copia(base, [DE_OUTRA])
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Oi!"}]
    escreve(base, s, ia, "tem carga?")
    x = ia.chamadas[0]["extra"]
    assert "nenhum frete contratado com esta transportadora" in x and "Cliente Secreto" not in x


# ── a ficha (D8) e a trava (D9) ────────────────────────────────────────────────────────────────

def test_o_aviso_vira_ficha_a_quem_cuida_de_fretes(ligada):
    janela_do(ligada, BENEDITO, AGORA - timedelta(hours=1))
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [("registrar_aviso", {"carga": "carga 189", "assunto": "documento",
                                                          "texto": "estou com a nota do produtor aqui"})]},
                   {"texto": "Passei ao Benedito."}]
    escreve(ligada, s, ia, "estou com a nota do produtor aqui")
    f = ler(ligada, "SELECT * FROM atendimento.fichas_logistica")
    assert len(f) == 1 and f[0]["enviada_em"] is not None and f[0]["frete_id"] == 189 and f[0]["carga"] == "carga 189"
    ficha = [t for (k, para, t, _) in s.enviadas if k == "texto" and para == BENEDITO]
    assert ficha and "Logística pela OlivIA" in ficha[0] and "Jardel Souza" in ficha[0] and "carga 189" in ficha[0]
    assert "Passei ao Benedito." in textos(s)
    assert "A ficha SAIU" in str(ia.chamadas[1]["mensagens"])


def test_dizer_que_avisou_sem_ficha_vira_ficha_de_fato(ligada):
    janela_do(ligada, BENEDITO, AGORA - timedelta(hours=1))
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Já avisei o Benedito!"}]
    escreve(ligada, s, ia, "cheguei na lavoura")
    assert "Já avisei o Benedito!" not in textos(s)
    assert logistica.PASSEI % "Benedito" in textos(s)
    f = ler(ligada, "SELECT texto, enviada_em FROM atendimento.fichas_logistica")
    assert f[0]["texto"] == "cheguei na lavoura" and f[0]["enviada_em"] is not None
    assert any(r["resumo"] == olivia.RECUSADA_AVISO for r in ler(ligada, "SELECT resumo FROM atendimento.enviadas"))


def test_o_pdf_nao_e_baixado_mesmo_com_os_boletos_ligados(ligada):
    """Caminho A (dono, 08/12/2026): o contato de logistica entra antes do caminho do boleto."""
    from tests.test_olivia import doc
    _ajuste(ligada, "boletos.receber", "true")
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Por segurança não recebo documento por aqui; confiro pelo sistema."}]
    passo(ligada, s, doc("wdoc", numero=JARDEL, nome="CTE 4512.pdf"), ia=ia, agora=AGORA, numero=JARDEL,
          bsuid="BR.jardel", nome="Jardel")
    assert "NÃO foi aberto nem guardado" in ia.chamadas[0]["extra"]
    assert not ler(ligada, "SELECT 1 FROM atendimento.boletos_transito")
    assert not getattr(s, "baixados", [])


# ── o cartao da outra ponta (D5b) ──────────────────────────────────────────────────────────────

def test_o_cartao_da_outra_ponta_so_com_a_segunda_chave_e_sem_o_numero_no_texto(base):
    _ajuste(base, logistica.AJUSTE, "true")
    _ajuste(base, logistica.AJUSTE_CONTATO, "true")
    _copia(base, [FRETE], com_contato=True)
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [("passar_contato_da_outra_ponta", {"carga": "carga 189"})]},
                   {"texto": "Segue o contato do Vilmar, que entrega a carga."}]
    escreve(base, s, ia, "me passa o contato do produtor")
    assert "passar_contato_da_outra_ponta" in ia.chamadas[0]["ferramentas"]
    cartoes = [x for x in s.enviadas if x[0] == "contato"]
    assert cartoes == [("contato", JARDEL, "Vilmar", [CELULAR_DA_OUTRA_PONTA])]
    assert all(CELULAR_DA_OUTRA_PONTA not in t for t in textos(s))
    assert [x[0] for x in s.enviadas].index("contato") > [x[0] for x in s.enviadas].index("texto")


# ── a Recepcao, o desfecho e o vigia (D13) ─────────────────────────────────────────────────────

def test_recepcao_tipo_e_assunto():
    assert RL.tipo({"papeis": ["fornecedor", "transportadora"], "finalidades": ["logistica"]}, 1, False) == "transportadora"
    assert RL.tipo({"papeis": ["produtor"], "finalidades": ["logistica"]}, 1, False) == "logística"
    assert RL.tipo({"papeis": ["fornecedor", "transportadora"], "finalidades": []}, 1, False) == "transportadora"
    assert RL.tipo({"papeis": ["equipe"], "finalidades": ["logistica"]}, 1, False) == "equipe"
    linha = {"ramo": None, "motivo": None, "trabalhe": False, "curriculo": False, "situacao": "em_curso",
             "interesse_id": None, "raiz": None, "lead_id": None, "logistica": True, "campanha": None}
    assert RL.assunto(linha)["codigo"] == "logistica"


def test_o_desfecho_com_a_ficha_de_logistica():
    c = {"curriculo": False, "situacao": "em_curso", "ia_confirmou": None, "link_em": None, "trabalhe": False,
         "conduzida_por": "olivia", "ficha_da_carteira": None}
    assert not terminou_bem({**c, "ficha_logistica": None})
    assert terminou_bem({**c, "ficha_logistica": True})
    assert not terminou_bem({**c, "ficha_logistica": False})


def test_o_resumo_do_dia_conta_a_logistica():
    t = olivia.resumo_do_dia(2, 2, [], 0, [], logistica={"conversas": 2, "fichas": 1, "com_erro": 1})
    assert "logística: 2 conversas, 1 ficha entregue, 1 sem envio" in t


def test_a_data_do_frete_e_lida(ligada):
    with conexao(ligada) as con:
        assert fretes_andamento.do_frete(con, CJS, "carga 189")["data"] == date(2026, 12, 9)
        assert fretes_andamento.do_frete(con, CJS, "carga 200") is None


# ── o rastreamento por entrega (dono, 08/12/2026) ───────────────────────────────────────────────

def test_o_rastreamento_por_entrega_vai_ao_modelo(base):
    _ajuste(base, logistica.AJUSTE, "true")
    _copia(base, [ENTREGA])
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "A primeira já consta entregue."}]
    escreve(base, s, ia, "ja entreguei em ipiranga, to indo pra angatuba")
    x = ia.chamadas[0]["extra"]
    assert "Entregas: 1 de 2 entregues" in x
    assert "Agro A (Ipiranga/PR): ENTREGUE em 08/12" in x
    assert "Agro B (Angatuba/SP): ainda sem confirmação de entrega" in x
    assert "ENTREGAS:" in ia.chamadas[0]["sistema"]


def test_a_coleta_nao_tem_linha_de_entregas(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Oi"}]
    escreve(ligada, s, ia, "oi")
    assert "Entregas:" not in ia.chamadas[0]["extra"]


# ── a regra do saldo do frete (dono, 08/12/2026) ────────────────────────────────────────────────

FRAN = "5549999112200"
FINALIZADO = {**FRETE, "carga": "carga 150", "situacao": "finalizado", "finalizado_em": "2026-12-08T09:31:54-03:00",
              "direcao": "entrega", "outra_ponta": [{"nome": "Agro A", "cidade": "Ipiranga/PR", "endereco": "Rua 1"}],
              "entregas": [{"ordem": 1, "cliente": "Agro A", "cidade": "Ipiranga/PR", "entregue": True,
                            "entregue_em": "2026-12-08T09:31:54-03:00"}]}


def _fran_no_financeiro(cfg):
    with conexao(cfg) as con:
        d = con.execute("INSERT INTO atendimento.destinos (nome, whatsapp, ativo) VALUES ('Fran Financeiro', %s, true) "
                        "RETURNING id", (FRAN,)).fetchone()["id"]
        con.execute("UPDATE atendimento.menu SET destino_id = %s WHERE chave = 'financeiro.pagamentos'", (d,))


def test_a_copia_guarda_o_finalizado_com_a_data(base):
    _copia(base, [FINALIZADO])
    f = ler(base, "SELECT situacao, finalizado_em FROM atendimento.fretes_andamento")[0]
    assert f["situacao"] == "finalizado" and f["finalizado_em"] is not None


def test_o_finalizado_vai_ao_modelo_com_a_regra_do_saldo(base):
    _ajuste(base, logistica.AJUSTE, "true")
    _copia(base, [FINALIZADO, ENTREGA])
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Já identifiquei: a carga 150 foi concluída."}]
    escreve(base, s, ia, "e o saldo da carga 150?")
    x, sistema = ia.chamadas[0]["extra"], ia.chamadas[0]["sistema"]
    assert "carga 150 (FINALIZADO em 08/12: entrega concluída" in x
    assert "carga 300 (EM ROTA)" in x and x.index("carga 300") < x.index("carga 150")   # o em rota primeiro
    assert "4b. O SALDO DO FRETE" in sistema and "pagamentos do dia" in sistema and "passar_ao_financeiro" in sistema


def test_o_cartao_da_outra_ponta_nao_vale_para_o_finalizado(base):
    _ajuste(base, logistica.AJUSTE, "true")
    _ajuste(base, logistica.AJUSTE_CONTATO, "true")
    _copia(base, [FINALIZADO], com_contato=True)
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Oi"}]
    escreve(base, s, ia, "oi")
    assert "passar_contato_da_outra_ponta" not in ia.chamadas[0]["ferramentas"]


def test_a_cobranca_de_saldo_concluido_vai_ao_financeiro(base):
    _ajuste(base, logistica.AJUSTE, "true")
    _fran_no_financeiro(base)
    _copia(base, [FINALIZADO])
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [("passar_ao_financeiro", {})]},
                   {"texto": "A cobrança do saldo é com o financeiro; segue o contato da Fran."}]
    escreve(base, s, ia, "ainda nao caiu o saldo da carga 150")
    assert "passar_ao_financeiro" in ia.chamadas[0]["ferramentas"]
    assert "A cobrança do saldo é com o financeiro; segue o contato da Fran." in textos(s)
    assert any(FRAN in str(x) for x in s.enviadas if x[0] != "texto" or "wa.me" in x[2])
