"""#1620 (dono, 30/11/2026): o material personalizado. A primeira arte da revenda INTEIRA no cabecalho da
mensagem paga, um botao ("Receber as demais"), e as demais saem no toque, em qualquer resposta, ou na
proxima vez que a revenda escrever (ate 30 dias). Chave `material.personalizado`, nasce desligada: desligada,
o pedido do modelo novo sai pelo convite de hoje. Meta falsa: nada sai."""
import importlib.util
from datetime import timedelta
from pathlib import Path

import httpx
import psycopg
import pytest
from fastapi.testclient import TestClient

from backend import migracoes, modelos_meta, seguranca
from backend import recepcionista as R
from backend.banco import conexao
from backend.envio import Envio
from backend.main import CABECALHO_DA_TELA, criar_app
from tests.avisos_meta import aviso, texto
from tests.saida_falsa import SaidaFalsa
from tests.test_envio import CHAVE, QUINTA_10H, cliente, destinatarios, imagens, ligado, pedir  # noqa: F401

REVENDA = ("Djeison de Oliveira", "5549999567572")

_spec = importlib.util.spec_from_file_location(
    "material", Path(__file__).resolve().parent.parent / "scripts" / "material.py")
material = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(material)


def _pedido(imagens, n=3, modelo="material_personalizado", ref="pub-p", peca="Folder da revenda", capa=None):  # noqa: F811
    artes = imagens[1:1 + n]
    return {"pedido_ref": ref, "modelo": modelo, "campanha": "Material da revenda", "peca": peca,
            "capa": capa or artes[0], "imagens": artes, "aprovado_por": "maicon",
            "aprovado_em": "2026-11-30T10:00:00-03:00",
            "clientes": [dict(cliente(1, 10, resp=REVENDA), aceite_cadastro=True)]}


def _chave(cfg, ligada: bool):
    with conexao(cfg) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = %s::jsonb WHERE chave = 'material.personalizado'",
                    ("true" if ligada else "false",))


def _lote(cfg, agora=QUINTA_10H):
    s, env = SaidaFalsa(), Envio(ler_nota=lambda: "GREEN")
    env.rotina(cfg, s, agora)
    return s, env


def _tocar(cfg, s, env, numero, acao, agora, wamid="wamid.toque"):
    msg = {"from": numero, "id": wamid, "timestamp": str(int(agora.timestamp())), "type": "button",
           "context": {"from": "554936640121", "id": "wamid.convite"},
           "button": {"payload": "envio:1:%s" % acao, "text": acao}}
    R._ADIADOS.clear()   # a espera da rajada (#1929) guarda ids de outro teste; o banco recomeca os ids
    R.gravar(cfg, aviso([msg], numero=numero, bsuid="BR." + numero))
    R.processar_pendentes(cfg, s, None, envio=env, agora=agora)


def _escrever(cfg, s, env, numero, frase, agora, wamid="wamid.texto"):
    msg = dict(texto(wamid, frase, numero=numero), timestamp=str(int(agora.timestamp())))
    R._ADIADOS.clear()   # a espera da rajada (#1929) guarda ids de outro teste; o banco recomeca os ids
    R.gravar(cfg, aviso([msg], numero=numero, bsuid="BR." + numero))
    R.processar_pendentes(cfg, s, None, envio=env, agora=agora)


def _imagens(s):
    return [x[2] for x in s.enviadas if x[0] == "imagem"]


# ── a migracao ──────────────────────────────────────────────────────────────

def test_os_dois_modelos_e_a_chave_desligada(cfg):
    with conexao(cfg) as con:
        ms = {m["nome"]: m for m in con.execute("SELECT * FROM atendimento.modelos WHERE nome LIKE 'material_%'")}
        chave = con.execute("SELECT valor FROM atendimento.ajustes WHERE chave = 'material.personalizado'").fetchone()
    assert ms["material_personalizado"]["botao"] == "receber_demais"
    assert ms["material_personalizado_arte_unica"]["botao"] == "nenhum"
    for m in ms.values():
        assert m["categoria"] == "MARKETING" and m["cabecalho_imagem"]
        assert list(m["variaveis"]) == ["primeiro_nome", "quem_atende"]
    assert chave["valor"] is False


