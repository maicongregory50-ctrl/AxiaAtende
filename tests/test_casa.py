"""#2052: a OlivIA conversa com quem e da casa (o modo casa), e o arquivo de interno e identificado por codigo antes.
Spec: docs/specs/2026-11-30-olivia-conversa-com-quem-e-da-casa.md; plano, passos 4 a 9. Meta, IA e ERP falsos, banco
de teste. O que se prova:
- chave desligada: quem e da casa recebe o menu da casa, o "Anotado" e a logo, como hoje;
- ligada: o "menu"/"oi" vai a ela, sem menu; o texto solto vai a ela, sem "Anotado";
- as ferramentas fazem o ato de hoje (a frase da proxima foto, o menu do cliente, o destino do arquivo);
- a fala que diz ter feito sem ter feito e trocada (D14); valor de boleto nunca vai ao modelo (D13);
- API fora: o caminho de hoje;
- o PDF de interno vai ao transito com o nome, sem teto de quantidade, e o ERP recebe `encaminhado_por`;
  o que volta de la chega a ela com o nome e sem conteudo;
- o vigia conta a conversa com ato como terminada bem.
"""
import json
from dataclasses import replace
from datetime import timedelta
from itertools import count
from pathlib import Path

import pytest

from backend import boletos, casa, olivia
from backend import recepcionista as R
from backend.banco import conexao
from tests.avisos_meta import aviso, texto
from tests.saida_falsa import IAFalsa, SaidaFalsa
from tests.test_pendencias import AGORA

BENEDITO = "5549999190249"
_IDS = count(1)


@pytest.fixture
def base(cfg, tmp_path):
    """O recepcionista respondendo, a OlivIA falando, o canal de campo e o Benedito como destino (da casa)."""
    c = replace(cfg, responde=True, olivia_fala=True, campo_pasta=tmp_path / "campo",
                erp_segredo="segredo-de-teste", erp_agente="ATENDIMENTO")
    with conexao(c) as con:
        con.execute("INSERT INTO atendimento.destinos (nome, whatsapp, ativo) VALUES ('BENEDITO VASKEVICZ', %s, true)",
                    (BENEDITO,))
    boletos.PASTA = tmp_path / "boletos_transito"
    yield c
    boletos.PASTA = None


def _ajuste(cfg, chave, valor):
    with conexao(cfg) as con:
        con.execute("""INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, %s::jsonb)
                       ON CONFLICT (chave) DO UPDATE SET valor = excluded.valor""", (chave, valor))


@pytest.fixture
def ligada(base):
    _ajuste(base, casa.AJUSTE, "true")
    return base


def escrever(cfg, s, ia, corpo, agora=AGORA):
    w = "wamid.casa.%d" % next(_IDS)
    R.gravar(cfg, aviso([texto(w, corpo, numero=BENEDITO)], numero=BENEDITO, bsuid="BR." + BENEDITO, nome="Benedito"))
    R.processar_pendentes(cfg, s, ia, agora=agora)
    return w


def documento(cfg, s, ia, nome="boleto.pdf", mime="application/pdf", agora=AGORA):
    w = "wamid.casa.doc.%d" % next(_IDS)
    msg = {"from": BENEDITO, "id": w, "timestamp": str(int(agora.timestamp())), "type": "document",
           "document": {"id": "m-" + w, "mime_type": mime, "filename": nome}}
    R.gravar(cfg, aviso([msg], numero=BENEDITO, bsuid="BR." + BENEDITO, nome="Benedito"))
    R.processar_pendentes(cfg, s, ia, agora=agora)
    return w


def _nome(cfg):
    """O nome que o reconhecimento da casa da ao Benedito (o da agenda ou o do destino)."""
    from backend import internos
    with conexao(cfg) as con:
        return internos.quem_e(con, BENEDITO)["nome"]


def ler(cfg, sql, *args):
    with conexao(cfg) as con:
        return con.execute(sql, args).fetchall()


def textos(s):
    return [t for (k, _, t, _) in s.enviadas if k == "texto"]


def erros(cfg):
    return [r["erro"] for r in ler(cfg, "SELECT erro FROM atendimento.eventos_meta WHERE erro <> ''")]


# ── a chave ────────────────────────────────────────────────────────────────────────────────────

