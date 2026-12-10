"""#2594: a OlivIA atende o produtor que chega pelo anuncio de cooperantes (o modo cooperante, backend/multiplicador.py).
Spec e plano: docs/specs/2026-12-10-olivia-atende-o-produtor-do-anuncio-de-cooperantes*.md. Meta e IA falsas, banco
de teste. O que se prova:
- a migracao 098: a marca da conversa e os tres ajustes, a chave desligada e a lista vazia;
- o reconhecimento e a precedencia (D1, D3): o anuncio registrado entra; a vaga vence o mesmo numero; quem e da casa
  nao entra; chave desligada nao entra; a mensagem seguinte, sem referencia, fica na conversa marcada; "menu" sai;
- o que vai ao modelo (D4, D5): o guia, sem o rascunho de 18/11, sem a regra da regiao distante; o que ja foi dito;
- as marcas do codigo (D6), a ficha a DJ com o cartao depois (D7), a ficha atualizada, a trava de fala (D9);
- a segunda rede (D2): a ferramenta so com a chave, e ela marca a conversa;
- a porta do Marketing (D8), a ficha da conversa parada, o vigia, a Recepcao e a chave (D10, D11).
"""
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from backend import chaves, multiplicador, olivia
from backend import recepcao_linhas as RL
from backend.banco import conexao
from tests.avisos_meta import texto
from tests.saida_falsa import IAFalsa, SaidaFalsa
from tests.test_olivia import passo
from tests.test_olivia_carteira import janela_do

AGORA = datetime.now(timezone.utc)
PRODUTOR = "5567999001122"        # DDD 67, Mato Grosso do Sul
DJ = "5549999117572"
ANUNCIO = "120214000000000001"
FRASE_DO_BOTAO = "Olá! Tenho interesse em ser produtor cooperante."


def _ajuste(cfg, chave, valor):
    with conexao(cfg) as con:
        con.execute("""INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, %s::jsonb)
                       ON CONFLICT (chave) DO UPDATE SET valor = excluded.valor""", (chave, valor))


def ler(cfg, sql, *a):
    with conexao(cfg) as con:
        return con.execute(sql, a).fetchall()


def textos(s, para=PRODUTOR):
    return [t for (k, p, t, _) in s.enviadas if k == "texto" and p == para]


@pytest.fixture
def base(cfg):
    c = replace(cfg, responde=True, olivia_fala=True)
    with conexao(c) as con:   # o destino da DJ nasce com a migracao 002; aqui ele ganha o numero do teste
        d = con.execute("UPDATE atendimento.destinos SET whatsapp = %s, ativo = true WHERE nome = 'Djeison de Oliveira' "
                        "RETURNING id", (DJ,)).fetchone()["id"]
    _ajuste(c, multiplicador.AJUSTE_DESTINO, str(d))
    with conexao(c) as con:   # D8: o aviso do Marketing, como a porta /pedido/anuncio grava
        con.execute("INSERT INTO atendimento.anuncios (meta_id, codigo, atendimento, estado) VALUES (%s, 'ANU-0001', "
                    "'cooperante', 'rodando')", (ANUNCIO,))
    return c


@pytest.fixture
def ligada(base):
    _ajuste(base, multiplicador.AJUSTE, "true")
    return base


def escreve(cfg, s, ia, corpo, wamid="w1", anuncio=None, agora=AGORA):
    m = texto(wamid, corpo, numero=PRODUTOR)
    if anuncio:
        m["referral"] = {"source_id": anuncio, "source_type": "ad", "headline": "api.whatsapp.com"}
    passo(cfg, s, m, ia=ia, agora=agora, numero=PRODUTOR, bsuid="BR.produtor", nome="Claudemir Rossato")


def conversa(cfg):
    return ler(cfg, "SELECT * FROM atendimento.conversas ORDER BY id DESC LIMIT 1")[0]


def ficha(cfg):
    r = ler(cfg, "SELECT * FROM atendimento.leads ORDER BY id DESC LIMIT 1")
    return r[0] if r else None


# ── a migracao ─────────────────────────────────────────────────────────────────────────────────