def test_a_volta_recusa_com_envio_e_desfaz_sem(cfg, ligado, imagens):  # noqa: F811
    volta = (migracoes.PASTA / "080_material_personalizado_VOLTA.sql").read_text(encoding="utf-8")
    # #1927: as mudancas de depois da 080 que tocam os mesmos CHECK voltam antes (a ordem de uma volta real)
    depois = [(migracoes.PASTA / n).read_text(encoding="utf-8")
              for n in ("097_pedido_com_imagem_VOLTA.sql", "096_pedido_ao_comprador_VOLTA.sql")]
    pedir(ligado, _pedido(imagens))
    with pytest.raises(psycopg.errors.RaiseException, match="VOLTA da 080"):
        with conexao(cfg) as con:
            con.execute(volta)
    with conexao(cfg) as con:
        con.execute("DELETE FROM atendimento.envio_destinatarios")
        con.execute("DELETE FROM atendimento.envios")
        for v in depois:
            con.execute(v)
        con.execute(volta)
        assert con.execute("SELECT count(*) AS n FROM atendimento.modelos WHERE nome LIKE 'material_%'").fetchone()["n"] == 0
        assert con.execute("SELECT 1 FROM atendimento.ajustes WHERE chave = 'material.personalizado'").fetchone() is None
    with pytest.raises(psycopg.errors.CheckViolation):   # os CHECK voltaram a lista de antes
        with conexao(cfg) as con:
            con.execute("""INSERT INTO atendimento.modelos (nome, categoria, uso, variaveis, botao, texto)
                           VALUES ('x', 'MARKETING', 'personalizado', '{}', 'receber_demais', 'Oi')""")
    assert migracoes.aplicar(cfg) == ["080_material_personalizado.sql", "096_pedido_ao_comprador.sql",
                                      "097_pedido_com_imagem.sql"]   # e a ida volta inteira
    with conexao(cfg) as con:
        assert con.execute("SELECT count(*) AS n FROM atendimento.modelos WHERE nome LIKE 'material_%'").fetchone()["n"] == 2


# ── o pedido ────────────────────────────────────────────────────────────────

def test_o_pedido_de_material_aceita_o_modelo_novo_e_a_direta_nao(ligado, imagens):  # noqa: F811
    assert pedir(ligado, _pedido(imagens)).status_code == 200
    assert destinatarios(ligado)[1]["situacao"] == "aguardando"
    assert pedir(ligado, _pedido(imagens, n=1, modelo="material_personalizado_arte_unica", ref="pub-u")).status_code == 200
    recusado = pedir(ligado, _pedido(imagens, modelo="boletim_quero_saber_mais", ref="pub-d"))
    assert recusado.status_code == 422


# ── a mensagem paga ─────────────────────────────────────────────────────────

def test_ligada_tres_artes_a_primeira_no_cabecalho_um_botao_e_o_toque_manda_as_demais(ligado, imagens):  # noqa: F811
    _chave(ligado, True)
    pedir(ligado, _pedido(imagens))
    s, env = _lote(ligado)
    assert [x[0] for x in s.enviadas] == ["modelo"]
    m = s.modelos[0]
    assert m["nome"] == "material_personalizado" and m["botoes"] == ["envio:1:quero"]
    assert m["corpo"] == ["Cliente", "Djeison"]
    d = destinatarios(ligado)[1]
    assert open(m["imagem"], "rb").read() == open(d["imagens"][0] if d["imagens"] else _envio(ligado)["imagens"][0], "rb").read()
    assert d["personalizado"] and d["imagens_total"] == 3 and d["imagens_enviadas"] == 1 and d["resposta"] is None
    _tocar(ligado, s, env, d["whatsapp"], "quero", QUINTA_10H + timedelta(minutes=8))
    artes = _envio(ligado)["imagens"]
    assert _imagens(s) == artes[1:]                       # a 2a e a 3a; a primeira nao se repete
    d = destinatarios(ligado)[1]
    assert d["resposta"] == "quero" and d["imagens_enviadas"] == 3
    with conexao(ligado) as con:
        assert con.execute("SELECT tipo FROM atendimento.consentimentos").fetchone()["tipo"] == "aceite"


