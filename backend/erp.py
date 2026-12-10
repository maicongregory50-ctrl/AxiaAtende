"""A leitura do cadastro no ERP, pela porta de agente. #969.

`POST /auth/agente` (o agente ATENDIMENTO, fase551, com o segredo de `.env.secrets`) e
`GET /atendimento/agenda` (STK.R): numero, codigo, nome, papeis e contato de cada cadastro com
celular valido. Molde: `C:\\AxiaMarketing\\backend\\erp.py`.

SO O PROCESSO DAS TELAS le o ERP: o recepcionista, que a internet alcanca, nunca carrega este
segredo (config.py). SEM A CHAVE, NEM TENTA. O segredo nunca entra em mensagem, `repr` nem log.
"""
import json
import unicodedata
import urllib.error
import urllib.request

TEMPO = 30


class ErpIndisponivel(RuntimeError):
    pass


def _pedir(url: str, corpo: dict | None = None, token: str = "", metodo: str | None = None) -> dict:
    dados = json.dumps(corpo).encode() if corpo is not None else None
    pedido = urllib.request.Request(url, data=dados, method=metodo or ("POST" if corpo is not None else "GET"))
    pedido.add_header("Accept", "application/json")
    if dados is not None:
        pedido.add_header("Content-Type", "application/json")
    if token:
        pedido.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(pedido, timeout=TEMPO) as r:   # noqa: S310 -- URL da config
        return json.loads(r.read().decode("utf-8"))