def test_a_migracao_nasce_desligada_com_a_lista_vazia(cfg):
    v = {r["chave"]: r["valor"] for r in ler(cfg, """SELECT chave, valor FROM atendimento.ajustes
                                                       WHERE chave LIKE 'olivia.%%cooperante%%'""")}
    assert ler(cfg, "SELECT count(*) AS n FROM atendimento.anuncios")[0]["n"] == 0
    dj = ler(cfg, "SELECT id FROM atendimento.destinos WHERE nome = 'Djeison de Oliveira'")[0]["id"]
    assert v == {"olivia.atende_cooperante": False, "olivia.cooperante_destino": dj}   # lido pelo nome
    assert ler(cfg, """SELECT column_default FROM information_schema.columns WHERE table_schema = 'atendimento'
                        AND table_name = 'conversas' AND column_name = 'cooperante'""")[0]["column_default"] == "false"


# ── as marcas e a area (D6) ────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("area,ha", [("120 ha", 120), ("1.200 hectares", 1200), ("50 alqueires", 121),
                                     ("uns 80,5", 80.5), ("não sei", None), ("", None)])
def test_a_area_em_hectares(area, ha):
    r = multiplicador._area_ha(area)
    assert (r is None and ha is None) or round(r) == round(ha)


def test_as_marcas_sao_do_codigo():
    m = multiplicador.marcas
    assert m({"tamanho": "200 ha", "municipio": "Maracaju", "uf": "MS", "produto": "milheto"}) == []
    assert "abaixo dos 80 ha do anúncio" in m({"tamanho": "30 ha", "municipio": "X", "uf": "MS", "produto": "soja"})
    assert "fora da região do anúncio" in m({"tamanho": "200", "municipio": "Chapecó", "uf": "SC", "produto": "x"})
    assert "conferir o raio de Londrina e Maringá" in m({"tamanho": "200", "municipio": "Rolândia", "uf": "PR",
                                                         "produto": "x"})
    assert m({}) == ["área: não informou", "município: não informou", "o que planta: não informou"]


# ── o reconhecimento e a precedencia (D1, D3) ──────────────────────────────────────────────────

def test_pelo_anuncio_entra_no_modo_cooperante(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Que bom, Claudemir! Procuramos cooperante para nabo forrageiro e milheto. De qual "
                             "município você é?"}]
    escreve(ligada, s, ia, FRASE_DO_BOTAO, anuncio=ANUNCIO)
    ch = ia.chamadas[0]
    assert "PRODUTOR RURAL" in ch["sistema"] and "a partir de 80 hectares" in ch["sistema"]
    assert "Fornecedores" not in ch["sistema"].split("GUIA")[0] or "não vai" in ch["sistema"]
    assert "REGIÃO DISTANTE" not in ch["sistema"] and "12 toneladas" not in ch["sistema"]   # a regra 22a nao vale
    assert "multiplicacao-de-sementes-rascunho" not in ch["sistema"]
    assert "veio do anúncio de cooperantes" in ch["extra"] and "Claudemir Rossato" in ch["extra"]
    assert set(ch["ferramentas"]) == {"anotar_cooperante", "entregar_ficha", "encerrar"}
    c, f = conversa(ligada), ficha(ligada)
    assert c["cooperante"] and f["finalidade"] == "cooperante: anuncio"
    assert f["resumo"] == ""   # a frase pronta do botao nao e o que o produtor disse
    assert textos(s) and "município" in textos(s)[0]


def test_chave_desligada_segue_o_caminho_de_hoje(base):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Olá! Me conte em uma linha o que você precisa."}]
    escreve(base, s, ia, FRASE_DO_BOTAO, anuncio=ANUNCIO)
    assert "PRODUTOR RURAL" not in ia.chamadas[0]["sistema"]
    assert "conversa_de_cooperante" not in ia.chamadas[0]["ferramentas"]
    assert not conversa(base)["cooperante"]


def test_a_vaga_vence_o_mesmo_numero(ligada):
    with conexao(ligada) as con:
        con.execute("INSERT INTO atendimento.vagas (titulo, anuncio_ids) VALUES ('Auxiliar', %s)", ([ANUNCIO],))
        assert not multiplicador.do_anuncio(con, ANUNCIO)
        assert multiplicador.do_anuncio(con, None) is False


def test_quem_e_da_casa_nao_entra(ligada):
    from backend.motor import Entrada, Pessoa
    _ajuste(ligada, "interno.ligado", "true")
    e = Entrada(wamid="x", pessoa=Pessoa(bsuid="BR.dj", wa_id=DJ, nome="Djeison"), texto="oi", anuncio=ANUNCIO,
                tipo="text")
    with conexao(ligada) as con:
        assert multiplicador.atende(con, object(), e, AGORA) is False