def test_desligada_sai_o_convite_de_dois_botoes(ligado, imagens):  # noqa: F811
    pedir(ligado, _pedido(imagens))
    s, _ = _lote(ligado)
    m = s.modelos[0]
    assert m["nome"] == "pecas_da_revenda" and m["botoes"] == ["envio:1:quero", "envio:1:nao_quero"]
    d = destinatarios(ligado)[1]
    assert not d["personalizado"] and d["imagens_enviadas"] == 0 and d["imagens_total"] == 3
    with conexao(ligado) as con:   # a linha do envio nao muda
        assert con.execute("SELECT modelo FROM atendimento.envios").fetchone()["modelo"] == "material_personalizado"


def test_uma_arte_so_sai_o_modelo_sem_botao_e_nada_fica_pendente(ligado, imagens):  # noqa: F811
    _chave(ligado, True)
    pedir(ligado, _pedido(imagens, n=1))
    s, env = _lote(ligado)
    m = s.modelos[0]
    assert m["nome"] == "material_personalizado_arte_unica" and m["botoes"] is None
    d = destinatarios(ligado)[1]
    assert d["imagens_total"] == 1 and d["imagens_enviadas"] == 1
    _escrever(ligado, s, env, d["whatsapp"], "obrigado", QUINTA_10H + timedelta(minutes=10))
    env.rotina(ligado, s, QUINTA_10H + timedelta(minutes=11))
    assert _imagens(s) == []


def test_capa_diferente_da_primeira_arte_nada_e_pulado(ligado, imagens):  # noqa: F811
    _chave(ligado, True)
    pedir(ligado, _pedido(imagens, capa=imagens[0]))      # a capa.jpg, que nao e a primeira arte
    s, env = _lote(ligado)
    d = destinatarios(ligado)[1]
    assert d["personalizado"] and d["imagens_enviadas"] == 0
    _tocar(ligado, s, env, d["whatsapp"], "quero", QUINTA_10H + timedelta(minutes=8))
    assert len(_imagens(s)) == 3


# ── a soltura por texto e pela mensagem seguinte ────────────────────────────

def test_a_escreveu_obrigado_10_min_depois_as_demais_saem(ligado, imagens):  # noqa: F811
    _chave(ligado, True)
    pedir(ligado, _pedido(imagens))
    s, env = _lote(ligado)
    numero = destinatarios(ligado)[1]["whatsapp"]
    _escrever(ligado, s, env, numero, "obrigado", QUINTA_10H + timedelta(minutes=10))
    assert destinatarios(ligado)[1]["resposta"] == "texto"
    env.rotina(ligado, s, QUINTA_10H + timedelta(minutes=11))
    assert len(_imagens(s)) == 2 and destinatarios(ligado)[1]["imagens_enviadas"] == 3


def test_b_nao_reagiu_e_escreveu_3_dias_depois_as_demais_saem(ligado, imagens):  # noqa: F811
    _chave(ligado, True)
    pedir(ligado, _pedido(imagens))
    s, env = _lote(ligado)
    numero = destinatarios(ligado)[1]["whatsapp"]
    depois = QUINTA_10H + timedelta(days=3)
    env.rotina(ligado, s, depois - timedelta(minutes=5))
    assert _imagens(s) == []                              # sem reacao, nada
    _escrever(ligado, s, env, numero, "bom dia", depois)
    env.rotina(ligado, s, depois + timedelta(minutes=1))
    assert len(_imagens(s)) == 2
    d = destinatarios(ligado)[1]
    assert d["resposta"] == "texto" and d["resposta_em"] == depois


