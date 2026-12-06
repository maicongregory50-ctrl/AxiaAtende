"""A regiao distante (dono, 04/12/2026): Norte, Nordeste e Centro-Oeste so atacado. Em `passar_contato` o modelo
informa o estado, o produto, o volume e a excecao; QUEM DECIDE e o codigo: sem volume, manda perguntar; abaixo de
12 t, manda a explicacao da logistica e fecha, sem contato; com 12 t ou mais, ou categoria superior, a ficha vai a
quem atende e o cartao sai. Origem: as conversas do Ceara e do Maranhao de 03/12/2026."""
from backend import olivia as O
from backend.banco import conexao
from tests.avisos_meta import texto
from tests.saida_falsa import IAFalsa, SaidaFalsa
from tests.test_olivia_venda import AGORA, conversa, ler, passo, resumos, venda  # noqa: F401

CEARA = "5588999991863"
OUTRO = "comercial.produtor.outro"


def _chamada(uf="CE", volume=-1, superior=False, produto="milheto", chave=OUTRO):
    return ("passar_contato", {"chave": chave, "uf": uf, "produto": produto, "volume_t": volume,
                               "categoria_superior": superior})


def _falar(cfg, s, ia, corpo="sou produtora do Ceará, quero preço de milheto", numero=CEARA, wamid="w1"):
    passo(cfg, s, texto(wamid, corpo, numero=numero), ia, numero=numero, bsuid="BR.ce.1", nome="Thaynara")


def test_a_regra_e_a_ferramenta_so_com_a_chave(venda):
    with conexao(venda) as con:
        assert O.sonda_distante(con) is True   # nasce ligada: o ajuste nao existe no banco
        i = O.instrucao(con)
        assert "22a. REGIÃO DISTANTE" in i and "a partir de 12 toneladas" in i and "CE" in i and "MS" in i
        f = [f for f in O.ferramentas(con, {"id": 0, "trabalhe": False}) if f["name"] == "passar_contato"][0]
        assert set(f["input_schema"]["required"]) == {"chave", "uf", "produto", "volume_t", "categoria_superior", "empresa"}
        con.execute("INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, 'false'::jsonb)", (O.AJUSTE_SONDA,))
        assert O.sonda_distante(con) is False and "22a." not in O.instrucao(con)
        f = [f for f in O.ferramentas(con, {"id": 0, "trabalhe": False}) if f["name"] == "passar_contato"][0]
        assert set(f["input_schema"]["required"]) == {"chave", "uf", "produto", "empresa"}   # a ficha de empresa (06/12)
        con.execute("INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, 'false'::jsonb)", (O.AJUSTE_FICHA_EMPRESA,))
        f = [f for f in O.ferramentas(con, {"id": 0, "trabalhe": False}) if f["name"] == "passar_contato"][0]
        assert f["input_schema"]["required"] == ["chave"]


def test_quem_fala_por_uma_empresa_tem_a_ficha_mandada_antes_do_cartao(venda):
    """O Rodrigo, da BAT Brasil (04/12/2026): saiu com o cartao de qualquer um; a cotacao foi de 1,4 mil toneladas."""
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Na sua região quem atende é o nosso consultor.",
                    "ferramentas": [("passar_contato", {"chave": "comercial.revenda.rs", "uf": "RS", "volume_t": -1,
                                                        "produto": "sementes de inverno", "categoria_superior": False,
                                                        "empresa": "BAT Brasil"})]}]
    passo(venda, s, texto("w1", "trabalho na BAT Brasil, do RS, queremos sementes de inverno", numero="5551999992597"), ia,
          numero="5551999992597", bsuid="BR.rs.1", nome="Rodrigo Toneli")
    assert [x[0] for x in s.enviadas][-1] == "contato"
    lead = ler(venda, "SELECT * FROM atendimento.leads")[0]
    assert lead["nome"] == "Rodrigo Toneli (BAT Brasil)" and lead["uf"] == "RS" and lead["finalidade"] == "empresa"
    assert lead["resumo"] == "EMPRESA: BAT Brasil." and lead["produto"] == "sementes de inverno"
    assert lead["enviada_em"] is not None or lead["erro"]
    from backend import lead as L
    ficha = L.texto_da_ficha(lead, "5551999992597")
    assert ficha.startswith("*Lead da OlivIA* (empresa, RS)") and "Procura: sementes de inverno" in ficha
    assert "incompleta" not in ficha and "BAT Brasil" in ficha
    assert L.linha_da_ficha(lead, "5551999992597").startswith("Lead empresa RS: Rodrigo Toneli (BAT Brasil)")
    with conexao(venda) as con:
        assert "QUEM FALA POR UMA EMPRESA JÁ DISSE A CATEGORIA" in O.instrucao(con)


def test_sem_empresa_e_de_perto_nao_ha_ficha(venda):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Quem atende é o nosso consultor.",
                    "ferramentas": [("passar_contato", {"chave": "comercial.revenda.rs", "uf": "RS", "volume_t": -1,
                                                        "produto": "aveia", "categoria_superior": False, "empresa": ""})]}]
    passo(venda, s, texto("w1", "sou revenda do RS, tem aveia?", numero="5551999990000"), ia, numero="5551999990000",
          bsuid="BR.rs.2", nome="João")
    assert [x[0] for x in s.enviadas][-1] == "contato" and not ler(venda, "SELECT 1 FROM atendimento.leads")