def test_a_mensagem_seguinte_sem_referencia_fica_na_conversa(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "De qual município você é?"},
                   {"ferramentas": [("anotar_cooperante", {"municipio": "Maracaju", "uf": "MS"})]},
                   {"texto": "E quantos hectares você tem disponíveis?"}]
    escreve(ligada, s, ia, FRASE_DO_BOTAO, anuncio=ANUNCIO)
    escreve(ligada, s, ia, "Sou de Maracaju, MS", wamid="w2")
    assert "PRODUTOR RURAL" in ia.chamadas[1]["sistema"]
    assert "Ainda falta: a área" in str(ia.chamadas[2]["mensagens"])
    f = ficha(ligada)
    assert (f["municipio"], f["uf"], f["resumo"]) == ("Maracaju", "MS", "Sou de Maracaju, MS")
    assert len({r["id"] for r in ler(ligada, "SELECT id FROM atendimento.conversas")}) == 1
    ia3 = IAFalsa()
    ia3.conversa = [{"texto": "E quantos hectares?"}]
    escreve(ligada, s, ia3, "oi?", wamid="w3")
    extra = ia3.chamadas[0]["extra"]   # o que ja foi dito nao se pergunta: a proxima mensagem ja sabe
    assert "O QUE JÁ FOI ANOTADO: município: Maracaju/MS." in extra and "FALTA PERGUNTAR: a área," in extra


def test_menu_sai_da_conversa_de_cooperante(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "De qual município você é?"}]
    escreve(ligada, s, ia, FRASE_DO_BOTAO, anuncio=ANUNCIO)
    escreve(ligada, s, IAFalsa(), "menu", wamid="w2")
    cs = ler(ligada, "SELECT cooperante, situacao FROM atendimento.conversas ORDER BY id")
    assert cs[0]["cooperante"] and cs[0]["situacao"] == "encerrada"
    assert len(cs) == 2 and not cs[1]["cooperante"]


# ── a ficha a DJ (D6, D7) e a trava (D9) ───────────────────────────────────────────────────────

def _ate_a_ficha(cfg, s, ia):
    janela_do(cfg, DJ, AGORA - timedelta(hours=1))
    ia.conversa = [{"texto": "De qual município você é?"},
                   {"ferramentas": [("anotar_cooperante", {"municipio": "Rolândia", "uf": "PR",
                                                           "area": "50 alqueires"})]},
                   {"texto": "Já planta nabo forrageiro ou milheto?"},
                   {"ferramentas": [("anotar_cooperante", {"ja_planta": "milheto, há 3 safras"})]},
                   {"ferramentas": [("entregar_ficha", {})]},
                   {"texto": "Passei os seus dados ao Djeison, que cuida da cooperação. Segue o contato dele."}]
    escreve(cfg, s, ia, FRASE_DO_BOTAO, anuncio=ANUNCIO)
    escreve(cfg, s, ia, "Rolândia PR, tenho 50 alqueires", wamid="w2")
    escreve(cfg, s, ia, "planto milheto faz 3 safras", wamid="w3")