def test_c_31_dias_depois_nao_saem(ligado, imagens):  # noqa: F811
    _chave(ligado, True)
    pedir(ligado, _pedido(imagens))
    s, env = _lote(ligado)
    numero = destinatarios(ligado)[1]["whatsapp"]
    depois = QUINTA_10H + timedelta(days=31)
    _escrever(ligado, s, env, numero, "bom dia", depois)
    env.rotina(ligado, s, depois + timedelta(minutes=1))
    assert _imagens(s) == [] and destinatarios(ligado)[1]["resposta_em"] is None


def test_d_o_convite_antigo_sem_toque_continua_sem_mandar_quando_a_pessoa_escreve(ligado, imagens):  # noqa: F811
    pedir(ligado, _pedido(imagens, modelo="pecas_da_revenda"))
    _chave(ligado, True)
    s, env = _lote(ligado)
    numero = destinatarios(ligado)[1]["whatsapp"]
    assert s.modelos[0]["nome"] == "pecas_da_revenda"
    _escrever(ligado, s, env, numero, "obrigado", QUINTA_10H + timedelta(minutes=10))
    env.rotina(ligado, s, QUINTA_10H + timedelta(minutes=11))
    _escrever(ligado, s, env, numero, "oi", QUINTA_10H + timedelta(days=3), wamid="wamid.t2")
    env.rotina(ligado, s, QUINTA_10H + timedelta(days=3, minutes=1))
    assert _imagens(s) == []


def test_a_consulta_da_reabertura_e_por_numero(cfg):
    """`reabrir_material` roda em toda mensagem que chega: a consulta tem de ir pelo indice do numero."""
    with conexao(cfg) as con:
        con.execute("SET enable_seqscan = off")
        plano = "\n".join(r["QUERY PLAN"] for r in con.execute(
            """EXPLAIN UPDATE atendimento.envio_destinatarios SET resposta_em = now()
                WHERE whatsapp = '5547999000001' AND personalizado AND imagens_enviadas < imagens_total""").fetchall())
    assert "Index" in plano and "whatsapp" in plano


# ── a tela Envios ───────────────────────────────────────────────────────────

def test_a_tela_mostra_as_artes_da_linha_personalizada(ligado, imagens):  # noqa: F811
    _chave(ligado, True)
    pedir(ligado, _pedido(imagens))
    _lote(ligado)
    with conexao(ligado) as con:
        con.execute("INSERT INTO casa.usuarios (login, nome, senha_hash) VALUES ('dono', 'Dono', %s)",
                    (seguranca.gerar_hash("senha-de-teste-1"),))
    seguranca.limpar_erros("dono")
    with TestClient(criar_app(ligado), headers={CABECALHO_DA_TELA: "1"}) as c:
        assert c.post("/api/entrar", json={"login": "dono", "senha": "senha-de-teste-1"}).status_code == 200
        r = c.get("/api/envios/1")
    assert r.status_code == 200
    linha = r.json()["linhas"][0]
    assert linha["personalizado"] is True and linha["imagens"] == "1 de 3"


# ── a Meta ──────────────────────────────────────────────────────────────────

def test_os_componentes_dos_dois_modelos(cfg):
    with conexao(cfg) as con:
        ms = {m["nome"]: dict(m) for m in con.execute("SELECT * FROM atendimento.modelos WHERE nome LIKE 'material_%'")}
    um = modelos_meta.componentes(ms["material_personalizado"], cabecalho="h:1")
    unico = modelos_meta.componentes(ms["material_personalizado_arte_unica"], cabecalho="h:1")
    for c in (um, unico):
        assert c[0] == {"type": "HEADER", "format": "IMAGE", "example": {"header_handle": ["h:1"]}}
        assert c[1]["example"]["body_text"] == [["João", "Djeison"]]
    assert um[2] == {"type": "BUTTONS", "buttons": [{"type": "QUICK_REPLY", "text": "Receber as demais"}]}
    assert len(unico) == 2
    assert len(modelos_meta.BOTAO_RECEBER) <= modelos_meta.LIMITE_BOTAO


