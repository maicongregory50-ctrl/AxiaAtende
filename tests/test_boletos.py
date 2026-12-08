"""#1952: o boleto que quem e de fora manda em PDF ao WhatsApp da empresa (passos 8 a 10 do plano). Meta e ERP
falsos, banco de teste. O que se prova:
- chave desligada (ou ausente): o PDF de fora segue o caminho de hoje, nada e baixado;
- da casa, nao-PDF: o caminho de hoje;
- os limites (D8) antes de baixar;
- os vereditos do ERP: boleto (confirmacao com valor e vencimento), nao e boleto (volta a corrente), recusa,
  antivirus fora (fica e tenta de novo; vence em 1 h);
- 10 minutos sem veredito: a mensagem volta a corrente, e a confirmacao sai quando o ERP responder (D7);
- a volta a corrente nao e tomada de novo pelo tratador;
- a regra 7b da OlivIA so com a chave ligada.
"""
import json
from dataclasses import replace
from datetime import timedelta
from itertools import count
from pathlib import Path

import pytest

from backend import boletos, erp, motor, olivia
from backend.banco import conexao
from backend.envio import Envio
from tests.test_pendencias import AGORA, saida

_IDS = count(1)
FORA = "554988776655"


@pytest.fixture
def lig(cfg, tmp_path):
    c = replace(cfg, erp_segredo="segredo-de-teste", erp_agente="ATENDIMENTO", porteiro=True, responde=True)
    with conexao(c) as con:
        con.execute("INSERT INTO atendimento.ajustes (chave, valor) VALUES ('boletos.receber', 'true'::jsonb)")
    boletos.PASTA = tmp_path / "boletos_transito"
    yield c
    boletos.PASTA = None


def pdf(cfg, s, nome="boleto.pdf", numero=FORA, mime="application/pdf", agora=AGORA, gravar_evento=True):
    wamid = "wamid.bol.%d" % next(_IDS)
    if gravar_evento:   # o aviso da Meta, de onde a volta a corrente relê a mensagem
        with conexao(cfg) as con:
            corpo = {"contacts": [{"wa_id": numero, "profile": {"name": "Oficina"}}],
                     "msg": {"from": numero, "id": wamid, "type": "document",
                             "document": {"id": "m-" + wamid, "mime_type": mime, "filename": nome}}}
            con.execute("""INSERT INTO atendimento.eventos_meta (chave_meta, tipo, bsuid, corpo, processado_em)
                           VALUES (%s, 'mensagem', %s, %s, now())""", (wamid, numero, json.dumps(corpo)))
    e = motor.Entrada(wamid=wamid, tipo="document", pessoa=motor.Pessoa(bsuid=numero, wa_id=numero, nome="Oficina"))
    e.documento = motor.Documento(id="m-" + wamid, mime=mime, nome_arquivo=nome)
    with conexao(cfg) as con:
        motor.tratar(con, s, None, e, agora, Envio(), None)
    return wamid


def transito(cfg):
    with conexao(cfg) as con:
        return [dict(r) for r in con.execute("SELECT * FROM atendimento.boletos_transito ORDER BY id").fetchall()]


def textos(s):
    return [t for (k, _, t, _) in s.enviadas if k == "texto"]


class ErpBoletos:
    def __init__(self, resposta=None, erro=None):
        self.resposta = resposta or {"id": 1, "veredito": "boleto", "valor": "250.00", "vencimento": "2026-12-15"}
        self.erro, self.enviados = erro, []

    def __call__(self, cfg, token, numero, caminho, nome):
        self.enviados.append((numero, nome, Path(caminho).read_bytes()))
        if self.erro:
            raise self.erro
        return self.resposta


def mandar(cfg, s, agora=AGORA):
    with conexao(cfg) as con:
        return boletos.mandar(con, s, agora)


def sinteticos(cfg):
    with conexao(cfg) as con:
        return [r["chave_meta"] for r in con.execute(
            "SELECT chave_meta FROM atendimento.eventos_meta WHERE chave_meta LIKE %s", ("%:boleto",)).fetchall()]


# ── a porta ────────────────────────────────────────────────────────────────────────────────────

def test_chave_ausente_nao_toma_o_pdf(cfg, tmp_path):
    c = replace(cfg, porteiro=True, responde=True)
    boletos.PASTA = tmp_path / "t"
    s = saida()
    pdf(c, s)
    assert transito(c) == [] and not getattr(s, "baixadas", [])
    assert boletos.CONFERINDO not in textos(s)
    boletos.PASTA = None