def agenda(cfg) -> list[dict]:
    """As linhas da agenda. Fora do ar, recusa ou resposta estranha: `ErpIndisponivel`, com o
    motivo em portugues e sem o segredo."""
    if not cfg.erp_agente or not cfg.erp_segredo:
        raise ErpIndisponivel("a leitura do cadastro não está ligada")
    base = cfg.erp_url.rstrip("/")
    try:
        token = _pedir(base + "/auth/agente", {"agente": cfg.erp_agente, "segredo": cfg.erp_segredo,
                                               "minutos": 5})["access_token"]
        return _pedir(base + "/atendimento/agenda", token=token)["linhas"]
    except urllib.error.HTTPError as e:
        motivo = {401: "o ERP recusou o agente (segredo)", 403: "o agente está sem permissão ou desligado"}
        raise ErpIndisponivel(motivo.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    except (KeyError, ValueError, TypeError):
        raise ErpIndisponivel("o ERP respondeu algo que não é a agenda") from None


def empurrar_eventos(cfg, eventos: list[dict]) -> dict:
    """#1090: empurra ao Relacionamento do ERP o estado de cada mensagem enviada a um cliente, pelo
    MESMO agente e o MESMO segredo da agenda (CRM.EVT.W, fase575). O ERP e idempotente: o mesmo lote
    duas vezes nao duplica, e o estado so avanca. Fora do ar ou recusa: `ErpIndisponivel`."""
    if not cfg.erp_agente or not cfg.erp_segredo:
        raise ErpIndisponivel("a ligação com o ERP não está ligada")
    base = cfg.erp_url.rstrip("/")
    try:
        token = _pedir(base + "/auth/agente", {"agente": cfg.erp_agente, "segredo": cfg.erp_segredo,
                                               "minutos": 5})["access_token"]
        return _pedir(base + "/relacionamento/eventos-envio", {"eventos": eventos}, token=token)
    except urllib.error.HTTPError as e:
        motivo = {401: "o ERP recusou o agente (segredo)", 403: "o agente está sem a permissão CRM.EVT.W",
                  404: "o ERP ainda não tem o Relacionamento"}
        raise ErpIndisponivel(motivo.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    except (KeyError, ValueError, TypeError):
        raise ErpIndisponivel("o ERP respondeu algo inesperado") from None


def retomadas(cfg, depois: int) -> list[dict]:
    """#1193: as retomadas que uma pessoa registrou no Relacionamento do ERP depois de falar com o
    cliente, com id maior que `depois` (ate 200 por vez). O MESMO agente e o MESMO segredo dos eventos
    (CRM.EVT.W). Fora do ar ou recusa: `ErpIndisponivel`."""
    if not cfg.erp_agente or not cfg.erp_segredo:
        raise ErpIndisponivel("a ligação com o ERP não está ligada")
    base = cfg.erp_url.rstrip("/")
    try:
        token = _pedir(base + "/auth/agente", {"agente": cfg.erp_agente, "segredo": cfg.erp_segredo,
                                               "minutos": 5})["access_token"]
        return _pedir(base + "/relacionamento/retomadas?depois=%d" % int(depois), token=token)["retomadas"]
    except urllib.error.HTTPError as e:
        motivo = {401: "o ERP recusou o agente (segredo)", 403: "o agente está sem a permissão CRM.EVT.W",
                  404: "o ERP ainda não tem as retomadas (#1193)"}
        raise ErpIndisponivel(motivo.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    except (KeyError, ValueError, TypeError):
        raise ErpIndisponivel("o ERP respondeu algo que não são as retomadas") from None


# ── #1090 etapa 3: "Meus clientes" (CRM.WPP, fase586 do ERP) ──────────────────────────────────────

class ErpRecusou(ValueError):
    """O ERP leu o registro e recusou, com a frase da tela (422/403/404). Nao adianta mandar de novo."""


def _token(cfg) -> str:
    base = cfg.erp_url.rstrip("/")
    return _pedir(base + "/auth/agente", {"agente": cfg.erp_agente, "segredo": cfg.erp_segredo,
                                         "minutos": 5})["access_token"]


def _frase(e: urllib.error.HTTPError) -> str:
    try:
        d = json.loads(e.read().decode("utf-8")).get("detail")
        return d if isinstance(d, str) else "o ERP recusou (%d)" % e.code
    except Exception:   # noqa: BLE001 -- sem corpo legivel, o codigo
        return "o ERP recusou (%d)" % e.code


def fila_do_consultor(cfg, comercial_id: int, limite: int = 60) -> dict:
    """A fila do consultor com a ficha de cada cliente. Fora do ar ou sem permissao: `ErpIndisponivel`."""
    if not cfg.erp_agente or not cfg.erp_segredo:
        raise ErpIndisponivel("a ligação com o ERP não está ligada")
    base = cfg.erp_url.rstrip("/")
    try:
        return _pedir(base + "/relacionamento/agente/fila?comercial=%d&limite=%d" % (int(comercial_id), int(limite)),
                      token=_token(cfg))
    except urllib.error.HTTPError as e:
        motivo = {401: "o ERP recusou o agente (segredo)", 403: "o agente está sem a permissão CRM.WPP",
                  404: _frase(e)}
        raise ErpIndisponivel(motivo.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    except (KeyError, ValueError, TypeError):
        raise ErpIndisponivel("o ERP respondeu algo inesperado") from None


def registrar_contato(cfg, corpo: dict) -> dict:
    """Grava no Relacionamento o contato que o consultor conferiu. 422/403/404: `ErpRecusou` com a frase;
    fora do ar, 401 ou sem a permissao: `ErpIndisponivel` (tenta de novo depois)."""
    if not cfg.erp_agente or not cfg.erp_segredo:
        raise ErpIndisponivel("a ligação com o ERP não está ligada")
    base = cfg.erp_url.rstrip("/")
    try:
        token = _token(cfg)
    except urllib.error.HTTPError as e:
        raise ErpIndisponivel("o ERP recusou o agente (%d)" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError, KeyError, ValueError, TypeError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    try:
        return _pedir(base + "/relacionamento/agente/contatos", corpo, token=token)
    except urllib.error.HTTPError as e:
        if e.code in (403, 404, 422):
            frase = _frase(e)
            if "permiss" in frase.lower() or "atividade" in frase.lower():
                raise ErpIndisponivel(frase) from None   # "Atividade CRM.WPP nao atribuida": espera o dono
            raise ErpRecusou(frase) from None
        raise ErpIndisponivel("o ERP respondeu %d" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    except (KeyError, ValueError, TypeError):
        raise ErpIndisponivel("o ERP respondeu algo inesperado") from None


# ── #1128: o pedido de CT-e da Logistica (LOG.CTE, fase609 do ERP) ────────────────────────────────

def _baixar(url: str, token: str) -> bytes:
    pedido = urllib.request.Request(url, method="GET")
    pedido.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(pedido, timeout=60) as r:   # noqa: S310 -- URL da config
        return r.read()


def logistica(cfg, janela: dict) -> dict:
    """Uma ida ao ERP com um token so: informa a janela de 24 h do destino da Logistica e traz os pedidos
    de CT-e pendentes. Devolve {"pendentes": [...], "token": ...} (o token serve as fichas e aos estados
    desta mesma volta, e nunca sai daqui). Fora do ar ou recusa: `ErpIndisponivel`."""
    if not cfg.erp_agente or not cfg.erp_segredo:
        raise ErpIndisponivel("a ligação com o ERP não está ligada")
    base = cfg.erp_url.rstrip("/")
    try:
        token = _token(cfg)
        _pedir(base + "/logistica/agente/janela", janela, token=token)
        return {"pendentes": _pedir(base + "/logistica/agente/pendentes", token=token), "token": token}
    except urllib.error.HTTPError as e:
        motivo = {401: "o ERP recusou o agente (segredo)", 403: "o agente está sem a permissão LOG.CTE",
                  404: "o ERP ainda não tem a Logística (#1128)"}
        raise ErpIndisponivel(motivo.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    except (KeyError, ValueError, TypeError):
        raise ErpIndisponivel("o ERP respondeu algo inesperado") from None


def ficha_do_frete(cfg, token: str, frete_id: int) -> bytes:
    """O PDF da ficha do frete. Erro: `ErpIndisponivel`."""
    try:
        return _baixar(cfg.erp_url.rstrip("/") + "/logistica/agente/fretes/%d/ficha.pdf" % int(frete_id), token)
    except urllib.error.HTTPError as e:
        raise ErpIndisponivel("a ficha não veio (%d)" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None


def estado_do_pedido(cfg, token: str, pedido_id: int, estado: str, motivo: str = "", wamid: str = "") -> None:
    """Devolve ao ERP ENVIADO (com o wamid) ou FALHOU (com o motivo, em portugues). 404 = ja respondido."""
    corpo = {"estado": estado, "motivo": motivo[:500] or None, "ref_externa": wamid[:120] or None}
    try:
        _pedir(cfg.erp_url.rstrip("/") + "/logistica/agente/pedidos/%d/estado" % int(pedido_id), corpo, token=token)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return
        raise ErpIndisponivel("o ERP respondeu %d" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None


# ── #2445: o banner do frete liberado (LOG.CTE, o mesmo token da volta da Logistica) ──────────────────────

def banners_pendentes(cfg, token: str) -> list[dict]:
    """Os pedidos de envio do banner pendentes no ERP: [{"id", "numero", "referencia", "legenda", "arquivo"}]."""
    try:
        r = _pedir(cfg.erp_url.rstrip("/") + "/logistica/agente/banners-pendentes", token=token)
    except urllib.error.HTTPError as e:
        motivo = {403: "o agente está sem a permissão LOG.CTE", 404: "o ERP ainda não tem o banner do frete (#2445)"}
        raise ErpIndisponivel(motivo.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    except ValueError:
        raise ErpIndisponivel("o ERP respondeu algo inesperado") from None
    if not isinstance(r, list):
        raise ErpIndisponivel("o ERP respondeu algo inesperado")
    return r


def banner_png(cfg, token: str, pedido_id: int) -> bytes | None:
    """O PNG do banner, gerado pelo ERP na hora. None: o pedido nao esta mais pendente (404). Erro: ErpIndisponivel."""
    try:
        dados = _baixar(cfg.erp_url.rstrip("/") + "/logistica/agente/banners/%d/banner.png" % int(pedido_id), token)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise ErpIndisponivel("o banner não veio (%d)" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    if not dados.startswith(b"\x89PNG"):
        raise ErpIndisponivel("o ERP respondeu algo que não é imagem")
    return dados


def estado_do_banner(cfg, token: str, pedido_id: int, estado: str, motivo: str = "", wamid: str = "") -> None:
    """Devolve ao ERP ENVIADO (com o wamid) ou FALHOU (com o motivo). 404 = ja respondido ou cancelado."""
    corpo = {"estado": estado, "motivo": motivo[:500] or None, "ref_externa": wamid[:120] or None}
    try:
        _pedir(cfg.erp_url.rstrip("/") + "/logistica/agente/banners/%d/estado" % int(pedido_id), corpo, token=token)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return
        raise ErpIndisponivel("o ERP respondeu %d" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None


def conferir_banner(cfg) -> str:
    """A conferencia de quem liga `logistica.envia_banner`: o token e a lista. "" se a porta respondeu."""
    try:
        banners_pendentes(cfg, token_do_relatorio(cfg))
    except ErpIndisponivel as e:
        return str(e)
    return ""


def auditoria_pendentes(cfg) -> dict:
    """#350: os avisos de auditoria de estoque vencida que o ERP deixou PENDENTE, num token so.
    Devolve {"pendentes": [{"id", "partes": [filial, ultima lista]}], "token": ...}."""
    if not cfg.erp_agente or not cfg.erp_segredo:
        raise ErpIndisponivel("a ligação com o ERP não está ligada")
    base = cfg.erp_url.rstrip("/")
    try:
        token = _token(cfg)
        return {"pendentes": _pedir(base + "/relatorios/auditoria-estoque/agente/pendentes", token=token),
                "token": token}
    except urllib.error.HTTPError as e:
        motivo = {401: "o ERP recusou o agente (segredo)", 403: "o agente está sem a permissão AUD.AVISO",
                  404: "o ERP ainda não tem a auditoria de estoque (#350)"}
        raise ErpIndisponivel(motivo.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    except (KeyError, ValueError, TypeError):
        raise ErpIndisponivel("o ERP respondeu algo inesperado") from None


def estado_do_aviso_auditoria(cfg, token: str, aviso_id: int, estado: str, motivo: str = "", wamid: str = "") -> None:
    """Devolve ao ERP ENVIADO ou FALHOU do aviso da auditoria. 404 = ja respondido."""
    corpo = {"estado": estado, "motivo": motivo[:500] or None, "ref_externa": wamid[:120] or None}
    try:
        _pedir(cfg.erp_url.rstrip("/") + "/relatorios/auditoria-estoque/agente/avisos/%d/estado" % int(aviso_id),
               corpo, token=token)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return
        raise ErpIndisponivel("o ERP respondeu %d" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None



# ── #1337: o aviso de API externa recusando (#1280 no ERP), na mesma atividade AUD.AVISO ─────────

def integracoes_pendentes(cfg) -> dict:
    """Os avisos de API externa recusando que o ERP deixou PENDENTE, num token so, no MESMO formato da
    auditoria -- {"pendentes": [{"id", "partes": [texto]}], "token"} --, para o canal nao saber do ERP.
    O texto vem pronto de la (fonte, motivo e o chamado que nasceu); aqui nao se remonta."""
    if not cfg.erp_agente or not cfg.erp_segredo:
        raise ErpIndisponivel("a ligação com o ERP não está ligada")
    base = cfg.erp_url.rstrip("/")
    try:
        token = _token(cfg)
        r = _pedir(base + "/atendimento/integracoes-avisos", token=token)
        return {"pendentes": [{"id": int(a["id"]), "partes": [str(a["texto"])]} for a in r["avisos"]],
                "token": token}
    except urllib.error.HTTPError as e:
        motivo = {401: "o ERP recusou o agente (segredo)", 403: "o agente está sem a permissão AUD.AVISO",
                  404: "o ERP ainda não tem o aviso de API externa (#1280)"}
        raise ErpIndisponivel(motivo.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    except (KeyError, ValueError, TypeError):
        raise ErpIndisponivel("o ERP respondeu algo inesperado") from None


def estado_do_aviso_integracao(cfg, token: str, aviso_id: int, estado: str, motivo: str = "", wamid: str = "") -> None:
    """Devolve ao ERP ENVIADO ou FALHOU do aviso de integracao. 409 (e 404) = ja respondido: nao e erro,
    e o mesmo papel do 404 da auditoria."""
    corpo = {"estado": estado, "motivo": motivo[:500] or None, "ref_externa": wamid[:120] or None}
    try:
        _pedir(cfg.erp_url.rstrip("/") + "/atendimento/integracoes-avisos/%d" % int(aviso_id),
               corpo, token=token, metodo="PATCH")
    except urllib.error.HTTPError as e:
        if e.code in (404, 409):
            return
        if e.code == 403:
            raise ErpIndisponivel("o agente está sem a permissão AUD.AVISO") from None
        raise ErpIndisponivel("o ERP respondeu %d" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None


# ── #1222: o chamado no WhatsApp (as rotas /demandas/whatsapp do ERP, atividade SUP.WPP) ─────────

class ErpRecusou(ErpIndisponivel):
    """O ERP respondeu, e disse nao (403 numero errado, 400 o chamado nao esta na entrega). Nao adianta
    tentar de novo: a mensagem fica com o erro."""


def _whatsapp(url: str, corpo: dict | None, token: str) -> dict:
    try:
        return _pedir(url, corpo, token=token)
    except urllib.error.HTTPError as e:
        if e.code in (400, 403, 404, 422):
            try:
                detalhe = json.loads(e.read().decode("utf-8")).get("detail")
            except Exception:  # noqa: BLE001
                detalhe = None
            raise ErpRecusou(str(detalhe or "o ERP recusou (%d)" % e.code)[:300]) from None
        motivo = {401: "o ERP recusou o agente (segredo)"}
        raise ErpIndisponivel(motivo.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    except (KeyError, ValueError, TypeError):
        raise ErpIndisponivel("o ERP respondeu algo inesperado") from None


# ── #1276: as aprovações no WhatsApp (a rota /pedidos/whatsapp/aprovacoes do ERP, atividade APR.WPP) ──

def aprovacoes(cfg) -> list[dict]:
    """Os pedidos que esperam aprovação, uma linha por pedido × etapa × quem recebe o aviso. A lista É o
    estado: o pedido que some dela foi decidido (ou cancelado), e o aviso que ainda não saiu cai."""
    if not cfg.erp_agente or not cfg.erp_segredo:
        raise ErpIndisponivel("a ligação com o ERP não está ligada")
    try:
        token = _token(cfg)
    except urllib.error.HTTPError:
        raise ErpIndisponivel("o ERP recusou o agente (segredo)") from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    return _whatsapp(cfg.erp_url.rstrip("/") + "/pedidos/whatsapp/aprovacoes", None, token)["linhas"]


def chamados_saida(cfg, depois: int | None) -> dict:
    """O que chegou aos autores depois do evento `depois`, num token so. Sem `depois`, so o cursor."""
    if not cfg.erp_agente or not cfg.erp_segredo:
        raise ErpIndisponivel("a ligação com o ERP não está ligada")
    base = cfg.erp_url.rstrip("/") + "/demandas/whatsapp"
    try:
        token = _token(cfg)
    except urllib.error.HTTPError:
        raise ErpIndisponivel("o ERP recusou o agente (segredo)") from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    r = _whatsapp(base + "/saida" + ("" if depois is None else "?depois=%d" % int(depois)), None, token)
    return {"linhas": r["linhas"], "cursor": r["cursor"], "token": token}


def chamados_estado(cfg, token: str, ids: list[int]) -> list[dict]:
    if not ids:
        return []
    url = cfg.erp_url.rstrip("/") + "/demandas/whatsapp/estado?ids=" + ",".join(str(int(i)) for i in ids)
    return _whatsapp(url, None, token)["demandas"]


def chamado_anexo(cfg, token: str, anexo_id: int) -> bytes:
    """#1381: o arquivo que vai junto da resposta do chamado. So o ja ligado a um evento existe la."""
    try:
        return _baixar(cfg.erp_url.rstrip("/") + "/demandas/whatsapp/anexos/%d" % int(anexo_id), token)
    except urllib.error.HTTPError as e:
        if e.code in (400, 403, 404):   # recusa que nao muda tentando de novo
            raise ErpRecusou("o anexo %d: o ERP recusou (%d)" % (int(anexo_id), e.code)) from None
        raise ErpIndisponivel("o anexo %d: o ERP respondeu %d" % (int(anexo_id), e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu ao baixar o anexo") from None


def chamado_resposta(cfg, token: str, demanda_id: int, numero: str, texto: str,
                     anexo_ids: list[int] | None = None) -> int | None:
    """O comentario do autor. #1528: com `anexo_ids`, os arquivos da rajada vao ligados a ele, na mesma
    transacao do ERP. Devolve o evento gravado (a confirmacao a pessoa so sai com ele)."""
    corpo = {"numero": numero, "texto": texto}
    if anexo_ids:
        corpo["anexo_ids"] = [int(i) for i in anexo_ids]
    r = _whatsapp(cfg.erp_url.rstrip("/") + "/demandas/whatsapp/%d/resposta" % int(demanda_id), corpo, token)
    return (r or {}).get("evento_id") if isinstance(r, dict) else None


class ArquivoRecusado(ErpRecusou):
    """#1528: o ERP leu o arquivo e disse nao, com o motivo da lista fechada e a frase para a pessoa."""

    def __init__(self, motivo: str, texto: str):
        super().__init__("%s: %s" % (motivo, texto))
        self.motivo, self.texto = motivo, texto


class SemAntivirus(ErpIndisponivel):
    """#1528: o ERP nao conseguiu passar o arquivo pelo antivirus (falha fechada). O defeito e NOSSO, nao
    do arquivo: a copia fica no transito e se tenta de novo (D4, regra 3)."""

    def __init__(self, texto: str):
        super().__init__("antivirus_indisponivel: %s" % texto)
        self.motivo, self.texto = "antivirus_indisponivel", texto


def chamado_arquivo(cfg, token: str, demanda_id: int, numero: str, caminho: str, nome: str) -> dict:
    """#1528: o arquivo que a pessoa devolveu vai a POST /demandas/whatsapp/{id}/arquivo (multipart). O ERP
    aplica as regras do conteudo e o antivirus e guarda SEM ligar: devolve {anexo_id, ...}. Recusa:
    `ArquivoRecusado`; antivirus fora: `SemAntivirus`; ERP fora: `ErpIndisponivel`."""
    import uuid as _uuid
    from pathlib import Path as _Path
    dados = _Path(caminho).read_bytes()
    limite = _uuid.uuid4().hex
    nome_limpo = "".join(c for c in (nome or "arquivo") if c.isprintable() and c not in '"\\')[:200] or "arquivo"
    crlf = "\r\n"
    corpo = b"".join([
        ("--" + limite + crlf + 'Content-Disposition: form-data; name="numero"' + crlf + crlf + numero + crlf).encode(),
        ("--" + limite + crlf + 'Content-Disposition: form-data; name="file"; filename="' + nome_limpo + '"' + crlf
         + "Content-Type: application/octet-stream" + crlf + crlf).encode("utf-8"),
        dados, (crlf + "--" + limite + "--" + crlf).encode()])
    url = cfg.erp_url.rstrip("/") + "/demandas/whatsapp/%d/arquivo" % int(demanda_id)
    pedido = urllib.request.Request(url, data=corpo, method="POST")
    pedido.add_header("Accept", "application/json")
    pedido.add_header("Content-Type", "multipart/form-data; boundary=" + limite)
    pedido.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(pedido, timeout=150) as r:   # noqa: S310 -- URL da config; o antivirus leva ate 60 s
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            d = json.loads(e.read().decode("utf-8"))
        except Exception:  # noqa: BLE001
            d = None
        if isinstance(d, dict) and d.get("motivo"):
            if d["motivo"] == "antivirus_indisponivel":
                raise SemAntivirus(str(d.get("texto") or "")) from None
            raise ArquivoRecusado(str(d["motivo"]), str(d.get("texto") or "")[:300]) from None
        if e.code in (400, 403, 404, 422):
            raise ErpRecusou("o ERP recusou o arquivo (%d)" % e.code) from None
        raise ErpIndisponivel("o ERP respondeu %d ao arquivo" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu ao arquivo") from None


def boleto_recebido(cfg, token: str, numero: str, caminho: str, nome: str, encaminhado_por: str | None = None) -> dict:
    """#1952: o PDF que quem e de fora mandou vai a POST /boletos-recebidos/whatsapp (multipart, atividade
    BREC.WPP). O ERP aplica o antivirus e a conferencia de conteudo, le POR CODIGO e devolve o veredito:
    {id, veredito: boleto|nao_lido|descartado, valor, vencimento, duplicado}. Recusa: `ArquivoRecusado`;
    antivirus fora: `SemAntivirus`; ERP fora: `ErpIndisponivel`."""
    import uuid as _uuid
    from pathlib import Path as _Path
    dados = _Path(caminho).read_bytes()
    limite = _uuid.uuid4().hex
    nome_limpo = "".join(c for c in (nome or "boleto.pdf") if c.isprintable() and c not in '"\\')[:200] or "boleto.pdf"
    crlf = "\r\n"
    # #2052 (D12): o nome de quem e da casa que encaminhou; ausente = de fora, como antes
    quem = ("--" + limite + crlf + 'Content-Disposition: form-data; name="encaminhado_por"' + crlf + crlf
            + " ".join(encaminhado_por.split())[:120] + crlf).encode("utf-8") if encaminhado_por else b""
    corpo = b"".join([
        ("--" + limite + crlf + 'Content-Disposition: form-data; name="numero"' + crlf + crlf + numero + crlf).encode(),
        quem,
        ("--" + limite + crlf + 'Content-Disposition: form-data; name="arquivo"; filename="' + nome_limpo + '"' + crlf
         + "Content-Type: application/pdf" + crlf + crlf).encode("utf-8"),
        dados, (crlf + "--" + limite + "--" + crlf).encode()])
    pedido = urllib.request.Request(cfg.erp_url.rstrip("/") + "/boletos-recebidos/whatsapp", data=corpo, method="POST")
    pedido.add_header("Accept", "application/json")
    pedido.add_header("Content-Type", "multipart/form-data; boundary=" + limite)
    pedido.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(pedido, timeout=150) as r:   # noqa: S310 -- URL da config; o antivirus leva ate 60 s
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            d = json.loads(e.read().decode("utf-8"))
        except Exception:  # noqa: BLE001
            d = None
        if isinstance(d, dict) and d.get("motivo"):
            if d["motivo"] == "antivirus_indisponivel":
                raise SemAntivirus(str(d.get("texto") or "")) from None
            raise ArquivoRecusado(str(d["motivo"]), str(d.get("texto") or "")[:300]) from None
        if e.code in (400, 403, 404, 422):
            raise ErpRecusou("o ERP recusou o boleto (%d)" % e.code) from None
        raise ErpIndisponivel("o ERP respondeu %d ao boleto" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu ao boleto") from None


def chamado_validar(cfg, token: str, demanda_id: int, numero: str, resultado: str, motivo: str | None) -> None:
    _whatsapp(cfg.erp_url.rstrip("/") + "/demandas/whatsapp/%d/validar" % int(demanda_id),
              {"numero": numero, "resultado": resultado, "motivo": motivo}, token)


# ── #1542: o termo de reprovacao de lote (as rotas /campo/agente/reprovacoes do ERP, atividade QUA.TRM) ──

def termos_reprovacao(cfg) -> dict:
    """Os pedidos de envio PENDENTES, num token so. {"pendentes": [...], "token": ...}."""
    if not cfg.erp_agente or not cfg.erp_segredo:
        raise ErpIndisponivel("a ligação com o ERP não está ligada")
    try:
        token = _token(cfg)
        return {"pendentes": _pedir(cfg.erp_url.rstrip("/") + "/campo/agente/reprovacoes/pendentes", token=token),
                "token": token}
    except urllib.error.HTTPError as e:
        motivo = {401: "o ERP recusou o agente (segredo)", 403: "o agente está sem a permissão QUA.TRM",
                  404: "o ERP ainda não tem o envio do termo (#1542)"}
        raise ErpIndisponivel(motivo.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    except (KeyError, ValueError, TypeError):
        raise ErpIndisponivel("o ERP respondeu algo inesperado") from None


def termo_pdf(cfg, token: str, termo_id: int) -> bytes:
    try:
        return _baixar(cfg.erp_url.rstrip("/") + "/campo/agente/reprovacoes/%d/termo.pdf" % int(termo_id), token)
    except urllib.error.HTTPError as e:
        raise ErpIndisponivel("o termo não veio (%d)" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None


def estado_do_termo(cfg, token: str, envio_id: int, estado: str, motivo: str = "", wamid: str = "") -> None:
    """ENVIADO, ENTREGUE, LIDO ou FALHOU. 404 = o pedido nao existe mais (nada a fazer)."""
    corpo = {"estado": estado, "motivo": (motivo or "")[:500] or None, "ref_externa": (wamid or "")[:120] or None}
    try:
        _pedir(cfg.erp_url.rstrip("/") + "/campo/agente/reprovacoes/envios/%d/estado" % int(envio_id), corpo, token=token)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return
        raise ErpIndisponivel("o ERP respondeu %d" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None


def ciencia_do_termo(cfg, token: str, envio_id: int, numero: str, quando: str, wamid: str = "") -> dict:
    """O toque em "Recebi e estou ciente". 400/422 = o ERP recusou (numero diferente do pedido): ErpRecusou."""
    corpo = {"numero": numero, "quando": quando, "ref_externa": (wamid or "")[:120] or None}
    try:
        return _pedir(cfg.erp_url.rstrip("/") + "/campo/agente/reprovacoes/envios/%d/ciencia" % int(envio_id),
                      corpo, token=token)
    except urllib.error.HTTPError as e:
        if e.code in (400, 422):
            raise ErpRecusou(_frase(e)) from None
        if e.code == 404:
            return {}
        raise ErpIndisponivel("o ERP respondeu %d" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None



# ── #1927: o pedido de venda ao comprador (as rotas /pedidos/agente do ERP, atividade PVEN.ENV) ─────────────

def pedidos_ao_comprador(cfg) -> dict:
    """Os pedidos de envio PENDENTES, num token so. {"pendentes": [...], "token": ...}. Com a chave do ERP
    desligada a lista vem vazia (e as telas apagam o que trouxeram e nao mandaram)."""
    if not cfg.erp_agente or not cfg.erp_segredo:
        raise ErpIndisponivel("a ligação com o ERP não está ligada")
    try:
        token = _token(cfg)
        return {"pendentes": _pedir(cfg.erp_url.rstrip("/") + "/pedidos/agente/envios/pendentes", token=token),
                "token": token}
    except urllib.error.HTTPError as e:
        motivo = {401: "o ERP recusou o agente (segredo)", 403: "o agente está sem a permissão PVEN.ENV",
                  404: "o ERP ainda não tem o envio do pedido (#1927)"}
        raise ErpIndisponivel(motivo.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    except (KeyError, ValueError, TypeError):
        raise ErpIndisponivel("o ERP respondeu algo inesperado") from None


def pedido_pdf(cfg, token: str, envio_id: int) -> bytes:
    try:
        return _baixar(cfg.erp_url.rstrip("/") + "/pedidos/agente/envios/%d/pedido.pdf" % int(envio_id), token)
    except urllib.error.HTTPError as e:
        raise ErpIndisponivel("o PDF do pedido não veio (%d)" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None


def pedido_jpg(cfg, token: str, envio_id: int) -> bytes:
    """#1927 B: a pagina do pedido em imagem (o ERP a tira do mesmo PDF)."""
    try:
        return _baixar(cfg.erp_url.rstrip("/") + "/pedidos/agente/envios/%d/pedido.jpg" % int(envio_id), token)
    except urllib.error.HTTPError as e:
        raise ErpIndisponivel("a imagem do pedido não veio (%d)" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None


def estado_do_pedido(cfg, token: str, envio_id: int, estado: str, motivo: str = "", wamid: str = "") -> None:
    """ENVIADO, ENTREGUE, LIDO ou FALHOU. 404 = o pedido de envio nao existe mais (nada a fazer)."""
    corpo = {"estado": estado, "motivo": (motivo or "")[:500] or None, "ref_externa": (wamid or "")[:120] or None}
    try:
        _pedir(cfg.erp_url.rstrip("/") + "/pedidos/agente/envios/%d/estado" % int(envio_id), corpo, token=token)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return
        raise ErpIndisponivel("o ERP respondeu %d" % e.code) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None


# ── #2147: o relatorio de produtos por cliente (as rotas /relacionamento/agente do ERP, #2148, atividade CRM.REL) ──

_MOTIVOS_RELATORIO = {401: "o ERP recusou o agente (segredo)", 403: "o agente está sem a permissão CRM.REL",
                      404: "o cadastro não é cliente ativo no ERP"}


def token_do_relatorio(cfg) -> str:
    """O token do agente para uma volta. Sem o segredo, nem tenta."""
    if not cfg.erp_agente or not cfg.erp_segredo:
        raise ErpIndisponivel("a ligação com o ERP não está ligada")
    try:
        return _token(cfg)
    except urllib.error.HTTPError as e:
        raise ErpIndisponivel(_MOTIVOS_RELATORIO.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    except (KeyError, ValueError, TypeError):
        raise ErpIndisponivel("o ERP respondeu algo inesperado") from None


class NumeroForaDoGrupo(ErpIndisponivel):
    """#2163 (D3 do #2170): o ERP diz que o numero de quem pediu nao esta em nenhuma unidade do grupo. Recusa: nao
    adianta pedir de novo."""


def relatorio_de_produtos(cfg, token: str, erp_codigo: int, numero: str | None = None) -> tuple[str, bytes | None]:
    """("pdf", bytes) ou ("sem_compra", None). Qualquer outra coisa: ErpIndisponivel com o motivo.
    O ERP responde PDF, ou JSON {"motivo": "sem_compra"} quando o grupo nao tem compra nas safras do relatorio.
    #2163 (D5): com `numero`, o ERP recorta pelas unidades do grupo em que esse numero esta cadastrado (#2170); o
    404 que fala do numero e `NumeroForaDoGrupo`."""
    url = cfg.erp_url.rstrip("/") + "/relacionamento/agente/produto-por-cliente/%d.pdf" % int(erp_codigo)
    digitos = "".join(c for c in (numero or "") if c.isdigit())
    if digitos:
        url += "?numero=" + digitos
    pedido = urllib.request.Request(url, method="GET")
    pedido.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(pedido, timeout=60) as r:   # noqa: S310 -- URL da config
            tipo = (r.headers.get("Content-Type") or "").lower()
            dados = r.read()
    except urllib.error.HTTPError as e:
        frase = _frase(e) if e.code == 404 else ""
        sem_acento = unicodedata.normalize("NFKD", frase.lower()).encode("ascii", "ignore").decode()
        if digitos and e.code == 404 and "numero" in sem_acento:   # #2163: o numero nao esta no grupo
            raise NumeroForaDoGrupo("o número não está em nenhuma unidade do cadastro") from None
        if e.code == 404 and "cliente" not in frase:   # a rota nao existe: o ERP sem o #2148
            raise ErpIndisponivel("o ERP ainda não tem a porta do relatório (#2148)") from None
        raise ErpIndisponivel(_MOTIVOS_RELATORIO.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    if "application/pdf" in tipo and dados.startswith(b"%PDF"):
        return "pdf", dados
    try:
        if json.loads(dados.decode("utf-8")).get("motivo") == "sem_compra":
            return "sem_compra", None
    except (ValueError, AttributeError, UnicodeDecodeError):
        pass
    raise ErpIndisponivel("o ERP respondeu algo inesperado")


def relatorio_enviado(cfg, token: str, erp_codigo: int, quando: str, numero: str, wamid: str) -> dict:
    """D9: o envio no Relacionamento do cliente, no ERP. Idempotente pela referencia (o wamid). 404/422: o ERP
    recusou (cadastro que deixou de ser cliente, corpo fora da forma) -- ErpRecusou, nao se tenta de novo."""
    corpo = {"stakeholder_id": int(erp_codigo), "quando": quando, "numero": numero, "ref_externa": (wamid or "")[:120]}
    try:
        return _pedir(cfg.erp_url.rstrip("/") + "/relacionamento/agente/relatorios-enviados", corpo, token=token)
    except urllib.error.HTTPError as e:
        if e.code in (404, 422):
            raise ErpRecusou(_frase(e)) from None
        raise ErpIndisponivel(_MOTIVOS_RELATORIO.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None


_MOTIVOS_FRETES = {401: "o ERP recusou o agente (segredo)", 403: "o agente está sem a permissão LOG.OFR",
                   404: "o ERP ainda não tem a porta dos fretes liberados (#2416)"}


def fretes_liberados(cfg, token: str) -> list[dict]:
    """#2128: os fretes de saida liberados para carga e sem frota (#2416, LOG.OFR). So leitura. O ERP ja corta o
    que nao se diz a quem e de fora (cliente, valor combinado, motorista, placas)."""
    try:
        r = _pedir(cfg.erp_url.rstrip("/") + "/logistica/agente/fretes-liberados", token=token)
    except urllib.error.HTTPError as e:
        raise ErpIndisponivel(_MOTIVOS_FRETES.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    except ValueError:
        raise ErpIndisponivel("o ERP respondeu algo inesperado") from None
    if not isinstance(r, list):
        raise ErpIndisponivel("o ERP respondeu algo inesperado")
    return r


_MOTIVOS_ANDAMENTO = {401: "o ERP recusou o agente (segredo)", 403: "o agente está sem a permissão dos fretes em andamento",
                      404: "o ERP ainda não tem a porta dos fretes em andamento (#2521)"}


def fretes_em_andamento(cfg, token: str, com_contato: bool = False) -> list[dict]:
    """#2520 (D7): os fretes contratados e em rota, com transportadora definida (#2521). So leitura. Sem valor, sem
    chave de acesso, sem arquivo; o contato da outra ponta (nome e celular) so com `com_contato` (D5b)."""
    url = cfg.erp_url.rstrip("/") + "/logistica/agente/fretes-em-andamento" + ("?com_contato=1" if com_contato else "")
    try:
        r = _pedir(url, token=token)
    except urllib.error.HTTPError as e:
        raise ErpIndisponivel(_MOTIVOS_ANDAMENTO.get(e.code, "o ERP respondeu %d" % e.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise ErpIndisponivel("o ERP não respondeu") from None
    except ValueError:
        raise ErpIndisponivel("o ERP respondeu algo inesperado") from None
    if not isinstance(r, list):
        raise ErpIndisponivel("o ERP respondeu algo inesperado")
    return r


def conferir_andamento(cfg) -> str:
    """#2520: a conferencia de ligar `olivia.atende_logistica`: o token e a lista (sem o contato). "" ou o motivo."""
    try:
        fretes_em_andamento(cfg, token_do_relatorio(cfg))
    except ErpIndisponivel as e:
        return str(e)
    return ""


def conferir_fretes(cfg) -> str:
    """A conferencia do `ligar-fretes`: o token e a lista. Devolve "" se a porta respondeu, ou o motivo."""
    try:
        fretes_liberados(cfg, token_do_relatorio(cfg))
    except ErpIndisponivel as e:
        return str(e)
    return ""


def conferir_relatorio(cfg) -> str:
    """A chamada de conferencia do `ligar-relatorio`: o token e um pedido do relatorio de um codigo que nao existe
    (0). 404 = a porta esta no ar e o agente tem CRM.REL. Devolve "" se ok, ou o motivo."""
    try:
        token = token_do_relatorio(cfg)
        relatorio_de_produtos(cfg, token, 0)
    except ErpIndisponivel as e:
        return "" if str(e) == _MOTIVOS_RELATORIO[404] else str(e)
    return ""