def test_chave_desligada_o_menu_da_casa_de_hoje(base):
    s, ia = SaidaFalsa(), IAFalsa()
    escrever(base, s, ia, "bom dia")
    assert not getattr(ia, "chamadas", [])
    assert any(r["resumo"] == "menu da casa" for r in ler(base, "SELECT resumo FROM atendimento.enviadas"))


def test_chave_exige_interno_ligado(base):
    _ajuste(base, casa.AJUSTE, "true")
    _ajuste(base, "interno.ligado", "false")
    with conexao(base) as con:
        assert not casa.ligado(con)


# ── os pontos de entrada ───────────────────────────────────────────────────────────────────────

def test_menu_vai_a_ela_sem_menu(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Oi, Benedito! Em que posso ajudar?"}]
    escrever(ligada, s, ia, "bom dia")
    assert not erros(ligada)
    assert textos(s) == ["Oi, Benedito! Em que posso ajudar?"]
    assert not any(r["resumo"] == "menu da casa" for r in ler(ligada, "SELECT resumo FROM atendimento.enviadas"))
    ch = ia.chamadas[0]
    assert "DA CASA" in ch["sistema"] and "Primeiro nome: Benedito" in ch["extra"]
    assert "ler_arquivo_recebido" not in ch["ferramentas"] and "ver_menu_do_cliente" in ch["ferramentas"]


AUSENCIA = "Agradecemos sua mensagem. Não estamos disponíveis no momento, mas responderemos assim que possível."


def _mandamos_algo(cfg, minutos=1):
    """Uma mensagem NOSSA ao Benedito (o banner do frete, com o 9, como o envio a grava)."""
    with conexao(cfg) as con:
        con.execute("""INSERT INTO atendimento.enviadas (wamid, para, tipo, resumo, enviada_em)
                       VALUES (%s, %s, 'imagem', 'logistica: banner FRT-2026-0678', %s)""",
                    ("wamid.banner.%d" % next(_IDS), BENEDITO, AGORA - timedelta(minutes=minutos)))


@pytest.mark.parametrize("chave_casa", ["true", "false"])
def test_a_ausencia_automatica_de_quem_e_da_casa_nao_e_respondida(base, chave_casa):
    """08/12/2026: o banner do frete chegou ao Benedito, o WhatsApp dele respondeu sozinho, e a OlivIA respondeu a
    maquina (a conversa da manha estava aberta). Com o modo casa ligado ou desligado: silencio, e nada segue."""
    _ajuste(base, casa.AJUSTE, chave_casa)
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Oi, Benedito! Em que posso ajudar?"}, {"texto": "Não devia sair."}]
    if chave_casa == "true":
        escrever(base, s, ia, "oi")                      # a conversa da manha, que fica aberta
    _mandamos_algo(base)
    n, chamadas = len(s.enviadas), len(getattr(ia, "chamadas", []))
    escrever(base, s, ia, AUSENCIA, agora=AGORA + timedelta(seconds=10))
    assert not erros(base)
    assert len(s.enviadas) == n and len(getattr(ia, "chamadas", [])) == chamadas


def test_a_frase_de_ausencia_sem_nada_nosso_nas_24h_segue_o_caminho_de_sempre(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Oi, Benedito! Em que posso ajudar?"}]
    escrever(ligada, s, ia, AUSENCIA)
    assert textos(s) == ["Oi, Benedito! Em que posso ajudar?"]


def test_texto_solto_vai_a_ela_e_nao_ao_anotado(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "É sobre a foto que você vai mandar?"}]
    escrever(ligada, s, ia, "silo 3 secando bem")
    assert textos(s) == ["É sobre a foto que você vai mandar?"]
    assert not ler(ligada, "SELECT 1 FROM atendimento.campo_frases")


def test_api_fora_cai_no_caminho_de_hoje(ligada):
    s = SaidaFalsa()
    escrever(ligada, s, IAFalsa(falha=True), "bom dia")
    assert any(r["resumo"] == "menu da casa" for r in ler(ligada, "SELECT resumo FROM atendimento.enviadas"))


# ── as ferramentas e a trava ───────────────────────────────────────────────────────────────────

def test_frase_da_proxima_foto_guarda_pelo_caminho_de_hoje(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Guardei como a frase da próxima foto.", "ferramentas": [("frase_da_proxima_foto", {})]},
                   {}]
    escrever(ligada, s, ia, "é sobre a próxima foto: silo 3 secando bem")
    assert [r["texto"] for r in ler(ligada, "SELECT texto FROM atendimento.campo_frases")] == [
        "é sobre a próxima foto: silo 3 secando bem"]
    assert textos(s) == ["Guardei como a frase da próxima foto."]   # a fala que vem junto espera o ato


def test_fala_sem_ato_e_trocada(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Anotei, já encaminhei para o financeiro."}]
    escrever(ligada, s, ia, "o fornecedor mandou o boleto por e-mail")
    assert textos(s) == [casa.NADA_FEITO]
    assert any(r["resumo"] == olivia.RECUSADA_PROMESSA for r in ler(ligada, "SELECT resumo FROM atendimento.enviadas"))


def test_ver_menu_do_cliente_manda_o_menu_de_hoje(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [("ver_menu_do_cliente", {})]}]
    escrever(ligada, s, ia, "quero falar com o comercial")
    assert any(r["resumo"] == "menu principal" for r in ler(ligada, "SELECT resumo FROM atendimento.enviadas"))
    assert ler(ligada, "SELECT 1 FROM atendimento.conversas WHERE ia_confirmou")


# ── o arquivo (D10, D12) ───────────────────────────────────────────────────────────────────────

def test_chave_desligada_o_pdf_da_casa_segue_para_a_logo(base):
    _ajuste(base, "boletos.receber", "true")
    s = SaidaFalsa()
    documento(base, s, IAFalsa())
    assert not ler(base, "SELECT 1 FROM atendimento.boletos_transito")
    assert ler(base, "SELECT 1 FROM atendimento.logos_de_cliente")


def test_pdf_da_casa_vai_ao_transito_com_o_nome_e_sem_teto(ligada):
    _ajuste(ligada, "boletos.receber", "true")
    s, ia = SaidaFalsa(), IAFalsa()
    for i in range(boletos.TETO_NUMERO_DIA + 1):
        documento(ligada, s, ia, nome="boleto%d.pdf" % i)
    linhas = ler(ligada, "SELECT da_casa, tipo FROM atendimento.boletos_transito")
    assert len(linhas) == boletos.TETO_NUMERO_DIA + 1
    assert {(r["da_casa"], r["tipo"]) for r in linhas} == {(_nome(ligada), "boleto")}
    assert textos(s).count(boletos.CONFERINDO) == boletos.TETO_NUMERO_DIA + 1
    assert not ler(ligada, "SELECT 1 FROM atendimento.logos_de_cliente")


def test_levar_manda_quem_encaminhou_e_a_confirmacao_diz_a_caixa(ligada):
    _ajuste(ligada, "boletos.receber", "true")
    s, ia = SaidaFalsa(), IAFalsa()
    documento(ligada, s, ia)
    vistos = []

    def enviar(cfg, token, numero, caminho, nome, encaminhado_por=None):
        vistos.append(encaminhado_por)
        return {"id": 1, "veredito": "boleto", "valor": "250.00", "vencimento": "2026-12-15"}
    boletos.levar(ligada, AGORA, enviar=enviar, token="t")
    assert vistos == [_nome(ligada)]
    with conexao(ligada) as con:
        boletos.mandar(con, s, AGORA)
    assert textos(s)[-1] == boletos.CONFIRMADO_CASA % " de R$ 250,00, com vencimento em 15/12/2026"
    assert not getattr(ia, "chamadas", [])   # valor e vencimento nao passam pelo modelo (D13)


def test_o_que_nao_e_boleto_volta_a_ela_com_o_nome(ligada):
    _ajuste(ligada, "boletos.receber", "true")
    s, ia = SaidaFalsa(), IAFalsa()
    documento(ligada, s, ia, nome="logo-cliente.pdf")
    boletos.levar(ligada, AGORA, enviar=lambda *a, **k: {"id": 2, "veredito": "descartado"}, token="t")
    ia.conversa = [{"texto": "Recebi o logo-cliente.pdf. Para que é esse arquivo?"}]
    with conexao(ligada) as con:
        boletos.mandar(con, s, AGORA)
    R.processar_pendentes(ligada, s, ia, agora=AGORA + timedelta(minutes=1))
    assert not erros(ligada)
    extra = ia.chamadas[-1]["extra"]
    assert "logo-cliente.pdf" in extra and "não reconheceu como boleto" in extra
    assert "destino_do_arquivo" in ia.chamadas[-1]["ferramentas"]
    assert textos(s)[-1] == "Recebi o logo-cliente.pdf. Para que é esse arquivo?"


def test_destino_logo_entrega_o_arquivo_a_logo_de_hoje(ligada, monkeypatch):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "É a logo de um cliente?"}]
    # boletos.receber desligada: o PDF nao vai ao ERP e chega direto a ela, so com o nome (spec, Impacto)
    documento(ligada, s, ia, nome="marca.pdf")
    assert not ler(ligada, "SELECT 1 FROM atendimento.logos_de_cliente")
    assert not ler(ligada, "SELECT 1 FROM atendimento.boletos_transito")
    assert "marca.pdf" in ia.chamadas[-1]["extra"]
    ia.conversa = [{"ferramentas": [("destino_do_arquivo", {"destino": "logo"})]}]
    escrever(ligada, s, ia, "é a logo do cliente", agora=AGORA + timedelta(minutes=1))
    assert not erros(ligada)
    assert ler(ligada, "SELECT 1 FROM atendimento.logos_de_cliente")


