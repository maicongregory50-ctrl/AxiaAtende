"""#1927: o pedido de venda do ERP ao comprador. As telas trazem o pedido com o PDF e o resumo e devolvem o
estado; o recepcionista manda o MODELO (so com a chave pedido.envio_ao_comprador); a OlivIA, na carteira, sabe o
pedido que o comprador recebeu e manda a mudanca ao vendedor como ficha. Meta falsa e ERP falso: nada sai."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from backend import erp, olivia, pedido_erp
from backend.banco import conexao
from tests.saida_falsa import SaidaFalsa

AGORA = datetime(2026, 12, 10, 14, 0, tzinfo=timezone.utc)
COMPRADOR = "5542999991927"
VENDEDOR = "5549999990001"
PENDENTE = {"id": 71, "pedido_id": 2112, "destino": COMPRADOR, "contato_nome": "JOÃO DA SILVA",
            "numero_pedido": "PED-2026-1473", "data_pedido": "09/12/2026", "situacao": "aprovado",
            "empresa": "SEMENTES RENASCER LTDA", "cliente_nome": "PLANTAGRO INSUMOS AGRICOLAS S/A",
            "vendedor_nome": "MAICON GREGORY", "vendedor_whatsapp": VENDEDOR, "valor_total": "139.860,00",
            "condicao": "DATA FIXA", "entrega_prevista": "10/03/2027", "frete": "CIF",
            "itens": ["SEMENTES DE AVEIA (SC 25 kg): 1.000 × R$ 4,29 = R$ 4.290,00"],
            "arquivo": "PED-2026-1473.pdf"}


@pytest.fixture
def ligado(cfg, tmp_path):
    c = replace(cfg, erp_segredo="segredo-de-teste", envios_pasta=tmp_path / "envios", responde=True)
    with conexao(c) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'true'::jsonb WHERE chave = %s", (pedido_erp.AJUSTE,))
    return c


class ErpFalso:
    def __init__(self, pendentes=()):
        self.pendentes, self.estados = list(pendentes), []

    def ir(self, cfg):
        return {"pendentes": self.pendentes, "token": "t"}

    def pdf(self, cfg, token, envio_id):
        return b"%PDF-1.4 pedido"

    def estado(self, cfg, token, envio_id, estado, motivo="", wamid=""):
        self.estados.append((envio_id, estado, motivo, wamid))

    def jpg(self, cfg, token, envio_id):
        if getattr(self, "sem_imagem", False):
            raise erp.ErpIndisponivel("a imagem do pedido não veio (404)")
        return b"JPG pedido"


def _volta(cfg, e):
    return pedido_erp.volta(cfg, ir=e.ir, pdf=e.pdf, estado=e.estado, jpg=e.jpg)


def _linha(cfg):
    with conexao(cfg) as con:
        return con.execute("SELECT * FROM atendimento.pedidos_envios ORDER BY id DESC LIMIT 1").fetchone()


def _mandar(cfg, saida, agora=AGORA):
    with conexao(cfg) as con:
        return pedido_erp.mandar(con, saida, agora)


def test_a_chave_nasce_desligada_e_o_modelo_existe(cfg):
    with conexao(cfg) as con:
        assert pedido_erp.ligado(con) is False
        m = con.execute("SELECT * FROM atendimento.modelos WHERE nome = 'pedido_de_venda'").fetchone()
    assert (m["nome"], m["categoria"], m["botao"], m["cabecalho_documento"]) == (
        "pedido_de_venda", "UTILITY", "nenhum", True)
    assert m["variaveis"] == ["primeiro_nome", "numero_pedido", "data_pedido", "situacao"]


def test_sem_o_segredo_nem_tenta(cfg):
    assert pedido_erp.volta(cfg) == {"erro": "a ligação com o ERP não está ligada"}


def test_o_pedido_vem_com_o_pdf_e_o_modelo_sai_com_o_documento(ligado):
    e = ErpFalso([PENDENTE])
    assert _volta(ligado, e)["novos"] == 1
    assert _volta(ligado, e)["novos"] == 0          # repetido nao entra de novo
    linha = _linha(ligado)
    assert "SEMENTES DE AVEIA" in linha["resumo"] and "Condição de pagamento: DATA FIXA" in linha["resumo"]
    assert linha["vendedor_whatsapp"] == VENDEDOR
    s = SaidaFalsa()
    assert _mandar(ligado, s) == 1
    (m,) = s.modelos
    assert (m["para"], m["nome"]) == (COMPRADOR, "pedido_de_venda")
    assert m["corpo"] == ["João", "PED-2026-1473", "09/12/2026", "aprovado"]
    assert m["documento"] == (b"%PDF-1.4 pedido", "PED-2026-1473.pdf")
    assert m["botoes"] is None
    linha = _linha(ligado)
    assert (linha["estado"], bool(linha["wamid"])) == ("enviada", True)
    _volta(ligado, e)
    assert e.estados == [(71, "ENVIADO", "", linha["wamid"])]
    _volta(ligado, e)
    assert len(e.estados) == 1                       # o mesmo estado nao vai duas vezes


def test_chave_desligada_nada_sai(ligado):
    _volta(ligado, ErpFalso([PENDENTE]))
    with conexao(ligado) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = 'false'::jsonb WHERE chave = %s", (pedido_erp.AJUSTE,))
    s = SaidaFalsa()
    assert _mandar(ligado, s) == 0 and not s.modelos
    assert _linha(ligado)["estado"] == "a_enviar"


def test_o_que_o_erp_tira_da_lista_antes_de_sair_nao_sai(ligado):
    e = ErpFalso([PENDENTE])
    _volta(ligado, e)
    e.pendentes = []                                 # chave do ERP desligada, ou pedido cancelado
    _volta(ligado, e)
    assert _linha(ligado) is None


def test_falha_da_meta_vira_falhou_e_volta_ao_erp(ligado):
    e = ErpFalso([PENDENTE])
    _volta(ligado, e)
    s = SaidaFalsa()
    s.modelo_falha = "132001 Template name does not exist"
    _mandar(ligado, s)
    linha = _linha(ligado)
    assert linha["estado"] == "falhou" and "132001" in linha["erro"]
    _volta(ligado, e)
    assert e.estados[0][1] == "FALHOU" and "132001" in e.estados[0][2]


def test_status_da_meta_so_avanca(ligado):
    _volta(ligado, ErpFalso([PENDENTE]))
    _mandar(ligado, SaidaFalsa())
    w = _linha(ligado)["wamid"]
    with conexao(ligado) as con:
        pedido_erp.aplicar_status(con, w, "lida", "", AGORA)
        pedido_erp.aplicar_status(con, w, "entregue", "", AGORA)
        pedido_erp.aplicar_status(con, w, "falhou", "x", AGORA)
    assert _linha(ligado)["estado"] == "lida"


# ── a conversa (D4) ──────────────────────────────────────────────────────────────────────────────────

def _enviado(cfg):
    _volta(cfg, ErpFalso([PENDENTE]))
    _mandar(cfg, SaidaFalsa())


def test_recente_so_nos_7_dias_e_so_o_que_saiu(ligado):
    _volta(ligado, ErpFalso([PENDENTE]))
    with conexao(ligado) as con:
        assert pedido_erp.recente(con, COMPRADOR, AGORA) is None          # ainda nao saiu
    _mandar(ligado, SaidaFalsa())
    with conexao(ligado) as con:
        assert pedido_erp.recente(con, COMPRADOR, AGORA)["numero_pedido"] == "PED-2026-1473"
        assert pedido_erp.recente(con, "42999991927", AGORA) is not None   # sem o 55 tambem acha
        assert pedido_erp.recente(con, COMPRADOR, AGORA + timedelta(days=8)) is None


def _d_do_cadastro():
    return {"id": None, "origem": "cadastro", "nome": "PLANTAGRO INSUMOS AGRICOLAS S/A", "erp_codigo": 10,
            "cadastros": 1, "grupo": "", "unidades": [], "contato_nome": "JOÃO DA SILVA", "contato_setor": "COMERCIAL",
            "papel": None, "whatsapp": COMPRADOR, "cidade": "", "uf": "", "responsavel_nome": "OUTRO",
            "responsavel_whatsapp": "5549999990002", "canal": "agenda", "destino_nome": "", "culturas": [],
            "imagens": [], "imagens_envio": [], "imagens_enviadas": 0, "peca": "", "modelo": ""}


def test_com_o_pedido_quem_cuida_e_o_vendedor_e_os_fatos_trazem_o_pedido(ligado):
    _enviado(ligado)
    with conexao(ligado) as con:
        d = pedido_erp.com_pedido(_d_do_cadastro(), pedido_erp.recente(con, COMPRADOR, AGORA))
        fatos = olivia._fatos_do_cadastro(d, None, con)
        ferramentas = [f["name"] for f in olivia.ferramentas_da_carteira(con, {"carteira": d})]
    assert (d["responsavel_nome"], d["responsavel_whatsapp"]) == ("MAICON GREGORY", VENDEDOR)
    assert "O PEDIDO QUE ELE RECEBEU" in fatos and "SEMENTES DE AVEIA" in fatos
    assert "respondeu ao pedido que mandamos" in fatos
    assert "avisar_mudanca_no_pedido" in ferramentas


def test_sem_pedido_nada_muda_na_carteira(ligado):
    with conexao(ligado) as con:
        d = _d_do_cadastro()
        fatos = olivia._fatos_do_cadastro(d, None, con)
        ferramentas = [f["name"] for f in olivia.ferramentas_da_carteira(con, {"carteira": d})]
    assert "O PEDIDO QUE ELE RECEBEU" not in fatos and "escreveu ao número da empresa" in fatos
    assert "avisar_mudanca_no_pedido" not in ferramentas


def test_a_ficha_da_mudanca_vai_ao_vendedor(ligado):
    s = SaidaFalsa()   # a mesma saida do envio: os wamid falsos recomecam a cada SaidaFalsa
    _volta(ligado, ErpFalso([PENDENTE]))
    _mandar(ligado, s)
    with conexao(ligado) as con:
        d = pedido_erp.com_pedido(_d_do_cadastro(), pedido_erp.recente(con, COMPRADOR, AGORA))
        conversa = {"id": None}   # a ficha guarda a conversa em `enviadas`; aqui nao ha conversa gravada
        assert pedido_erp.mandar_ficha(con, s, d, conversa, COMPRADOR, "trocar 1.000 por 1.200 sacos",
                                       "quero aumentar para 1200", AGORA) is True
    # fora da janela de 24 h com o vendedor: vai pelo modelo do resumo da OlivIA, numa linha so
    m = s.modelos[-1]
    assert m["para"] == VENDEDOR
    assert "PED-2026-1473" in m["corpo"][0] and "trocar 1.000 por 1.200 sacos" in m["corpo"][0]
    assert "wa.me/" + COMPRADOR in m["corpo"][0]


def test_a_ficha_nao_vai_a_propria_pessoa(ligado):
    _enviado(ligado)
    with conexao(ligado) as con:
        d = pedido_erp.com_pedido(_d_do_cadastro(), pedido_erp.recente(con, COMPRADOR, AGORA))
        d["responsavel_whatsapp"] = COMPRADOR
        assert pedido_erp.mandar_ficha(con, SaidaFalsa(), d, {"id": 1}, COMPRADOR, "x", "x", AGORA) is False


def test_resumo_sem_condicao_nem_entrega():
    r = pedido_erp.resumo_do({**PENDENTE, "condicao": "", "entrega_prevista": "", "itens": []})
    assert "Condição" not in r and "Entrega" not in r and "Itens" not in r
    assert erp.ErpIndisponivel   # o modulo do ERP carrega (as tres chamadas novas moram la)


def test_todo_modelo_do_cadastro_monta_a_proposta_da_meta(cfg):
    """O --propor quebrou com KeyError em `numero_pedido`: variavel nova sem exemplo. Todo modelo ativo monta."""
    from backend import modelos_meta
    with conexao(cfg) as con:
        ms = [dict(r) for r in con.execute("SELECT * FROM atendimento.modelos WHERE ativo").fetchall()]
    assert any(m["nome"] == "pedido_de_venda" for m in ms)
    for m in ms:
        partes = modelos_meta.componentes(m, "h:imagem", "h:documento")
        assert any(p["type"] == "BODY" for p in partes), m["nome"]


# ── o caminho B (dono, 10/12): a pagina em imagem e o botao "Receber o PDF" (097) ─────────────────────

def _com_imagem(cfg, ligar=True):
    with conexao(cfg) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = %s::jsonb WHERE chave = %s",
                    ("true" if ligar else "false", pedido_erp.AJUSTE_IMAGEM))


def _toque(numero, envio_id):
    from backend.motor import Entrada, Pessoa
    return Entrada(wamid="wamid.toque.%s" % envio_id, pessoa=Pessoa(bsuid="", wa_id=numero, nome="João"),
                   toque="pedido:%d:pdf" % envio_id, tipo="button")


def test_o_modelo_da_imagem_nasce_com_o_mesmo_texto_e_a_chave_desligada(cfg):
    with conexao(cfg) as con:
        assert pedido_erp.com_imagem(con) is False
        a = con.execute("SELECT * FROM atendimento.modelos WHERE nome = 'pedido_de_venda'").fetchone()
        b = con.execute("SELECT * FROM atendimento.modelos WHERE nome = %s", (pedido_erp.MODELO_IMAGEM,)).fetchone()
    assert (b["cabecalho_imagem"], b["cabecalho_documento"], b["botao"]) == (True, False, "receber_pdf")
    assert (b["texto"], b["variaveis"]) == (a["texto"], a["variaveis"])


def test_a_proposta_do_modelo_da_imagem_leva_o_botao_receber_o_pdf(cfg):
    from backend import modelos_meta
    with conexao(cfg) as con:
        m = dict(con.execute("SELECT * FROM atendimento.modelos WHERE nome = %s", (pedido_erp.MODELO_IMAGEM,)).fetchone())
    partes = modelos_meta.componentes(m, "h:imagem")
    assert partes[0] == {"type": "HEADER", "format": "IMAGE", "example": {"header_handle": ["h:imagem"]}}
    assert partes[-1] == {"type": "BUTTONS", "buttons": [{"type": "QUICK_REPLY", "text": "Receber o PDF"}]}


def test_com_imagem_ligada_sai_a_imagem_com_o_botao(ligado):
    _com_imagem(ligado)
    _volta(ligado, ErpFalso([PENDENTE]))
    linha = _linha(ligado)
    assert pedido_erp.jpg_do(linha["arquivo"]).read_bytes() == b"JPG pedido"
    s = SaidaFalsa()
    assert _mandar(ligado, s) == 1
    (m,) = s.modelos
    assert (m["nome"], m["imagem"], m["documento"]) == (pedido_erp.MODELO_IMAGEM, b"JPG pedido", None)
    assert m["botoes"] == ["pedido:%d:pdf" % linha["id"]]
    assert m["corpo"] == ["João", "PED-2026-1473", "09/12/2026", "aprovado"]


def test_sem_a_imagem_sai_o_pdf_como_antes(ligado):
    _com_imagem(ligado)
    e = ErpFalso([PENDENTE])
    e.sem_imagem = True                       # ERP sem a rota da imagem, ou a imagem falhou
    _volta(ligado, e)
    s = SaidaFalsa()
    _mandar(ligado, s)
    assert s.modelos[0]["nome"] == "pedido_de_venda" and s.modelos[0]["documento"]


def test_o_toque_manda_o_pdf_so_a_quem_recebeu(ligado):
    _com_imagem(ligado)
    _volta(ligado, ErpFalso([PENDENTE]))
    _mandar(ligado, SaidaFalsa())
    envio_id = _linha(ligado)["id"]
    s = SaidaFalsa()
    from itertools import count
    s._n = count(100)                         # wamids diferentes dos do envio do modelo
    with conexao(ligado) as con:
        pedido_erp.tocar(con, s, _toque("5549000000000", envio_id), AGORA)   # outro numero: nada
        assert not s.enviadas
        pedido_erp.tocar(con, s, _toque(COMPRADOR, envio_id), AGORA)
        assert s.documentos == [(COMPRADOR, b"%PDF-1.4 pedido", "PED-2026-1473.pdf")]
        r = con.execute("SELECT tipo FROM atendimento.enviadas WHERE wamid = %s", ("wamid.saida.100",)).fetchone()
    assert r and r["tipo"] == "documento"


def test_o_toque_sem_o_arquivo_explica(ligado):
    _volta(ligado, ErpFalso([PENDENTE]))
    linha = _linha(ligado)
    from pathlib import Path
    Path(linha["arquivo"]).unlink()
    s = SaidaFalsa()
    with conexao(ligado) as con:
        pedido_erp.tocar(con, s, _toque(COMPRADOR, linha["id"]), AGORA)
    assert s.enviadas == [("texto", COMPRADOR, pedido_erp.SEM_PDF, [])]


def test_o_motor_leva_o_toque_ao_pedido(ligado):
    from backend import motor
    _volta(ligado, ErpFalso([PENDENTE]))
    envio_id = _linha(ligado)["id"]
    s = SaidaFalsa()
    with conexao(ligado) as con:
        motor.tratar(con, s, None, _toque(COMPRADOR, envio_id), AGORA)
    assert [x[0] for x in s.enviadas] == ["documento"]

