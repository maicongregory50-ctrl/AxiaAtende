"""#1098: o Trabalhe conosco. A conversa do candidato (as tres telas da maquete, com o ajuste "so
PDF"), as respostas fixas, a mensagem a Fran, o retorno dela e os doze meses."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from backend import envio as envio_mod
from backend import recepcionista as R
from backend import vaga as V
from backend.banco import conexao
from tests.avisos_meta import aviso, texto, toque
from tests.saida_falsa import IAFalsa, SaidaFalsa

QUINTA_14H = datetime(2026, 10, 8, 17, 0, tzinfo=timezone.utc)
ANUNCIO = "120249624037810192"
CANDIDATO = "5549988887777"
TRIAGEM = {"requisitos": [{"situacao": "consta", "fonte": "Agronomia UFSC"},
                          {"situacao": "nao_consta", "fonte": ""},
                          {"situacao": "consta", "fonte": "revenda"},
                          {"situacao": "nao", "fonte": "Cascavel, PR"}],
           "resumo": "perfil comercial", "legivel": True}


@pytest.fixture(autouse=True)
def so_a_comercial(cfg):
    """#1474: a migracao 062 fecha a Comercial e abre duas vagas. Estes testes nasceram com a
    Comercial como a UNICA vaga aberta (o anuncio, os requisitos, a pergunta do menu): a fixture
    devolve esse estado; os testes da lista (#1474) reabrem as duas de proposito."""
    with conexao(cfg) as con:
        con.execute("UPDATE atendimento.vagas SET aberta = (id = 1), fechada_em = CASE WHEN id = 1 THEN NULL ELSE now() END")


def duas_abertas(cfg):
    with conexao(cfg) as con:
        con.execute("UPDATE atendimento.vagas SET aberta = (id <> 1), fechada_em = CASE WHEN id <> 1 THEN NULL ELSE now() END")
        return con.execute("SELECT id, titulo FROM atendimento.vagas WHERE aberta ORDER BY id").fetchall()


@pytest.fixture
def ligado(cfg):
    return replace(cfg, responde=True)


def fran(cfg):
    with conexao(cfg) as con:
        return V.quem_atende(con)


def passo(cfg, s, mensagem, agora=QUINTA_14H, ia=None, numero=CANDIDATO, bsuid="BR.cand.1", nome="Gabriel Rodrigues"):
    R.gravar(cfg, aviso([mensagem], numero=numero, bsuid=bsuid, nome=nome))
    R.processar_pendentes(cfg, s, ia, agora=agora)
    with conexao(cfg) as con:   # um erro no evento DESFAZ o que o motor gravou: nenhum pode passar calado
        erros = con.execute("SELECT erro FROM atendimento.eventos_meta WHERE erro <> ''").fetchall()
    assert not erros, erros
    return s.ultima


def do_anuncio(wamid, corpo="Olá! Posso ter mais informações sobre isso?", anuncio=ANUNCIO):
    m = texto(wamid, corpo, numero=CANDIDATO)
    m["referral"] = {"source_type": "ad", "source_id": anuncio, "headline": "Vaga Comercial"}
    return m


def doc(wamid, nome="Curriculo - Gabriel.pdf", mime="application/pdf", numero=CANDIDATO):
    return {"from": numero, "id": wamid, "timestamp": "1760040000", "type": "document",
            "document": {"id": "mid-%s" % wamid, "mime_type": mime, "filename": nome}}


def foto(wamid, numero=CANDIDATO):
    return {"from": numero, "id": wamid, "timestamp": "1760040000", "type": "image",
            "image": {"id": "mid-%s" % wamid, "mime_type": "image/jpeg"}}


def conversa(cfg):
    with conexao(cfg) as con:
        return con.execute("SELECT * FROM atendimento.conversas ORDER BY id DESC LIMIT 1").fetchone()


def candidaturas(cfg):
    with conexao(cfg) as con:
        return con.execute("SELECT * FROM atendimento.candidaturas ORDER BY id").fetchall()


# ── a entrada ───────────────────────────────────────────────────────────────

def test_quem_vem_do_anuncio_cai_direto_na_vaga_sem_menu(ligado):
    s = SaidaFalsa()
    tipo, para, corpo, opcoes = passo(ligado, s, do_anuncio("w1"))
    assert tipo == "botoes" and para == CANDIDATO
    assert corpo.startswith("Olá, Gabriel!") and "*Vaga Comercial*" in corpo
    assert "• Morar em Maravilha (SC) ou cidade vizinha" in corpo and "Mande aqui o seu *currículo em PDF*." in corpo
    assert corpo.endswith("a decisão é sempre de uma pessoa da equipe.") and "Você atende" not in corpo
    assert [o[1] for o in opcoes] == ["Era outro assunto"]   # sem a autoavaliacao (029, dono 22/10)
    assert len(s.enviadas) == 1                       # nada de boas-vindas nem menu antes
    c = conversa(ligado)
    assert c["trabalhe"] and c["vaga_id"]


def test_anuncio_de_vaga_fechada_cai_no_menu_de_sempre(ligado):
    with conexao(ligado) as con:
        con.execute("UPDATE atendimento.vagas SET aberta = false")
    s = SaidaFalsa()
    tipo, *_ = passo(ligado, s, do_anuncio("w1"))
    assert tipo == "lista"                            # o menu principal
    assert not conversa(ligado)["trabalhe"]


def test_o_no_trabalhe_conosco_do_menu_pergunta_se_e_a_vaga_ou_outras_areas(ligado):
    s = SaidaFalsa()
    passo(ligado, s, texto("w1", "oi", numero=CANDIDATO))
    tipo, _, corpo, opcoes = passo(ligado, s, toque("w2", "menu:trabalhe", lista=True, numero=CANDIDATO))
    assert tipo == "botoes" and corpo.startswith("Olá, Gabriel! Obrigado pelo interesse em trabalhar")
    assert "temos aberta a *Vaga Comercial*" in corpo and "O anúncio pede" not in corpo
    assert [o[1] for o in opcoes] == ["Vaga Comercial", "Outras áreas", "Era outro assunto"]
    tipo, _, corpo, _ = passo(ligado, s, toque("w3", V.ESTA, numero=CANDIDATO))
    assert tipo == "botoes" and "O anúncio pede" in corpo and "*currículo em PDF*" in corpo
    passo(ligado, s, doc("w4"))
    assert candidaturas(ligado)[0]["vaga_id"]


def test_outras_areas_vai_ao_banco_sem_triagem(ligado):
    s = SaidaFalsa()
    passo(ligado, s, texto("w1", "oi", numero=CANDIDATO))
    passo(ligado, s, toque("w2", "menu:trabalhe", lista=True, numero=CANDIDATO))
    tipo, _, corpo, _ = passo(ligado, s, toque("w3", V.OUTRAS, numero=CANDIDATO))
    assert tipo == "texto" and corpo.startswith("Mande aqui o seu *currículo em PDF*: ele fica guardado")
    passo(ligado, s, doc("w4"))
    c = candidaturas(ligado)
    assert len(c) == 1 and c[0]["vaga_id"] is None
    ia = IAFalsa()
    ia.triagem = TRIAGEM
    _rodar_minuto(ligado, s, ia)
    m = s.modelos[-1]
    assert m["corpo"][0] == "Banco de currículos" and m["corpo"][3] == "Sem pré-triagem (banco de currículos, sem vaga)"


def test_pelo_menu_quem_escreve_sem_escolher_ve_a_pergunta_de_novo(ligado):
    s = SaidaFalsa()
    passo(ligado, s, texto("w1", "oi", numero=CANDIDATO))
    passo(ligado, s, toque("w2", "menu:trabalhe", lista=True, numero=CANDIDATO))
    tipo, _, corpo, _ = passo(ligado, s, texto("w3", "tem vaga de motorista?", numero=CANDIDATO), ia=IAFalsa(resposta=None))
    assert tipo == "botoes" and "O seu currículo é para ela ou para outras áreas?" in corpo


def test_sem_vaga_aberta_o_no_pede_o_pdf_para_as_proximas(ligado):
    with conexao(ligado) as con:
        con.execute("UPDATE atendimento.vagas SET aberta = false")
    s = SaidaFalsa()
    passo(ligado, s, texto("w1", "oi", numero=CANDIDATO))
    tipo, _, corpo, _ = passo(ligado, s, toque("w2", "menu:trabalhe", lista=True, numero=CANDIDATO))
    assert tipo == "texto" and corpo.startswith("No momento não temos vaga aberta")
    passo(ligado, s, doc("w3"))
    c = candidaturas(ligado)
    assert len(c) == 1 and c[0]["vaga_id"] is None


# ── a conversa (as tres telas da maquete) ───────────────────────────────────

def test_tela_1_manda_o_pdf(ligado):
    s = SaidaFalsa()
    passo(ligado, s, do_anuncio("w1"))
    _, _, corpo, _ = passo(ligado, s, doc("w2"))
    assert corpo.startswith("Recebemos o seu currículo ✅") and "pré-triagem" in corpo
    c = candidaturas(ligado)[0]
    assert bytes(c["pdf"]) == b"MIDIA:mid-w2" and c["declarou"] is None and c["pdf_nome"] == "Curriculo - Gabriel.pdf"
    assert c["apagar_em"] - c["recebida_em"] == timedelta(days=365)
    assert conversa(ligado)["situacao"] == "curriculo_recebido"


@pytest.mark.parametrize("botao,comeca,declarou", [(V.TODOS, "Ótimo!", "todos"), (V.NEM_TODOS, "Grato!", "nem_todos"),
                                                   (V.MANDAR, "Grato!", None)])
def test_os_botoes_da_pergunta_antiga_ainda_pedem_o_pdf(ligado, botao, comeca, declarou):
    """A mensagem de antes da 029 pode estar na tela de alguem: o toque nela ainda serve."""
    s = SaidaFalsa()
    passo(ligado, s, do_anuncio("w1"))
    tipo, _, corpo, _ = passo(ligado, s, toque("w2", botao, numero=CANDIDATO))
    assert tipo == "texto" and corpo.startswith(comeca + " Mande aqui o seu *currículo em PDF*.")
    passo(ligado, s, doc("w3"))
    assert candidaturas(ligado)[0]["declarou"] == declarou


def test_encerrar_da_mensagem_antiga_termina_sem_curriculo(ligado):
    s = SaidaFalsa()
    passo(ligado, s, do_anuncio("w1"))
    passo(ligado, s, toque("w3", V.ENCERRAR, numero=CANDIDATO))
    assert conversa(ligado)["situacao"] == "sem_curriculo"


def test_tela_3_escreve_em_vez_de_mandar_e_leva_um_lembrete_so(ligado):
    s = SaidaFalsa()
    ia = IAFalsa(resposta="apresentacao")
    passo(ligado, s, do_anuncio("w1"), ia=ia)
    _, _, corpo, _ = passo(ligado, s, texto("w3", "Sou agrônomo formado em 2019", numero=CANDIDATO), ia=ia)
    assert corpo.startswith("Anotei 👍")
    n = len(s.enviadas)
    passo(ligado, s, texto("w4", "trabalhei 3 anos em revenda", numero=CANDIDATO), ia=ia)
    assert len(s.enviadas) == n                       # um lembrete so
    passo(ligado, s, doc("w5"), ia=ia)
    assert "agrônomo formado em 2019" in candidaturas(ligado)[0]["texto"]   # o texto vai junto


def test_word_nao_serve(ligado):
    s = SaidaFalsa()
    passo(ligado, s, do_anuncio("w1"))
    tipo, _, corpo, _ = passo(ligado, s, doc("w3", "curriculo.docx", "application/msword"))
    assert tipo == "texto" and corpo == "Precisamos do seu currículo em PDF ou em foto. Mande aqui mesmo."
    assert not candidaturas(ligado)


def test_a_foto_entra_como_curriculo_sem_triagem(ligado):
    """#1520 (D5, dono 13/11/2026): revoga a decisao 7 do #1098 para a foto."""
    s = SaidaFalsa()
    passo(ligado, s, do_anuncio("w1"))
    _, _, corpo, _ = passo(ligado, s, foto("w3"))
    assert corpo.startswith("Recebemos o seu currículo ✅")
    c = candidaturas(ligado)
    assert len(c) == 1 and c[0]["tipo_arquivo"] == "imagem" and c[0]["triagem_erro"] == V.SEM_TRIAGEM_FOTO
    ia = IAFalsa()
    ia.triagem = TRIAGEM
    _rodar_minuto(ligado, s, ia)
    assert not getattr(ia, "triados", [])                 # a foto nao vai a pre-triagem
    assert conversa(ligado)["situacao"] == "curriculo_recebido"


def test_o_pdf_repetido_pela_meta_nao_vira_dois(ligado):
    s = SaidaFalsa()
    passo(ligado, s, do_anuncio("w1"))
    passo(ligado, s, doc("w2"))
    with conexao(ligado) as con:   # a Meta reenvia o mesmo aviso com outra chave de evento
        con.execute("UPDATE atendimento.conversas SET situacao = 'em_curso'")
    R.gravar(ligado, aviso([dict(doc("w2"))], numero=CANDIDATO, bsuid="BR.cand.1"))
    R.processar_pendentes(ligado, s, None, agora=QUINTA_14H)
    assert len(candidaturas(ligado)) == 1


# ── as respostas fixas (a IA so escolhe a chave) ─────────────────────────────

@pytest.mark.parametrize("chave,comeca", [
    ("regiao", "A vaga é para quem mora em Maravilha (SC)"),
    ("salario", "Oferecemos salário atrativo, plano de saúde Unimed"),
    ("retorno", "Estamos fazendo a pré-triagem"),
    ("sem_pdf", "Precisamos do seu currículo em PDF"),
    ("recebemos", "Ainda não chegou nenhum currículo seu"),
])
def test_cada_resposta_fixa(ligado, chave, comeca):
    s = SaidaFalsa()
    ia = IAFalsa(resposta=chave)
    passo(ligado, s, do_anuncio("w1"), ia=ia)
    _, _, corpo, _ = passo(ligado, s, texto("w2", "qualquer pergunta", numero=CANDIDATO), ia=ia)
    assert corpo.startswith(comeca)
    assert ia.opcoes[-1] == ["regiao", "recebemos", "apresentacao", "sem_pdf", "salario", "retorno",
                             "pessoa", "outro_assunto"]


def test_falar_com_uma_pessoa_manda_o_cartao_da_fran(ligado):
    s = SaidaFalsa()
    ia = IAFalsa(resposta="pessoa")
    passo(ligado, s, do_anuncio("w1"), ia=ia)
    passo(ligado, s, texto("w2", "quero falar com alguém", numero=CANDIDATO), ia=ia)
    (t1, _, corpo, _), (t2, _, nome, _) = s.enviadas[-2:]
    assert t1 == "texto" and corpo.startswith("Pode falar com a Fran") and t2 == "contato" and nome == "Fran"


@pytest.mark.parametrize("resposta", ["outro_assunto", None])
def test_outro_assunto_vai_ao_menu_e_fora_da_lista_repergunta(ligado, resposta):
    s = SaidaFalsa()
    ia = IAFalsa(resposta=resposta)
    passo(ligado, s, do_anuncio("w1"), ia=ia)
    tipo, _, corpo, _ = passo(ligado, s, texto("w2", "quero comprar semente de aveia", numero=CANDIDATO), ia=ia)
    if resposta == "outro_assunto":
        assert tipo == "lista" and not conversa(ligado)["trabalhe"]
    else:
        assert tipo == "texto" and corpo.startswith("Precisamos do seu currículo em PDF")   # curto, sem os requisitos


def test_era_outro_assunto_vai_ao_menu_principal(ligado):
    s = SaidaFalsa()
    passo(ligado, s, do_anuncio("w1"))
    tipo, *_ = passo(ligado, s, toque("w2", V.OUTRO, numero=CANDIDATO))
    assert tipo == "lista" and not conversa(ligado)["trabalhe"]


def test_quem_volta_em_30_dias_pergunta_e_ouve_que_recebemos(ligado):
    s = SaidaFalsa()
    passo(ligado, s, do_anuncio("w1"))
    passo(ligado, s, doc("w2"))
    ia = IAFalsa(resposta="recebemos")
    _, _, corpo, _ = passo(ligado, s, texto("w3", "vocês receberam meu currículo?", numero=CANDIDATO),
                           agora=QUINTA_14H + timedelta(days=3), ia=ia)
    assert corpo.startswith("Recebemos, sim ✅ (em 08/10)")
    assert conversa(ligado)["trabalhe"]


# ── a parada: nunca "parou no meio" ─────────────────────────────────────────

def test_conversa_de_vaga_parada_termina_sem_curriculo_e_nao_e_retomada(ligado):
    s = SaidaFalsa()
    passo(ligado, s, do_anuncio("w1"))
    with conexao(ligado) as con:
        R.motor.marcar_paradas(con, QUINTA_14H + timedelta(hours=1))
        assert R.motor.retomar_paradas(con, s, IAFalsa(resposta="trabalhe"), QUINTA_14H + timedelta(hours=1)) == 0
    assert conversa(ligado)["situacao"] == "sem_curriculo"


def test_pdf_fora_da_conversa_de_vaga_segue_o_caminho_de_hoje(ligado):
    s = SaidaFalsa()
    tipo, _, corpo, _ = passo(ligado, s, doc("w1"))
    assert tipo == "texto" and "não consigo abrir arquivo" in corpo
    assert not candidaturas(ligado)


# ── a Fran ───────────────────────────────────────────────────────────────────

def _um_curriculo(cfg, s):
    passo(cfg, s, do_anuncio("w1"))
    passo(cfg, s, doc("w3"))


def _rodar_minuto(cfg, s, ia, agora=QUINTA_14H + timedelta(minutes=1)):
    with conexao(cfg) as con:
        return V.mandar_a_fran(con, s, ia, "segredo", agora)


def test_fora_da_janela_vai_o_modelo_com_o_pdf_e_a_triagem(ligado):
    s = SaidaFalsa()
    _um_curriculo(ligado, s)
    ia = IAFalsa()
    ia.triagem = TRIAGEM
    assert _rodar_minuto(ligado, s, ia) == 1
    m = s.modelos[-1]
    assert m["nome"] == "curriculo_para_fran" and m["para"] == fran(ligado)["whatsapp"]
    assert m["documento"] == (b"MIDIA:mid-w3", "Curriculo - Gabriel.pdf")
    assert m["corpo"][0] == "Vaga Comercial" and m["corpo"][1] == "Gabriel Rodrigues (49 9 8888-7777)"
    assert m["corpo"][2] == "não foi perguntado"     # o modelo aprovado na Meta ainda tem a linha
    assert m["corpo"][3] == "Formação em Agronomia, com pós-graduação: consta (Agronomia UFSC)"
    assert m["corpo"][4] == "Ao menos 2 anos de experiência com sementes: não consta no currículo"
    assert m["corpo"][6] == "Morar em Maravilha (SC) ou cidade vizinha: não (Cascavel, PR)"
    assert all("\n" not in v for v in m["corpo"]) and len(m["corpo"]) == 8
    c = candidaturas(ligado)[0]
    assert m["botoes"] == ["vaga:certa:%d" % c["id"], "vaga:errada:%d" % c["id"]]
    assert m["url"] == V.codigo_candidato("segredo", c["id"])
    assert _rodar_minuto(ligado, s, ia) == 0          # uma mensagem por curriculo


def test_dentro_da_janela_da_fran_vai_o_pdf_com_os_botoes(ligado):
    s = SaidaFalsa()
    numero_fran = fran(ligado)["whatsapp"]
    R.gravar(ligado, aviso([texto("f1", "bom dia", numero=numero_fran)], numero=numero_fran, bsuid="BR.fran"))
    with conexao(ligado) as con:
        # #1237: a janela conta da hora da MENSAGEM; o ajudante carimba um timestamp de um ano atras
        con.execute("""UPDATE atendimento.eventos_meta SET processado_em = now(), recebido_em = %s,
                              corpo = jsonb_set(corpo, '{msg,timestamp}', to_jsonb(%s::text))""",
                    (QUINTA_14H, str(int(QUINTA_14H.timestamp()))))
    _um_curriculo(ligado, s)
    ia = IAFalsa()
    ia.triagem = TRIAGEM
    _rodar_minuto(ligado, s, ia)
    tipo, para, legenda, opcoes = s.enviadas[-1]
    assert tipo == "documento" and legenda.startswith("Novo currículo · Vaga Comercial")
    assert "Pré-triagem (IA):\nFormação em Agronomia" in legenda
    assert "Disse nos botões" not in legenda           # na mensagem comum a linha sai (029)
    assert [o[1] for o in opcoes] == ["Triagem certa", "Triagem errada", "Conversar"]


@pytest.mark.parametrize("como,diz", [("desligada", "pré-triagem desligada"), ("ia_fora", "a IA não respondeu")])
def test_sem_triagem_o_curriculo_vai_igual_dizendo_isso(ligado, como, diz):
    s = SaidaFalsa()
    _um_curriculo(ligado, s)
    if como == "desligada":
        with conexao(ligado) as con:
            con.execute("UPDATE atendimento.vagas SET triagem_ligada = false")
    _rodar_minuto(ligado, s, IAFalsa(falha=True) if como == "ia_fora" else IAFalsa())
    assert s.modelos[-1]["corpo"][3] == "Sem pré-triagem (%s)" % diz


def test_modelo_recusado_espera_uma_hora_para_tentar_de_novo(ligado):
    s = SaidaFalsa()
    _um_curriculo(ligado, s)
    s.modelo_falha = "132001 Template name does not exist"
    assert _rodar_minuto(ligado, s, IAFalsa()) == 0
    assert "132001" in candidaturas(ligado)[0]["fran_erro"]
    s.modelo_falha = None
    assert _rodar_minuto(ligado, s, IAFalsa(), QUINTA_14H + timedelta(minutes=30)) == 0
    assert _rodar_minuto(ligado, s, IAFalsa(), QUINTA_14H + timedelta(minutes=62)) == 1


def test_conversar_com_o_candidato_pelo_link_assinado(ligado):
    s = SaidaFalsa()
    _um_curriculo(ligado, s)
    cid = candidaturas(ligado)[0]["id"]
    with conexao(ligado) as con:
        assert envio_mod.falar(con, "segredo", V.codigo_candidato("segredo", cid), QUINTA_14H) == CANDIDATO
        assert envio_mod.falar(con, "segredo", "v%d-0000000000000000" % cid, QUINTA_14H) is None


def test_triagem_errada_pede_uma_linha_e_o_texto_nao_vira_frase_de_foto(ligado):
    s = SaidaFalsa()
    _um_curriculo(ligado, s)
    _rodar_minuto(ligado, s, IAFalsa())
    cid = candidaturas(ligado)[0]["id"]
    numero_fran = fran(ligado)["whatsapp"]
    _, _, corpo, _ = passo(ligado, s, toque("f1", "vaga:errada:%d" % cid, numero=numero_fran),
                           numero=numero_fran, bsuid="BR.fran", nome="Fran")
    assert corpo.startswith("O que ela errou?")
    _, _, corpo, _ = passo(ligado, s, texto("f2", "Ele trabalhou com semente, página 2", numero=numero_fran),
                           numero=numero_fran, bsuid="BR.fran", nome="Fran")
    assert corpo == "Anotado, obrigado."
    c = candidaturas(ligado)[0]
    assert c["feedback"] == "errada" and c["feedback_texto"] == "Ele trabalhou com semente, página 2"
    with conexao(ligado) as con:
        assert not con.execute("SELECT 1 FROM atendimento.campo_frases").fetchone()


def test_triagem_certa_e_de_outro_numero_nao_vale(ligado):
    s = SaidaFalsa()
    _um_curriculo(ligado, s)
    _rodar_minuto(ligado, s, IAFalsa())
    cid = candidaturas(ligado)[0]["id"]
    passo(ligado, s, toque("x1", "vaga:certa:%d" % cid))   # o candidato nao marca a propria triagem
    assert candidaturas(ligado)[0]["feedback"] is None
    numero_fran = fran(ligado)["whatsapp"]
    passo(ligado, s, toque("f1", "vaga:certa:%d" % cid, numero=numero_fran), numero=numero_fran, bsuid="BR.fran")
    assert candidaturas(ligado)[0]["feedback"] == "certa"


# ── os doze meses ────────────────────────────────────────────────────────────

def test_doze_meses_apaga_o_pdf_e_quem_e_e_guarda_o_retorno(ligado):
    s = SaidaFalsa()
    _um_curriculo(ligado, s)
    with conexao(ligado) as con:
        con.execute("UPDATE atendimento.candidaturas SET feedback = 'certa'")
        assert V.limpar(con, QUINTA_14H + timedelta(days=364)) == 0
        assert V.limpar(con, QUINTA_14H + timedelta(days=366)) == 1
    c = candidaturas(ligado)[0]
    assert c["pdf"] is None and c["wa_id"] is None and c["nome_perfil"] == "" and c["texto"] == ""
    assert c["feedback"] == "certa" and c["vaga_id"] and c["apagada_em"]


# ── a volta da 025 ───────────────────────────────────────────────────────────

def test_a_volta_da_025_devolve_o_no_a_fran_e_guarda_os_curriculos(ligado):
    from pathlib import Path
    s = SaidaFalsa()
    _um_curriculo(ligado, s)
    volta = (Path(__file__).resolve().parents[1] / "backend" / "migracoes" / "025_trabalhe_conosco_VOLTA.sql")
    with conexao(ligado) as con:
        # a 032 (#1090) mexe no mesmo CHECK de acao do menu, e a 033 (#1142) e a 039 (#1188) no de uso
        # do modelo: as voltas vao na ordem inversa das idas
        for anterior in ("080_material_personalizado_VOLTA.sql", "076_boletim_quero_saber_mais_VOLTA.sql", "071_termo_reprovacao_VOLTA.sql", "068_arquivo_volta_VOLTA.sql", "067_olivia_conduz_vaga_VOLTA.sql", "065_olivia_fala_VOLTA.sql", "063_aviso_painel_VOLTA.sql", "060_aviso_integracao_VOLTA.sql", "049_aviso_auditoria_estoque_VOLTA.sql", "045_informativo_so_ola_VOLTA.sql", "044_informativo_sem_link_VOLTA.sql",
                         "043_informativo_ao_comprador_VOLTA.sql",
                         "039_porteiro_dos_avisos_VOLTA.sql", "033_fila_por_numero_e_resumo_VOLTA.sql",
                         "032_clientes_do_dia_VOLTA.sql"):
            con.execute((volta.parent / anterior).read_text(encoding="utf-8")
                        .replace("BEGIN;", "").replace("COMMIT;", ""))
        con.execute(volta.read_text(encoding="utf-8").replace("BEGIN;", "").replace("COMMIT;", ""))
        assert con.execute("SELECT acao FROM atendimento.menu WHERE chave = 'trabalhe'").fetchone()["acao"] == "destino"
        assert con.execute("SELECT count(*) AS n FROM atendimento.candidaturas").fetchone()["n"] == 1
        assert con.execute("SELECT situacao FROM atendimento.conversas ORDER BY id DESC LIMIT 1").fetchone()["situacao"] == "encerrada"
    s2 = s   # a mesma saida: os wamids falsos nao se repetem
    passo(ligado, s2, texto("w9", "oi", numero="5549977776666"), bsuid="BR.outro")
    passo(ligado, s2, toque("w10", "menu:trabalhe", lista=True, numero="5549977776666"), bsuid="BR.outro")
    assert s2.ultima[0] == "contato" and s2.ultima[2] == "Fran"   # como era antes


def test_a_mensagem_da_fran_cabe_no_teto_da_meta_mesmo_com_triagem_longa(ligado):
    """22/10/2026: o 2o curriculo real foi recusado pela Meta (131009, corpo acima de 1024)."""
    s = SaidaFalsa()
    _um_curriculo(ligado, s)
    with conexao(ligado) as con:
        con.execute("UPDATE atendimento.candidaturas SET texto = %s", ("Sou agrônomo e trabalhei muito " * 40,))
    ia = IAFalsa()
    longa = "Graduação em Agronomia (2002-2006), Centro Universitário Integrado; pós-graduação lato sensu em Proteção de Plantas (200"
    ia.triagem = {"requisitos": [{"situacao": "consta", "fonte": longa}] * 4, "resumo": "perfil " * 100, "legivel": True}
    _rodar_minuto(ligado, s, ia)
    m = s.modelos[-1]
    with conexao(ligado) as con:
        corpo = V.corpo_do_modelo(con, m["corpo"])
    assert len(corpo) <= 1024 and all("\n" not in v for v in m["corpo"])
    assert m["corpo"][3].endswith("…)") and "(200…" not in m["corpo"][3]


def test_a_fran_recebe_so_o_que_o_candidato_escreveu(ligado):
    """22/10/2026: o 1o curriculo real foi com a frase do anuncio e os nomes dos botoes em "Escreveu"."""
    s = SaidaFalsa()
    ia = IAFalsa(resposta="apresentacao")
    passo(ligado, s, do_anuncio("w1"), ia=ia)
    passo(ligado, s, toque("w2", V.NEM_TODOS, "Não atendo todos", numero=CANDIDATO), ia=ia)
    passo(ligado, s, texto("w3", "Sou técnico agrícola", numero=CANDIDATO), ia=ia)
    passo(ligado, s, toque("w4", V.MANDAR, "Mandar currículo", numero=CANDIDATO), ia=ia)
    passo(ligado, s, doc("w5"), ia=ia)
    assert candidaturas(ligado)[0]["texto"] == "Sou técnico agrícola"


def test_a_volta_da_029_devolve_a_pergunta(ligado):
    from pathlib import Path
    volta = Path(__file__).resolve().parents[1] / "backend" / "migracoes" / "029_vaga_sem_autoavaliacao_VOLTA.sql"
    with conexao(ligado) as con:
        con.execute(volta.read_text(encoding="utf-8").replace("BEGIN;", "").replace("COMMIT;", ""))
        r = con.execute("SELECT texto FROM atendimento.respostas_da_vaga WHERE chave = 'abertura'").fetchone()
        assert r["texto"].endswith("Você atende a esses requisitos?")
        assert not con.execute("""SELECT 1 FROM atendimento.respostas_da_vaga
                                   WHERE chave IN ('pergunta_menu', 'pedir_pdf_banco')""").fetchone()


# ── #1474: mais de uma vaga aberta -- a lista das vagas no menu ──────────────

def test_com_duas_vagas_abertas_o_menu_mostra_a_lista_e_a_escolhida_abre_com_os_requisitos_dela(ligado):
    abertas = duas_abertas(ligado)
    assert [v["titulo"] for v in abertas] == ["Vaga Auxiliar de produção", "Vaga Operador de empilhadeira"]
    s = SaidaFalsa()
    passo(ligado, s, texto("w1", "oi", numero=CANDIDATO))
    tipo, _, corpo, opcoes = passo(ligado, s, toque("w2", "menu:trabalhe", lista=True, numero=CANDIDATO))
    assert tipo == "lista" and corpo.startswith("Olá, Gabriel! Obrigado pelo interesse em trabalhar")
    assert "mais de uma vaga aberta" in corpo
    assert [o[1] for o in opcoes] == ["Auxiliar de produção", "Operador de empilhadeira", "Outras áreas", "Era outro assunto"]
    assert opcoes[1][0] == "%s%d" % (V.ESCOLHER, abertas[1]["id"])
    assert conversa(ligado)["trabalhe"] and conversa(ligado)["vaga_id"] is None
    tipo, _, corpo, opcoes = passo(ligado, s, toque("w3", opcoes[1][0], lista=True, numero=CANDIDATO))
    assert tipo == "botoes" and "*Vaga Operador de empilhadeira*" in corpo
    assert "Curso de operador de empilhadeira (NR-11)" in corpo and "Não exige experiência" not in corpo
    assert "*currículo em PDF*" in corpo and [o[1] for o in opcoes] == ["Era outro assunto"]
    assert conversa(ligado)["vaga_id"] == abertas[1]["id"]
    passo(ligado, s, doc("w4"))
    assert candidaturas(ligado)[0]["vaga_id"] == abertas[1]["id"]


def test_com_duas_abertas_outras_areas_continua_sendo_o_banco(ligado):
    duas_abertas(ligado)
    s = SaidaFalsa()
    passo(ligado, s, texto("w1", "oi", numero=CANDIDATO))
    passo(ligado, s, toque("w2", "menu:trabalhe", lista=True, numero=CANDIDATO))
    tipo, _, corpo, _ = passo(ligado, s, toque("w3", V.OUTRAS, lista=True, numero=CANDIDATO))
    assert tipo == "texto" and corpo.startswith("Mande aqui o seu *currículo em PDF*: ele fica guardado")
    passo(ligado, s, doc("w4"))
    assert candidaturas(ligado)[0]["vaga_id"] is None


def test_vaga_escolhida_que_fechou_no_meio_tempo_volta_a_lista(ligado):
    abertas = duas_abertas(ligado)
    s = SaidaFalsa()
    passo(ligado, s, texto("w1", "oi", numero=CANDIDATO))
    passo(ligado, s, toque("w2", "menu:trabalhe", lista=True, numero=CANDIDATO))
    with conexao(ligado) as con:
        con.execute("UPDATE atendimento.vagas SET aberta = false, fechada_em = now() WHERE id = %s", (abertas[1]["id"],))
    tipo, _, corpo, opcoes = passo(ligado, s, toque("w3", "%s%d" % (V.ESCOLHER, abertas[1]["id"]), lista=True, numero=CANDIDATO))
    # sobrou UMA aberta: a pergunta volta no jeito de uma vaga so (botoes)
    assert tipo == "botoes" and "temos aberta a *Vaga Auxiliar de produção*" in corpo
    # o botao da vaga e o titulo cortado em 20 (como sempre foi); os outros dois, iguais
    assert opcoes[0][1].startswith("Vaga Auxiliar de") and [o[1] for o in opcoes[1:]] == ["Outras áreas", "Era outro assunto"]


def test_com_uma_vaga_so_nada_muda_e_a_migracao_062_abre_as_duas(ligado):
    # a fixture devolve a Comercial como unica aberta; o teste de cima prova a lista. Aqui, o cadastro
    # que a 062 deixou: as duas vagas com os requisitos e a regiao ditos pelo dono (11 e 12/11/2026)
    with conexao(ligado) as con:
        vagas = {v["titulo"]: v for v in con.execute("SELECT * FROM atendimento.vagas ORDER BY id").fetchall()}
        r = con.execute("SELECT texto FROM atendimento.respostas_da_vaga WHERE chave = 'pergunta_menu_varias'").fetchone()
    assert vagas["Vaga Auxiliar de produção"]["requisitos"] == ["Não exige experiência"]
    assert vagas["Vaga Operador de empilhadeira"]["requisitos"] == ["Curso de operador de empilhadeira (NR-11)"]
    assert "Cunha Porã (SC)" in vagas["Vaga Operador de empilhadeira"]["regiao"]
    assert r and "Ver as vagas" in r["texto"]
    assert V._titulo_curto(vagas["Vaga Operador de empilhadeira"]) == "Operador de empilhadeira"


# ── #1522: quem volta por texto nao cai na primeira vaga aberta ──────────────

def _lista_sem_escolher_e_a_conversa_para(cfg, s):
    """Dia 1: toca Trabalhe conosco, recebe a lista das vagas e nao escolhe; a conversa para."""
    passo(cfg, s, texto("v1", "oi", numero=CANDIDATO))
    passo(cfg, s, toque("v2", "menu:trabalhe", lista=True, numero=CANDIDATO))
    with conexao(cfg) as con:
        R.motor.marcar_paradas(con, QUINTA_14H + timedelta(hours=1))
    assert conversa(cfg)["situacao"] == "sem_curriculo"


def test_1522_quem_volta_por_texto_com_duas_abertas_recebe_a_lista_e_nao_a_primeira_vaga(ligado):
    abertas = duas_abertas(ligado)
    s = SaidaFalsa()
    _lista_sem_escolher_e_a_conversa_para(ligado, s)
    depois = QUINTA_14H + timedelta(hours=2)
    # o caso de 16/11: a IA le "regiao"; a resposta sairia com a regiao da PRIMEIRA vaga do cadastro
    tipo, _, corpo, opcoes = passo(ligado, s, texto("v3", "Queria ve se tem so vaga pra empilhadeira", numero=CANDIDATO),
                                   agora=depois, ia=IAFalsa(resposta="regiao"))
    assert tipo == "lista" and "mais de uma vaga aberta" in corpo
    assert [o[1] for o in opcoes][:2] == ["Auxiliar de produção", "Operador de empilhadeira"]
    assert conversa(ligado)["trabalhe"] and conversa(ligado)["vaga_id"] is None
    # "Sim", sem escolher: a lista de novo, nunca a abertura da Auxiliar de producao
    tipo, _, corpo, _ = passo(ligado, s, texto("v4", "Sim", numero=CANDIDATO), agora=depois, ia=IAFalsa(resposta="nada"))
    assert tipo == "lista" and "Vaga Auxiliar de produção" not in corpo
    assert conversa(ligado)["vaga_id"] is None
    # a escolha dele e a que vale, ate a candidatura
    tipo, _, corpo, _ = passo(ligado, s, toque("v5", "%s%d" % (V.ESCOLHER, abertas[1]["id"]), lista=True, numero=CANDIDATO),
                              agora=depois)
    assert tipo == "botoes" and "*Vaga Operador de empilhadeira*" in corpo
    passo(ligado, s, doc("v6"), agora=depois)
    assert candidaturas(ligado)[0]["vaga_id"] == abertas[1]["id"]


def test_1522_quem_volta_e_ja_tinha_escolhido_continua_na_vaga_dele(ligado):
    abertas = duas_abertas(ligado)
    s = SaidaFalsa()
    passo(ligado, s, texto("v1", "oi", numero=CANDIDATO))
    passo(ligado, s, toque("v2", "menu:trabalhe", lista=True, numero=CANDIDATO))
    passo(ligado, s, toque("v3", "%s%d" % (V.ESCOLHER, abertas[1]["id"]), lista=True, numero=CANDIDATO))
    with conexao(ligado) as con:
        R.motor.marcar_paradas(con, QUINTA_14H + timedelta(hours=1))
    tipo, *_ = passo(ligado, s, texto("v4", "qual a cidade?", numero=CANDIDATO),
                     agora=QUINTA_14H + timedelta(hours=2), ia=IAFalsa(resposta="regiao"))
    assert tipo == "texto"                                  # a regiao da vaga DELE, sem lista
    assert conversa(ligado)["vaga_id"] == abertas[1]["id"]  # a segunda do cadastro, nao a primeira


def test_1522_a_vaga_unica_so_existe_com_uma_aberta(ligado):
    with conexao(ligado) as con:
        assert V._vaga_unica(con)["id"] == 1               # a fixture: so a Comercial aberta
    duas_abertas(ligado)
    with conexao(ligado) as con:
        assert V._vaga_unica(con) is None
        con.execute("UPDATE atendimento.vagas SET aberta = false")
        assert V._vaga_unica(con) is None
