"""#2169 / #2264: o texto do boletim e o da parceria chegam do Marketing, congelados na aprovacao da Agenda -- a
migracao 085 (chave desligada), o pedido com os textos, a onda prevista (caso B), a retirada, a correcao da
parceria (D6), o backfill do envio que saiu antes, e a OlivIA nos casos A, B e C (com a chave desligada, como hoje).
Spec e plano: C:\\AxiaMarketing\\docs\\specs\\2026-12-02-texto-do-boletim-chega-a-olivia*.md."""
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from backend import interesse, textos_do_envio
from backend import olivia as O
from backend.banco import conexao
from backend.envio import com_nove
from backend.main import criar_app
from tests.saida_falsa import IAFalsa
from tests.test_2129_carteira_sempre import SO_CADASTRO, na_agenda, sempre  # noqa: F401
from tests.test_envio import CHAVE, QUINTA_10H, destinatarios
from tests.test_olivia_carteira import (PARCERIA_TEXTO, base, boletim, escrever, imagens, ler,  # noqa: F401
                                        ligada, mandar, pedir, tocar)

PAGINAS = "PÁGINA 1. Aveia preta: disponível, em boa qualidade. Centeio: volume limitado."
PARCERIA_NOVA = "A colheita foi desafiadora. Posso te ajudar a organizar o planejamento do próximo inverno?"
AGORA = QUINTA_10H + timedelta(days=10)


def post(cfg, rota, dados, cabecalho=CHAVE):
    with TestClient(criar_app(cfg)) as c:
        return c.post(rota, json=dados, headers=cabecalho)


def get(cfg, rota, cabecalho=CHAVE):
    with TestClient(criar_app(cfg)) as c:
        return c.get(rota, headers=cabecalho)


def chave(cfg, valor=True):
    with conexao(cfg) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = %s::jsonb WHERE chave = %s",
                    ("true" if valor else "false", textos_do_envio.CHAVE))


def onda(ref="PUB-0500", numeros=(SO_CADASTRO,), boletim_texto=PAGINAS, parceria=PARCERIA_NOVA):
    return {"pedido_ref": ref, "peca": "criacao-9-a", "boletim_texto": boletim_texto, "parceria_texto": parceria,
            "aprovado_por": "maicon", "aprovado_em": "2026-12-02T10:00:00-03:00",
            "clientes": [{"erp_codigo": 5475, "whatsapp": n} for n in numeros]}


# ── a migracao e a porta ────────────────────────────────────────────────────

def test_a_085_nasce_desligada_e_o_pedido_guarda_os_textos(base, imagens):
    with conexao(base) as con:
        assert textos_do_envio.ligada(con) is False
    d = dict(boletim(imagens), boletim_texto=PAGINAS, parceria_texto=PARCERIA_NOVA)
    assert pedir(base, d).status_code == 200
    assert pedir(base, dict(boletim(imagens), pedido_ref="bol-velho")).status_code == 200   # o pedido de antes
    e = {x["pedido_ref"]: x for x in ler(base, "SELECT * FROM atendimento.envios")}
    assert (e["bol-2"]["boletim_texto"], e["bol-2"]["parceria_texto"]) == (PAGINAS, PARCERIA_NOVA)
    assert (e["bol-velho"]["boletim_texto"], e["bol-velho"]["parceria_texto"]) == ("", "")
    assert [v["texto"] for v in ler(base, "SELECT texto FROM atendimento.parceria_versoes")] == [PARCERIA_NOVA]
    assert pedir(base, dict(boletim(imagens), pedido_ref="bol-x", parceria_texto="x" * 2001)).status_code == 422


def test_a_onda_prevista_troca_retira_e_vira_envio(base, imagens):
    assert post(base, "/pedido/onda", onda(), cabecalho={}).status_code == 403
    r = post(base, "/pedido/onda", onda(numeros=(SO_CADASTRO, "554799000001"))).json()
    assert r == {"pedido_ref": "PUB-0500", "situacao": "prevista", "clientes": 2}
    r = post(base, "/pedido/onda", onda()).json()                                   # aprovada de novo: troca a lista
    assert r["clientes"] == 1
    assert get(base, "/pedido/onda/PUB-0500").json()["situacao"] == "prevista"
    assert post(base, "/pedido/onda/retirar", {"pedido_ref": "PUB-0500"}).json()["retirada"] is True
    assert get(base, "/pedido/onda/PUB-0500").json()["situacao"] == "retirada"
    post(base, "/pedido/onda", onda())                                             # aprovada outra vez: volta
    d = dict(boletim(imagens), pedido_ref="PUB-0500", boletim_texto=PAGINAS, parceria_texto=PARCERIA_NOVA)
    assert pedir(base, d).status_code == 200                                       # o disparo
    g = get(base, "/pedido/onda/PUB-0500").json()
    assert (g["situacao"], g["boletim_texto"], g["parceria_texto"]) == ("envio", PAGINAS, PARCERIA_NOVA)
    assert post(base, "/pedido/onda/retirar", {"pedido_ref": "PUB-0500"}).json()["retirada"] is False
    assert get(base, "/pedido/onda/NAO-EXISTE").status_code == 404


def test_o_backfill_preenche_o_envio_que_saiu_sem_texto(base, imagens):
    assert pedir(base, boletim(imagens)).status_code == 200                        # saiu antes do #2169
    r = post(base, "/pedido/onda", onda(ref="bol-2")).json()
    assert r["situacao"] == "envio"
    e = ler(base, "SELECT boletim_texto, parceria_texto FROM atendimento.envios")[0]
    assert (e["boletim_texto"], e["parceria_texto"]) == (PAGINAS, PARCERIA_NOVA)
    # rodar de novo nao muda nada (as paginas nao se corrigem por aqui)
    post(base, "/pedido/onda", onda(ref="bol-2", boletim_texto="OUTRA"))
    assert ler(base, "SELECT boletim_texto FROM atendimento.envios")[0]["boletim_texto"] == PAGINAS