def test_destino_nenhum_diz_que_nao_guardou_e_o_arquivo_nao_espera_mais(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"texto": "Para que é esse arquivo?"}]
    documento(ligada, s, ia, nome="planilha.xlsx",
              mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    ia.conversa = [{"ferramentas": [("destino_do_arquivo", {"destino": "nenhum"})]}]
    escrever(ligada, s, ia, "não era nada, pode ignorar", agora=AGORA + timedelta(minutes=1))
    assert textos(s)[-1] == casa.NAO_GUARDEI
    ia.conversa = [{"texto": "Certo."}]
    escrever(ligada, s, ia, "obrigado", agora=AGORA + timedelta(minutes=2))
    assert "ARQUIVO QUE ESPERA DESTINO: nenhum." in ia.chamadas[-1]["extra"]


# ── o vigia (passo 9) ──────────────────────────────────────────────────────────────────────────

def test_vigia_conta_a_conversa_com_ato_como_bem(ligada):
    s, ia = SaidaFalsa(), IAFalsa()
    ia.conversa = [{"ferramentas": [("ver_menu_do_cliente", {})]}]
    escrever(ligada, s, ia, "quero falar com o comercial")
    with conexao(ligada) as con:
        n = olivia.fechar_dia(con, AGORA + timedelta(hours=2))
    assert n["bem"] == 1 and not n["sem_saida"]


def test_duvida_do_roteador_vai_a_ela_no_lugar_dos_botoes(ligada, monkeypatch):
    from backend import roteador
    _ajuste(ligada, "roteador.ligado", "true")
    dois = [roteador.Assunto("foto", 1, "Foto do silo", "silo 3"), roteador.Assunto("logo", 2, "Logo da Agro X", "")]
    monkeypatch.setattr(roteador, "assuntos_abertos", lambda con, wa, bs, agora: dois)
    s, ia = SaidaFalsa(), IAFalsa()
    ia.roteador = {"destino": "nenhum", "confianca": None, "sinal": "nenhum"}
    ia.conversa = [{"texto": "É sobre a foto do silo ou sobre a logo da Agro X?"}]
    escrever(ligada, s, ia, "ficou bom assim")
    assert not erros(ligada)
    assert textos(s) == ["É sobre a foto do silo ou sobre a logo da Agro X?"]
    assert not [x for x in s.enviadas if x[0] in ("botoes", "lista")]
    assert "1. Foto do silo" in ia.chamadas[0]["extra"] and "levar_ao_assunto" in ia.chamadas[0]["ferramentas"]


def test_instrucao_da_casa_nao_manda_se_apresentar(cfg):
    # dono, 30/11/2026, na prova: "OlivIA da Renascer para um atendimento interno, ficou estranho"
    with conexao(cfg) as con:
        texto = casa.instrucao(con)
    assert "NÃO se apresente" in texto and "Apresente-se" not in texto
