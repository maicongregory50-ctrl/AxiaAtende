"""#2445: o banner do frete liberado vai ao WhatsApp do destino Logistica -- a migracao 090, a volta das TELAS (busca,
PNG, cancelamento, estado de volta), o RECEPCIONISTA (imagem com a legenda, so na janela; fechada, espera) e a chave.
Spec e plano: C:\\AxiaGestao\\docs\\specs\\2026-12-07-fretes-banner-do-frete-liberado*.md, passo 14."""
from datetime import datetime, timedelta, timezone

import pytest

from backend import chaves, erp, logistica_erp
from backend.banco import conexao
from tests.saida_falsa import SaidaFalsa
from tests.test_logistica_erp import AGORA, BENEDITO, _falou, ligado  # noqa: F401

PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32
PEDIDO = {"id": 41, "numero": "FRT-2026-0189", "referencia": "carga 189",
          "legenda": "Carga 189 liberada. É só encaminhar.", "arquivo": "FRT-2026-0189-banner.png"}


class ErpFalso:
    def __init__(self, pendentes=(), png=PNG):
        self.pendentes, self.png, self.estados, self.baixados = list(pendentes), png, [], []

    def buscar(self, cfg, token):
        return self.pendentes

    def baixar(self, cfg, token, pedido_id):
        self.baixados.append(pedido_id)
        return self.png

    def devolver(self, cfg, token, pedido_id, estado, motivo="", wamid=""):
        self.estados.append((pedido_id, estado, motivo, wamid))


def _destino(cfg):
    with conexao(cfg) as con:
        return logistica_erp.destino(con)


def _volta(cfg, e):
    return logistica_erp.volta_dos_banners(cfg, "t", _destino(cfg), buscar=e.buscar, baixar=e.baixar, devolver=e.devolver)


def _ligar(cfg, ligar=True):
    with conexao(cfg) as con:
        con.execute("UPDATE atendimento.ajustes SET valor = %s::jsonb WHERE chave = %s",
                    ("true" if ligar else "false", logistica_erp.AJUSTE_BANNER))


def _linhas(cfg):
    with conexao(cfg) as con:
        return con.execute("SELECT * FROM atendimento.banners_frete ORDER BY id").fetchall()


def _mandar(cfg, s, agora=AGORA):
    with conexao(cfg) as con:
        return logistica_erp.mandar_banners(con, s, agora)


def test_a_chave_nasce_desligada_e_tem_ficha(cfg):
    with conexao(cfg) as con:
        assert not logistica_erp.banner_ligado(con)
    f = chaves.ficha(logistica_erp.AJUSTE_BANNER)
    assert f is not None and f.nasce_na == "090" and f.chamado == "#2445"
    assert logistica_erp.AJUSTE_BANNER in chaves.REQUISITOS


def test_a_volta_grava_o_png_e_a_linha(ligado):
    e = ErpFalso([PEDIDO])
    assert _volta(ligado, e)["novos"] == 1
    (b,) = _linhas(ligado)
    assert b["frete_numero"] == "FRT-2026-0189" and b["legenda"] == PEDIDO["legenda"]
    assert b["para_whatsapp"] == BENEDITO and open(b["arquivo"], "rb").read() == PNG
    assert _volta(ligado, e)["novos"] == 0                       # a mesma volta de novo nao duplica


def test_o_recepcionista_manda_a_imagem_so_com_a_janela_e_espera_fechada(ligado):
    _ligar(ligado)
    _volta(ligado, ErpFalso([PEDIDO]))
    s = SaidaFalsa()
    assert _mandar(ligado, s) == 0                                # janela fechada: espera, sem erro
    (b,) = _linhas(ligado)
    assert b["erro"] == "" and b["enviado_em"] is None
    _falou(ligado, AGORA - timedelta(hours=1))
    assert _mandar(ligado, s) == 1
    (img,) = [x for x in s.enviadas if x[0] == "imagem"]
    assert img[1] == BENEDITO and img[2] == PNG and s.legendas[-1] == "Carga 189 liberada. É só encaminhar."
    e = ErpFalso([PEDIDO])
    _volta(ligado, e)
    assert e.estados and e.estados[0][:2] == (41, "ENVIADO")


def test_desligada_o_recepcionista_nao_manda(ligado):
    _volta(ligado, ErpFalso([PEDIDO]))
    _falou(ligado, AGORA - timedelta(hours=1))
    assert _mandar(ligado, SaidaFalsa()) == 0


def test_o_pedido_que_o_erp_cancelou_nao_sai(ligado):
    _ligar(ligado)
    _volta(ligado, ErpFalso([PEDIDO]))
    r = _volta(ligado, ErpFalso([]))                               # a liberacao foi retirada no ERP
    assert r["cancelados"] == 1
    _falou(ligado, AGORA - timedelta(hours=1))
    assert _mandar(ligado, SaidaFalsa()) == 0


def test_erp_fora_tenta_na_proxima(ligado):
    class Fora(ErpFalso):
        def baixar(self, cfg, token, pedido_id):
            raise erp.ErpIndisponivel("o ERP não respondeu")
    assert _volta(ligado, Fora([PEDIDO]))["novos"] == 0
    assert _linhas(ligado) == []


def test_sem_destino_vira_erro_e_volta_falhou(cfg, tmp_path):
    from dataclasses import replace
    c = replace(cfg, erp_segredo="segredo-de-teste", envios_pasta=tmp_path / "envios")
    with conexao(c) as con:   # o banco de teste nasce com um destino da Logistica: tira-lo
        con.execute("UPDATE atendimento.destinos SET ativo = false")
    _volta(c, ErpFalso([PEDIDO]))
    (b,) = _linhas(c)
    assert "Não há destino" in b["erro"]
    e = ErpFalso([PEDIDO])
    _volta(c, e)
    assert e.estados[0][:2] == (41, "FALHOU")