def test_d6_a_parceria_se_corrige_e_guarda_a_anterior(base, imagens):
    d = dict(boletim(imagens), boletim_texto=PAGINAS, parceria_texto=PARCERIA_TEXTO)
    assert pedir(base, d).status_code == 200
    r = post(base, "/pedido/parceria", {"pedido_ref": "bol-2", "texto": PARCERIA_NOVA, "por": "maicon"})
    assert r.json() == {"pedido_ref": "bol-2", "mudou": True}
    assert ler(base, "SELECT parceria_texto FROM atendimento.envios")[0]["parceria_texto"] == PARCERIA_NOVA
    assert [v["texto"] for v in ler(base, "SELECT texto FROM atendimento.parceria_versoes ORDER BY id")] == \
        [PARCERIA_TEXTO, PARCERIA_NOVA]
    assert post(base, "/pedido/parceria", {"pedido_ref": "NAO", "texto": "x"}).status_code == 404


# ── a OlivIA: A, B e C ──────────────────────────────────────────────────────

def test_chave_desligada_e_como_hoje_o_arquivo(ligada, imagens):
    s, env, numero = mandar(ligada, imagens)   # o pedido sem textos
    with conexao(ligada) as con:
        t = interesse.textos(con, interesse.do_boletim(con, numero, QUINTA_10H + timedelta(hours=1)))
    assert t["caso"] == "arquivo" and t["parceria"] == PARCERIA_TEXTO


def test_caso_a_o_toque_manda_a_parceria_do_envio(ligada, imagens):
    assert pedir(ligada, dict(boletim(imagens), boletim_texto=PAGINAS, parceria_texto=PARCERIA_NOVA)).status_code == 200
    chave(ligada)
    s, env, numero = mandar(ligada, imagens)
    tocar(ligada, s, env, numero)
    assert s.enviadas[-1][2] == PARCERIA_NOVA                                     # e nao a do arquivo
    ia = IAFalsa()
    ia.conversa = [{"texto": "Oi, João!"}]
    escrever(ligada, s, env, numero, "como está a aveia?", ia)
    extra = ia.chamadas[0]["extra"]
    assert PARCERIA_NOVA in extra and PAGINAS in extra and PARCERIA_TEXTO not in extra
    assert O.NAO_PROMETA.strip() not in extra


def test_caso_a_sem_texto_vira_c_e_o_segundo_toque_nao_repete_o_bloco(ligada, imagens):
    s, env, numero = mandar(ligada, imagens)   # o envio sem textos
    post(ligada, "/pedido/onda", onda(ref="outra", numeros=("554799000009",)))     # ha parceria em alguma onda
    chave(ligada)
    tocar(ligada, s, env, numero)
    antes = len(s.enviadas)
    tocar(ligada, s, env, numero, agora=QUINTA_10H + timedelta(hours=1, minutes=5), wamid="wamid.toque2")
    assert [x[0] for x in s.enviadas[antes:]] == ["texto"]                         # o DE_NOVO, e nao o bloco inteiro
    with conexao(ligada) as con:
        assert interesse.textos(con, interesse.do_boletim(con, numero, QUINTA_10H + timedelta(hours=2)))["caso"] == "C"


def test_caso_b_o_cliente_do_cadastro_na_onda_prevista_sem_promessa(sempre, imagens):   # noqa: F811
    na_agenda(sempre, SO_CADASTRO)
    post(sempre, "/pedido/onda", onda())
    chave(sempre)
    with conexao(sempre) as con:
        d = interesse.do_cadastro(con, SO_CADASTRO, AGORA)
        t = interesse.textos(con, d)
        fatos = O._fatos_do_cadastro(d, None, con)
    assert (t["caso"], t["boletim"], t["parceria"], t["recebeu"]) == ("B", PAGINAS, PARCERIA_NOVA, False)
    assert PAGINAS in fatos and PARCERIA_NOVA in fatos and O.NAO_PROMETA.strip() in fatos
    assert "como você viu" in fatos   # a nota de quem pode nao ter recebido (o "nao diga")


def test_caso_c_fora_da_lista_sem_boletim_nem_parceria(sempre):   # noqa: F811
    na_agenda(sempre, SO_CADASTRO)
    post(sempre, "/pedido/onda", onda(numeros=("554799000009",)))
    chave(sempre)
    with conexao(sempre) as con:
        d = interesse.do_cadastro(con, SO_CADASTRO, AGORA)
        fatos = O._fatos_do_cadastro(d, None, con)
    assert PAGINAS not in fatos and PARCERIA_NOVA not in fatos and "BOLETIM DE SAFRA DA VEZ" not in fatos
    post(sempre, "/pedido/onda", onda(numeros=(SO_CADASTRO,)))                     # entrou na lista
    post(sempre, "/pedido/onda/retirar", {"pedido_ref": "PUB-0500"})               # e a onda foi recusada
    with conexao(sempre) as con:
        assert interesse.textos(con, d)["caso"] == "C"


def test_a_trava_da_carteira_com_a_chave_ligada_e_a_parceria_das_ondas(ligada):
    chave(ligada)
    with conexao(ligada) as con:
        assert interesse.atende(con) is False                                      # nenhuma onda ainda
    post(ligada, "/pedido/onda", onda())
    with conexao(ligada) as con:
        assert interesse.atende(con) is True
        assert com_nove(SO_CADASTRO) == ler(ligada, "SELECT whatsapp FROM atendimento.ondas_previstas_clientes")[0]["whatsapp"]