# ── a chave ─────────────────────────────────────────────────────────────────

def _meta(status):
    def responder(req):
        dados = [] if status is None else [{"name": "material_personalizado", "language": "pt_BR", "status": status}]
        return httpx.Response(200, json={"data": dados})
    return httpx.Client(base_url="https://meta.falsa/v21.0", transport=httpx.MockTransport(responder))


def _ligada(cfg):
    from backend.envio import material_personalizado
    with conexao(cfg) as con:
        return material_personalizado(con)


@pytest.mark.parametrize("status", ["PENDING", "REJECTED", None])
def test_ligar_recusa_sem_o_modelo_aprovado(cfg, status, capsys):
    assert material.main(["ligar"], cfg=cfg, http=_meta(status)) == 1
    assert "RECUSADO" in capsys.readouterr().out and not _ligada(cfg)


def test_ligar_recusa_sem_conseguir_perguntar(cfg, capsys):
    assert material.main(["ligar"], cfg=cfg) == 1                # o cfg de teste nao tem o token da Meta
    assert "nao consegui perguntar" in capsys.readouterr().out and not _ligada(cfg)


def test_ligar_e_desligar(cfg, capsys):
    assert material.main(["ligar"], cfg=cfg, http=_meta("APPROVED")) == 0 and _ligada(cfg)
    assert material.main(["ver"], cfg=cfg) == 0 and "LIGADA" in capsys.readouterr().out
    assert material.main(["desligar"], cfg=cfg) == 0 and not _ligada(cfg)


def _envio(cfg):
    with conexao(cfg) as con:
        return con.execute("SELECT * FROM atendimento.envios ORDER BY id LIMIT 1").fetchone()


# ── a prova no numero do dono (scripts/prova_do_envio.py) ───────────────────

def test_a_prova_aceita_o_modelo_personalizado_e_poe_a_primeira_arte_no_cabecalho(ligado, imagens):  # noqa: F811
    """O passo 11 do plano: a prova recusava `--modelo material_personalizado` (o uso tinha de ser igual ao
    tipo, o que so servia a direta). A capa da linha de prova e a primeira arte, como o #1621 manda."""
    import os
    import subprocess
    import sys
    pedir(ligado, _pedido(imagens, modelo="pecas_da_revenda", capa=imagens[0]))
    _lote(ligado)                                          # o pacote de um cliente que ja recebeu
    env = dict(os.environ, AXIAATENDE_AMBIENTE="teste", PYTHONIOENCODING="utf-8")
    script = str(Path(__file__).resolve().parent.parent / "scripts" / "prova_do_envio.py")
    r = subprocess.run([sys.executable, script, "--envio", "1", "--numero", "5549991505565",
                        "--modelo", "material_personalizado", "--gravar"], env=env, capture_output=True, text=True,
                       encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr
    with conexao(ligado) as con:
        d = con.execute("SELECT * FROM atendimento.envio_destinatarios WHERE envio_id = 2").fetchone()
        e = con.execute("SELECT * FROM atendimento.envios WHERE id = 2").fetchone()
    assert e["modelo"] == "material_personalizado" and d["papel"] is None
    assert d["capa"] == e["imagens"][0]
    _chave(ligado, True)
    s = SaidaFalsa()
    next(s._n)                                             # o wamid.saida.1 ja e o do primeiro lote
    Envio(ler_nota=lambda: "GREEN").rotina(ligado, s, QUINTA_10H + timedelta(days=1))
    assert s.modelos[0]["nome"] == "material_personalizado"
    d = destinatarios(ligado)
    assert [x for x in d.values() if x["envio_id"] == 2][0]["imagens_enviadas"] == 1