def test_chave_desligada_nao_toma_o_pdf(lig):
    with conexao(lig) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'false'::jsonb WHERE chave = 'boletos.receber'")
    s = saida()
    pdf(lig, s)
    assert transito(lig) == []


def test_pdf_de_fora_vai_ao_transito_e_ouve_conferindo(lig):
    s = saida()
    pdf(lig, s)
    t = transito(lig)
    assert len(t) == 1 and t[0]["estado"] == "baixado" and Path(t[0]["caminho"]).is_file() and t[0]["sha256"]
    assert textos(s) == [boletos.CONFERINDO]


def test_da_casa_segue_o_caminho_de_hoje(lig, monkeypatch):
    from backend import internos
    monkeypatch.setattr(internos, "quem_e", lambda con, wa: {"codigo": None, "papel": "equipe", "nome": "Fran"})
    pdf(lig, saida())
    assert transito(lig) == []


def test_nao_pdf_segue_o_caminho_de_hoje(lig):
    pdf(lig, saida(), nome="boleto.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    assert transito(lig) == []


def test_grande_recusa_sem_baixar(lig):
    s = saida()
    s.tamanhos = {}
    wamid = "wamid.bol.%d" % (next(_IDS) + 1000)
    s.tamanhos["m-" + wamid] = 11 * 1024 * 1024
    e = motor.Entrada(wamid=wamid, tipo="document", pessoa=motor.Pessoa(bsuid=FORA, wa_id=FORA, nome="X"))
    e.documento = motor.Documento(id="m-" + wamid, mime="application/pdf", nome_arquivo="grande.pdf")
    with conexao(lig) as con:
        motor.tratar(con, s, None, e, AGORA, Envio(), None)
    assert transito(lig) == [] and not getattr(s, "baixadas", [])
    assert textos(s) == [boletos.GRANDE % "grande.pdf"]


def test_teto_do_numero(lig):
    s = saida()
    for i in range(boletos.TETO_NUMERO_DIA):
        pdf(lig, s, nome="b%d.pdf" % i)
    pdf(lig, s, nome="sexto.pdf")
    assert len(transito(lig)) == boletos.TETO_NUMERO_DIA
    assert textos(s)[-1] == boletos.TETO_DO_NUMERO % "sexto.pdf"


def test_meta_nao_entregou(lig):
    s = saida()
    s.baixar_falha = True
    pdf(lig, s)
    assert transito(lig) == [] and textos(s) == [boletos.NAO_BAIXOU % "boleto.pdf"]


# ── os vereditos ───────────────────────────────────────────────────────────────────────────────

def test_boleto_confirma_com_valor_e_vencimento(lig):
    pdf(lig, saida())
    e = ErpBoletos()
    boletos.levar(lig, AGORA, enviar=e, token="t")
    t = transito(lig)[0]
    assert t["estado"] == "boleto" and t["caminho"] is None and t["levado_em"]
    assert e.enviados[0][0] == "5549988776655"          # com o nove
    s = saida()
    mandar(lig, s)
    assert textos(s) == ["Recebi o boleto de R$ 250,00, com vencimento em 15/12/2026. Obrigado!"]
    mandar(lig, s)
    assert len(textos(s)) == 1                           # uma vez so
    assert sinteticos(lig) == []                         # boleto nao volta a OlivIA


def test_nao_e_boleto_volta_a_corrente_e_nao_e_tomado_de_novo(lig):
    wamid = pdf(lig, saida())
    boletos.levar(lig, AGORA, enviar=ErpBoletos({"id": 2, "veredito": "descartado", "valor": None,
                                                  "vencimento": None}), token="t")
    s = saida()
    mandar(lig, s)
    assert transito(lig)[0]["estado"] == "nao_boleto" and textos(s) == []
    assert sinteticos(lig) == [wamid + ":boleto"]
    # a volta: o mesmo wamid passa pelo tratador e NAO e tomado
    e = motor.Entrada(wamid=wamid, tipo="document", pessoa=motor.Pessoa(bsuid=FORA, wa_id=FORA, nome="Oficina"))
    e.documento = motor.Documento(id="m-" + wamid, mime="application/pdf", nome_arquivo="boleto.pdf")
    with conexao(lig) as con:
        assert boletos.tratar(con, saida(), e, AGORA) is False


def test_pdf_imagem_volta_a_corrente(lig):
    wamid = pdf(lig, saida())
    boletos.levar(lig, AGORA, enviar=ErpBoletos({"id": 3, "veredito": "nao_lido", "valor": None,
                                                  "vencimento": None}), token="t")
    mandar(lig, saida())
    assert sinteticos(lig) == [wamid + ":boleto"]


def test_recusa_do_erp(lig):
    pdf(lig, saida())
    boletos.levar(lig, AGORA, enviar=ErpBoletos(erro=erp.ArquivoRecusado("ameaca", "O verificador de segurança "
                                                                              "recusou o arquivo.")), token="t")
    s = saida()
    mandar(lig, s)
    assert transito(lig)[0]["estado"] == "recusado"
    assert textos(s) == ["Não aceitei 'boleto.pdf': O verificador de segurança recusou o arquivo."]


def test_sem_antivirus_fica_e_vence_em_1h(lig):
    pdf(lig, saida())
    e = ErpBoletos(erro=erp.SemAntivirus("fora"))
    boletos.levar(lig, AGORA, enviar=e, token="t")
    t = transito(lig)[0]
    assert t["estado"] == "baixado" and t["av_desde"] and Path(t["caminho"]).is_file()
    boletos.levar(lig, AGORA + timedelta(minutes=61), enviar=e, token="t")
    t = transito(lig)[0]
    assert t["estado"] == "vencido" and t["caminho"] is None
    s = saida()
    mandar(lig, s, AGORA + timedelta(minutes=62))
    assert boletos.VENCIDO % "boleto.pdf" in textos(s)


def test_dez_minutos_sem_veredito_volta_e_a_confirmacao_sai_depois(lig):
    wamid = pdf(lig, saida())
    mandar(lig, saida(), AGORA + timedelta(minutes=5))
    assert sinteticos(lig) == []
    mandar(lig, saida(), AGORA + timedelta(minutes=11))
    assert sinteticos(lig) == [wamid + ":boleto"]
    boletos.levar(lig, AGORA + timedelta(minutes=12), enviar=ErpBoletos(), token="t")
    s = saida()
    mandar(lig, s, AGORA + timedelta(minutes=13))
    assert len(textos(s)) == 1 and textos(s)[0].startswith("Recebi o boleto de R$ 250,00")
    assert sinteticos(lig) == [wamid + ":boleto"]       # nao volta duas vezes


def test_chave_desligada_depois_o_transito_termina(lig):
    pdf(lig, saida())
    with conexao(lig) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'false'::jsonb WHERE chave = 'boletos.receber'")
    boletos.levar(lig, AGORA, enviar=ErpBoletos(), token="t")
    s = saida()
    mandar(lig, s)
    assert transito(lig)[0]["estado"] == "boleto" and len(textos(s)) == 1


def test_frase_sem_vencimento_e_sem_valor():
    assert boletos.frase_do_boleto({"valor": "1234.5", "vencimento": None}) == "Recebi o boleto de R$ 1.234,50. Obrigado!"
    assert boletos.frase_do_boleto({}) == "Recebi o boleto. Obrigado!"


# ── a regra da OlivIA ──────────────────────────────────────────────────────────────────────────

def test_regra_7b_so_com_a_chave(cfg):
    with conexao(cfg) as con:
        assert olivia._recebe_boleto(con) is False
        con.execute("INSERT INTO atendimento.ajustes (chave, valor) VALUES ('boletos.receber', 'true'::jsonb)")
        assert olivia._recebe_boleto(con) is True
    assert "7b." in olivia.REGRA_DO_BOLETO and "PDF" in olivia.REGRA_DO_BOLETO


def test_sem_a_chave_documento_de_fornecedor_nao_e_recebido(cfg):
    """#2528: com o recebimento de boleto desligado, a regra 7b diz que documento nao e recebido e manda ao
    Financeiro; com ele ligado, volta a regra do boleto em PDF."""
    with conexao(cfg) as con:
        sem = olivia.instrucao(con)
        con.execute("INSERT INTO atendimento.ajustes (chave, valor) VALUES ('boletos.receber', 'true'::jsonb)")
        com = olivia.instrucao(con)
    assert olivia.REGRA_DO_DOCUMENTO_DE_FORNECEDOR in sem and olivia.REGRA_DO_BOLETO not in sem
    assert olivia.REGRA_DO_BOLETO in com and olivia.REGRA_DO_DOCUMENTO_DE_FORNECEDOR not in com
    for trecho in ("não recebe documentos", "nem dá ciência", "Financeiro"):
        assert trecho in olivia.REGRA_DO_DOCUMENTO_DE_FORNECEDOR