def test_a_ficha_vai_a_dj_e_o_cartao_sai_depois_da_fala(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    _ate_a_ficha(ligada, s, ia)
    f = ficha(ligada)
    assert f["enviada_em"] is not None and f["enviada_como"] == "texto" and f["destino_id"] is not None
    a_dj = [t for (k, p, t, _) in s.enviadas if k == "texto" and p == DJ and "Cooperante" in t]
    assert len(a_dj) == 1
    t = a_dj[0]
    assert "*Cooperante pela OlivIA*" in t and "veio do anúncio de cooperantes" in t and "Rolândia/PR" in t
    assert "50 alqueires" in t and "milheto" in t and "conferir o raio de Londrina e Maringá" in t
    assert "abaixo dos 80 ha" not in t   # 50 alqueires sao 121 ha
    assert "wa.me/%s" % PRODUTOR in t and "Rolândia PR, tenho 50 alqueires" in t
    ordem = [(k, p) for (k, p, _, _) in s.enviadas if p == PRODUTOR]
    assert ordem[-2:] == [("texto", PRODUTOR), ("contato", PRODUTOR)]   # a fala, depois o cartao
    assert [x for x in s.enviadas if x[0] == "contato"][0][3] == [DJ]
    assert conversa(ligada)["ia_confirmou"] is True


def test_mensagem_nova_depois_da_ficha_sai_atualizada_sem_novo_cartao(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    _ate_a_ficha(ligada, s, ia)
    ia.conversa = [{"texto": "Anotado, o Djeison vai ver isso também."}]
    escreve(ligada, s, ia, "esqueci: tenho mais 40 alqueires arrendados", wamid="w4")
    a_dj = [t for (k, p, t, _) in s.enviadas if k == "texto" and p == DJ and "Cooperante" in t]
    assert len(a_dj) == 2 and "(atualizada)" in a_dj[1] and "40 alqueires arrendados" in a_dj[1]
    assert len([x for x in s.enviadas if x[0] == "contato"]) == 1


def test_dizer_que_passou_sem_ficha_vira_a_ficha_de_fato(ligada):
    janela_do(ligada, DJ, AGORA - timedelta(hours=1))
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Já passei seus dados ao responsável!"}]
    escreve(ligada, s, ia, "quero ser cooperante, sou de Dourados", anuncio=ANUNCIO)
    assert "Já passei seus dados ao responsável!" not in textos(s)
    assert multiplicador.PASSEI % "Djeison" in textos(s)
    assert ficha(ligada)["enviada_em"] is not None
    assert [x for x in s.enviadas if x[0] == "contato"]


def test_valor_na_fala_e_recusado(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Pagamos R$ 120,00 a saca."}]
    escreve(ligada, s, ia, FRASE_DO_BOTAO, anuncio=ANUNCIO)
    assert textos(s) == [multiplicador.FRASE_RESERVA]


def test_sem_destino_a_ficha_fica_com_erro_e_ela_nao_diz_que_passou(ligada):
    _ajuste(ligada, multiplicador.AJUSTE_DESTINO, "null")
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [("entregar_ficha", {})]}, {"texto": "Ficou registrado aqui."}]
    escreve(ligada, s, ia, "quero multiplicar milheto", anuncio=ANUNCIO)
    f = ficha(ligada)
    assert f["enviada_em"] is None and f["erro"]
    assert "NÃO saiu" in str(ia.chamadas[1]["mensagens"])
    assert not [x for x in s.enviadas if x[0] == "contato"]


# ── a segunda rede (D2) ────────────────────────────────────────────────────────────────────────

def test_a_segunda_rede_marca_a_conversa_pelo_assunto(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [("conversa_de_cooperante", {})]},
                   {"texto": "Que bom! Procuramos cooperante para nabo forrageiro e milheto. De qual município você é?"}]
    escreve(ligada, s, ia, "vi que vocês procuram quem multiplique semente, tenho interesse")
    ch = ia.chamadas[0]
    assert "conversa_de_cooperante" in ch["ferramentas"] and "7c. PRODUTOR COOPERANTE" in ch["sistema"]
    assert "produtor cooperante" in str(ia.chamadas[1]["mensagens"]).lower()
    c, f = conversa(ligada), ficha(ligada)
    assert c["cooperante"] and f["finalidade"] == "cooperante: assunto"
    assert "multiplique semente" in f["resumo"]
    assert not any(multiplicador_sem_demanda in t for t in textos(s) for multiplicador_sem_demanda in
                   ("não temos demanda aberta",))
    ia2 = IAFalsa()
    ia2.conversa = [{"texto": "Quantos hectares você tem?"}]
    escreve(ligada, s, ia2, "Sou de Naviraí MS", wamid="w2")
    assert "PRODUTOR RURAL" in ia2.chamadas[0]["sistema"]   # a seguinte ja vem ao modo cooperante


# ── a ficha da conversa parada, o vigia e a Recepcao (D6, D11) ─────────────────────────────────

def test_a_conversa_parada_manda_a_ficha_sozinha(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [("anotar_cooperante", {"municipio": "Maracaju", "uf": "MS"})]},
                   {"texto": "Quantos hectares você tem?"}]
    escreve(ligada, s, ia, "Sou de Maracaju", anuncio=ANUNCIO)
    janela_do(ligada, DJ, AGORA)
    with conexao(ligada) as con:
        assert multiplicador.enviar_paradas(con, s, AGORA + timedelta(minutes=30)) == 0
        assert multiplicador.enviar_paradas(con, s, AGORA + timedelta(hours=3)) == 1
        assert multiplicador.enviar_paradas(con, s, AGORA + timedelta(hours=4)) == 0
    t = [t for (k, p, t, _) in s.enviadas if p == DJ and "Cooperante" in t][0]
    assert "área: não informou" in t and "Maracaju/MS" in t