def test_o_ddd_distante_vira_nota_e_o_de_casa_nao(venda):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Boa tarde, Thaynara! Em que posso ajudar?"}]
    _falar(venda, s, ia, corpo="boa tarde")
    assert "DDD DO NÚMERO" in ia.chamadas[0]["extra"] and "Ceará (CE)" in ia.chamadas[0]["extra"]
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Boa tarde! Em que posso ajudar?"}]
    passo(venda, s, texto("w9", "boa tarde", numero="5549988887777"), ia, numero="5549988887777", bsuid="BR.sc.9")
    assert "DDD DO NÚMERO" not in ia.chamadas[0]["extra"]


def test_sem_o_volume_ela_ouve_que_tem_de_perguntar_e_nada_sai(venda):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [_chamada(volume=-1)]}, {"texto": "Temos milheto. Quanto você precisa?"}]
    _falar(venda, s, ia)
    volta = ia.chamadas[1]["mensagens"][-1]["content"][0]["content"]
    assert "ainda NÃO passe o contato" in volta and "QUANTO" in volta
    assert [x[0] for x in s.enviadas] == ["texto"] and s.ultima[2].startswith("Temos milheto")
    assert conversa(venda)["situacao"] == "em_curso" and conversa(venda)["destino_id"] is None


def test_volume_pequeno_recebe_a_explicacao_da_logistica_e_a_conversa_fecha_sem_contato(venda):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [_chamada(volume=0.3)]}, {"texto": "Não devia sair: a ferramenta encerrou."}]
    _falar(venda, s, ia, corpo="sou produtora do Ceará, preciso de 300 kg de milheto")
    assert [x[0] for x in s.enviadas] == ["texto"]
    assert s.ultima[2] == O.TEXTO_DA_LOGISTICA and "12 toneladas" in s.ultima[2]
    c = conversa(venda)
    assert c["situacao"] == "encerrada" and c["destino_id"] is None and c["link_em"] is None
    assert any(r.startswith(O.LOGISTICA + ": CE, 0.3 t") for r in resumos(venda))
    assert not ler(venda, "SELECT 1 FROM atendimento.leads")


def test_quem_nao_quis_dizer_o_volume_tambem_ouve_a_logistica(venda):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [_chamada(uf="MA", volume=0, chave="comercial.revenda.outro")]}]
    _falar(venda, s, ia, corpo="revenda do Maranhão, só quero o preço", numero="5598999995683")
    assert s.ultima[2] == O.TEXTO_DA_LOGISTICA and conversa(venda)["situacao"] == "encerrada"


def test_atacado_passa_e_a_ficha_vai_antes_do_cartao(venda):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Nesse volume quem atende é o nosso consultor.", "ferramentas": [_chamada(uf="GO", volume=15)]}]
    _falar(venda, s, ia, corpo="revenda de Goiás, preciso de 15 toneladas de milheto", numero="5562999990001")
    tipos = [x[0] for x in s.enviadas]
    assert tipos[-1] == "contato" and "texto" in tipos
    lead = ler(venda, "SELECT * FROM atendimento.leads")[0]
    assert lead["uf"] == "GO" and lead["tamanho"] == "15 t" and lead["produto"] == "milheto"
    assert "REGIÃO DISTANTE (Goiás, GO)" in lead["resumo"] and "atacado" in lead["resumo"]
    c = conversa(venda)
    assert c["situacao"] == "com_link" and c["destino_id"] is not None
    # a ficha sai (ou tenta sair) ANTES do cartao: ou foi enviada, ou guardou o motivo
    assert lead["enviada_em"] is not None or lead["erro"]
    if lead["enviada_em"] is not None:
        ordem = [r["resumo"] for r in ler(venda, "SELECT resumo FROM atendimento.enviadas ORDER BY id")]
        assert ordem.index("lead da olivia: ficha") < ordem.index("link: %s" % OUTRO)


def test_categoria_superior_passa_com_volume_pequeno(venda):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Quem atende é o nosso consultor.",
                    "ferramentas": [_chamada(uf="MT", volume=0.5, superior=True, produto="aveia preta Embrapa 139 básica")]}]
    _falar(venda, s, ia, corpo="produtor de MT, quero 500 kg de aveia Embrapa 139 categoria básica", numero="5565999990002")
    assert [x[0] for x in s.enviadas][-1] == "contato"
    lead = ler(venda, "SELECT * FROM atendimento.leads")[0]
    assert "categoria superior" in lead["resumo"] and lead["tamanho"] == "0,5 t"


def test_estado_da_regiao_e_o_dito_e_sem_ele_vale_o_ddd(venda):
    # DDD do Ceara, mas a pessoa disse SC: o estado dito manda, e o contato sai sem sondagem
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Quem atende é o nosso consultor.",
                    "ferramentas": [_chamada(uf="SC", volume=-1, chave="comercial.produtor.sc")]}]
    _falar(venda, s, ia, corpo="sou produtor de SC, tem aveia?")
    assert [x[0] for x in s.enviadas][-1] == "contato"


def test_sem_o_estado_dito_vale_o_ddd_do_numero(venda):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [_chamada(uf="", volume=1)]}]
    _falar(venda, s, ia, corpo="quero 1 tonelada de milheto", numero="5586999990003")
    assert s.ultima[2] == O.TEXTO_DA_LOGISTICA
    with conexao(venda) as con:
        class P:
            wa_id = "554988887777"
        assert O.uf_do_ddd(P) == "" and O._regiao_distante(con, P, {"uf": ""}) == ""


def test_com_a_chave_desligada_o_contato_sai_como_antes(venda):
    with conexao(venda) as con:
        con.execute("INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, 'false'::jsonb)", (O.AJUSTE_SONDA,))
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Quem atende é o nosso consultor.", "ferramentas": [("passar_contato", {"chave": OUTRO})]}]
    _falar(venda, s, ia)
    assert [x[0] for x in s.enviadas][-1] == "contato" and "DDD DO NÚMERO" not in ia.chamadas[0]["extra"]