def test_o_vigia_conta_e_acusa_o_anuncio_desconhecido(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    janela_do(ligada, DJ, AGORA - timedelta(hours=1))
    ia.conversa = [{"ferramentas": [("entregar_ficha", {})]}, {"texto": "Passei ao Djeison."}]
    escreve(ligada, s, ia, "quero multiplicar", anuncio=ANUNCIO)
    m = texto("w9", "Olá! Quero saber mais.", numero="5543999000111")
    m["referral"] = {"source_id": "999", "source_type": "ad"}
    ia2 = IAFalsa()
    ia2.conversa = [{"texto": "Olá! Me conte em uma linha o que você precisa."}]
    passo(ligada, s, m, ia=ia2, agora=AGORA, numero="5543999000111", bsuid="BR.outro", nome="Outro")
    with conexao(ligada) as con:
        d = multiplicador.do_dia(con, AGORA - timedelta(hours=24))
    assert d == {"conversas": 1, "fichas": 1, "com_erro": 0, "anuncio_desconhecido": 1}
    r = olivia.resumo_do_dia(2, 1, [], 0, [], cooperante=d)
    assert "cooperante: 1 conversa, 1 ficha entregue" in r and "anúncio que o atendimento não conhece" in r


def test_a_recepcao_mostra_o_assunto_e_o_tipo():
    l = {"ramo": None, "motivo": None, "trabalhe": False, "curriculo": False, "situacao": "em_curso",
         "logistica": False, "cooperante": True, "interesse_id": None, "raiz": None, "lead_id": 7, "campanha": None}
    assert RL.assunto(l) == {"codigo": "cooperante", "rotulo": "cooperante"}
    assert RL.tipo(None, 0, False, True) == "cooperante"
    assert RL.tipo({"papeis": ["cliente"], "finalidades": []}, 1, False, True) == "cliente"


# ── a chave e a porta do Marketing (D8, D10) ────────────────────────────────────────────────────────────────────

def test_ligar_exige_o_destino(base):
    _ajuste(base, multiplicador.AJUSTE_DESTINO, "null")
    with conexao(base) as con:
        assert "destino" in chaves.mudar(con, multiplicador.AJUSTE, True, "Maicon", "tela")
    _ajuste(base, multiplicador.AJUSTE_DESTINO,
            str(ler(base, "SELECT id FROM atendimento.destinos WHERE whatsapp = %s", DJ)[0]["id"]))
    with conexao(base) as con:
        assert chaves.mudar(con, multiplicador.AJUSTE, True, "Maicon", "tela") == ""


def test_a_porta_do_marketing_grava_e_atualiza_o_anuncio(cfg):
    """D8: o publicador do Marketing avisa o anuncio criado na Meta e cada mudanca de estado; sem a chave, 403."""
    from fastapi.testclient import TestClient
    from backend.main import criar_app
    c = replace(cfg, chave_pedido="chave-do-marketing")
    chave = {"X-Axiaatende-Chave": "chave-do-marketing"}
    corpo = {"codigo": "ANU-0001", "meta_id": "120214000000000099", "atendimento": "cooperante", "estado": "rodando"}
    with TestClient(criar_app(c)) as t:
        assert t.post("/pedido/anuncio", json=corpo).status_code == 403
        assert t.post("/pedido/anuncio", json=dict(corpo, atendimento="venda"), headers=chave).status_code == 422
        assert t.post("/pedido/anuncio", json=dict(corpo, meta_id="12a"), headers=chave).status_code == 422
        assert t.post("/pedido/anuncio", json=corpo, headers=chave).status_code == 200
        assert t.post("/pedido/anuncio", json=dict(corpo, estado="pausado"), headers=chave).status_code == 200
    r = ler(c, "SELECT * FROM atendimento.anuncios")
    assert len(r) == 1 and r[0]["estado"] == "pausado" and r[0]["codigo"] == "ANU-0001"
    with conexao(c) as con:
        assert multiplicador.anuncios(con) == ["120214000000000099"] and multiplicador.do_anuncio(con, "120214000000000099")
