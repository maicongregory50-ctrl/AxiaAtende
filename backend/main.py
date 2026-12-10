"""O servico das TELAS do AxiaAtende (Recepcao, Envios, Destinos). #950.

Molde: `C:\\AxiaMarketing\\backend\\main.py` (#869). UM PROCESSO SO: a API em `/api` e a tela
pronta (`frontend/dist`) no resto. Preso a 127.0.0.1:8009, sem saida externa.

ESTE NAO E O PROCESSO EXPOSTO. Quem a internet alcanca e o recepcionista
(`backend/recepcionista.py`, 127.0.0.1:8008, publicado pelo Funnel). Este fica so no servidor.

Ao subir, aplica as mudancas do banco que faltam. Se uma mudanca ja aplicada foi editada depois,
o servico NAO sobe: conserto e mudanca nova.

Rodar em desenvolvimento, contra o banco da 5437:

    python -m uvicorn backend.main:app --host 127.0.0.1 --port 8009
"""
import threading
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from . import agenda, auditoria_erp, boletos, clientes_erp, fretes_erp, pendencias_erp, config, eventos_erp, logistica_erp, migracoes, pedido_erp, relatorio_erp, retomadas_erp, seguranca, termo_erp
from .banco import conexao

COOKIE = "axiaatende_sessao"

# Pedido que muda alguma coisa tem de trazer este cabecalho. Formulario de outro site nao
# consegue po-lo, e o cookie ja e SameSite=Strict: sao dois cintos contra pedido forjado.
CABECALHO_DA_TELA = "X-Axiaatende"


class Entrada(BaseModel):
    login: str
    senha: str


def criar_app(cfg: config.Config | None = None) -> FastAPI:
    cfg = cfg or config.carregar()

    parar = threading.Event()

    def ler_o_cadastro():
        """#969: a agenda do cadastro ao subir e de hora em hora (#2520; era as 06:00). Sem o segredo, nem nasce."""
        while True:
            try:
                lida = agenda.atualizar(cfg)
                if "linhas" in (lida or {}):
                    # #1288: com a agenda de hoje lida, o responsavel gravado nos envios segue o cadastro
                    # (so com a chave `envio.responsavel_segue_erp` ligada; nunca derruba a leitura)
                    from . import responsavel_do_dia
                    r = responsavel_do_dia.seguir(cfg)
                    if r["estado"] not in ("desligada", "nada"):
                        print("responsavel: %s" % r, flush=True)
            except Exception as falha:  # noqa: BLE001 -- a leitura nunca derruba as telas
                print("agenda: %s" % type(falha).__name__, flush=True)
            agora = datetime.now(timezone.utc)
            if parar.wait((agenda.proxima_leitura(agora) - agora).total_seconds()):
                return

    def empurrar_os_eventos():
        """#1090: o estado das mensagens enviadas a clientes vai ao Relacionamento do ERP, a cada 15 min.
        #1193: na mesma volta, as retomadas do ERP viram aceite aqui -- em tentativa propria, um erro de
        um lado nao leva o outro."""
        while True:
            try:
                r = eventos_erp.empurrar(cfg)
                if "erro" in r:
                    print("eventos ao ERP: %s" % r["erro"], flush=True)
            except Exception as falha:  # noqa: BLE001 -- a volta nunca derruba as telas
                print("eventos ao ERP: %s" % type(falha).__name__, flush=True)
            try:
                r = retomadas_erp.buscar(cfg)
                if "erro" in r:
                    print("retomadas do ERP: %s" % r["erro"], flush=True)
            except Exception as falha:  # noqa: BLE001 -- idem
                print("retomadas do ERP: %s" % type(falha).__name__, flush=True)
            if parar.wait(eventos_erp.INTERVALO_SEGUNDOS):
                return

    def meus_clientes():
        """#1090 etapa 3: a fila dos consultores do piloto (10 min) e os registros conferidos (1 min)."""
        voltas = 0
        while True:
            for nome, volta in (("fila", clientes_erp.copiar_filas if voltas % (clientes_erp.INTERVALO_FILA // clientes_erp.INTERVALO_ENVIO) == 0 else None),
                                ("registros", clientes_erp.enviar_registros)):
                if volta is None:
                    continue
                try:
                    r = volta(cfg)
                    if "erro" in r:
                        print("meus clientes (%s): %s" % (nome, r["erro"]), flush=True)
                except Exception as falha:  # noqa: BLE001 -- nunca derruba as telas
                    print("meus clientes (%s): %s" % (nome, type(falha).__name__), flush=True)
            voltas += 1
            if parar.wait(clientes_erp.INTERVALO_ENVIO):
                return

    def pedidos_de_cte():
        """#1128: a janela da Logistica ao ERP, os pedidos de CT-e de la para ca, e o estado de volta (1 min)."""
        while True:
            try:
                r = logistica_erp.volta(cfg)
                if "erro" in r:
                    print("logistica: %s" % r["erro"], flush=True)
            except Exception as falha:  # noqa: BLE001 -- a volta nunca derruba as telas
                print("logistica: %s" % type(falha).__name__, flush=True)
            if parar.wait(logistica_erp.INTERVALO_SEGUNDOS):
                return

    def termos_de_reprovacao():
        """#1542: os termos de reprovacao do ERP para ca (com o PDF), e o estado e a ciencia de volta (1 min)."""
        while True:
            try:
                r = termo_erp.volta(cfg)
                if "erro" in r:
                    print("termo: %s" % r["erro"], flush=True)
            except Exception as falha:  # noqa: BLE001 -- a volta nunca derruba as telas
                print("termo: %s" % type(falha).__name__, flush=True)
            if parar.wait(termo_erp.INTERVALO_SEGUNDOS):
                return

    def pedidos_ao_comprador():
        """#1927: os pedidos de venda do ERP para ca (com o PDF e o resumo), e o estado de volta (1 min)."""
        while True:
            try:
                r = pedido_erp.volta(cfg)
                if "erro" in r:
                    print("pedido: %s" % r["erro"], flush=True)
            except Exception as falha:  # noqa: BLE001 -- a volta nunca derruba as telas
                print("pedido: %s" % type(falha).__name__, flush=True)
            if parar.wait(pedido_erp.INTERVALO_SEGUNDOS):
                return

    def avisos_da_auditoria():
        """#350 e #1337: os avisos que o ERP deixa (auditoria de estoque vencida, API externa recusando), do
        ERP para a fila dos avisos, e o estado de volta (1 min). O log cita o canal."""
        while True:
            try:
                r = auditoria_erp.volta(cfg)
                if "erro" in r:
                    print("auditoria: %s" % r["erro"], flush=True)
                for nome, c in (r.get("canais") or {}).items():
                    if "erro" in c:
                        print("%s: %s" % (nome, c["erro"]), flush=True)
            except Exception as falha:  # noqa: BLE001 -- a volta nunca derruba as telas
                print("auditoria: %s" % type(falha).__name__, flush=True)
            if parar.wait(auditoria_erp.INTERVALO_SEGUNDOS):
                return

    def chamados_no_whatsapp():
        """#1222: o chamado no WhatsApp -- traz do ERP o que chega aos autores, leva a resposta (1 min)."""
        while True:
            try:
                r = pendencias_erp.volta(cfg)
                if "erro" in r:
                    print("pendencias: %s" % r["erro"], flush=True)
                a = pendencias_erp.volta_aprovacoes(cfg)   # #1276: o aviso de aprovação, chave propria
                if "erro" in a:
                    print("aprovacoes: %s" % a["erro"], flush=True)
                b = boletos.levar(cfg, datetime.now(timezone.utc))   # #1952: o boleto ao ERP
                if b.get("erro"):
                    print("boletos: %s" % b["erro"], flush=True)
            except Exception as falha:  # noqa: BLE001 -- a volta nunca derruba as telas
                print("pendencias: %s: %s" % (type(falha).__name__, falha), flush=True)
            if parar.wait(pendencias_erp.INTERVALO_SEGUNDOS):
                return

    @asynccontextmanager
    async def vida(app: FastAPI):
        migracoes.aplicar(cfg)
        if cfg.erp_segredo:
            threading.Thread(target=ler_o_cadastro, name="agenda", daemon=True).start()
            threading.Thread(target=empurrar_os_eventos, name="eventos-erp", daemon=True).start()
            threading.Thread(target=meus_clientes, name="meus-clientes", daemon=True).start()
            threading.Thread(target=pedidos_de_cte, name="logistica", daemon=True).start()
            threading.Thread(target=termos_de_reprovacao, name="termo", daemon=True).start()
            threading.Thread(target=pedidos_ao_comprador, name="pedido", daemon=True).start()   # #1927
            # #2147: o relatorio de produtos do ERP para ca, o envio de volta e a limpeza (1 min)
            threading.Thread(target=relatorio_erp.laco, args=(cfg, parar), name="relatorio", daemon=True).start()
            # #2128: a copia dos fretes liberados no ERP (#2416), a cada minuto, so com olivia.ve_fretes ligada
            threading.Thread(target=fretes_erp.laco, args=(cfg, parar), name="fretes", daemon=True).start()
            threading.Thread(target=avisos_da_auditoria, name="auditoria", daemon=True).start()
            threading.Thread(target=chamados_no_whatsapp, name="pendencias", daemon=True).start()
        yield
        parar.set()

    app = FastAPI(title="AxiaAtende", lifespan=vida, docs_url=None, redoc_url=None,
                  openapi_url=None)
    app.state.cfg = cfg

    @app.middleware("http")
    async def so_da_tela(request: Request, chamar):
        if (request.url.path.startswith("/api/")
                and request.method not in ("GET", "HEAD", "OPTIONS")
                and request.headers.get(CABECALHO_DA_TELA) != "1"):
            return JSONResponse({"detail": "pedido sem o cabeçalho da tela"}, status_code=403)
        return await chamar(request)

    # ── saude ────────────────────────────────────────────────────────────────

    @app.get("/saude")
    @app.get("/api/saude")
    def saude():
        """De pe = o banco respondeu e as mudancas estao aplicadas."""
        try:
            with conexao(cfg) as con:
                mudancas = [r["nome"] for r in con.execute(
                    "SELECT nome FROM casa.mudancas ORDER BY nome").fetchall()]
        except Exception as erro:  # noqa: BLE001 -- a saude diz o que houve, sem cair
            return JSONResponse({"de_pe": False, "ambiente": cfg.ambiente,
                                 "erro": type(erro).__name__}, status_code=503)
        arquivo_volta = None
        if "068_arquivo_volta.sql" in mudancas:
            try:
                with conexao(cfg) as con:
                    arquivo_volta = _arquivo_volta(con)
            except Exception as erro:  # noqa: BLE001 -- a saude nao cai por causa de um bloco
                arquivo_volta = {"erro": type(erro).__name__}
        return {"de_pe": True, "ambiente": cfg.ambiente, "mudancas": mudancas,
                "responde": cfg.responde, "arquivo_volta": arquivo_volta}

    def _arquivo_volta(con) -> dict:
        """#1528: a volta com arquivo -- a chave, o que esta no transito e o ultimo "sem antivirus"."""
        def aj(chave):
            r = con.execute("SELECT valor FROM atendimento.ajustes WHERE chave = %s", (chave,)).fetchone()
            return None if r is None else r["valor"]
        transito = con.execute("""SELECT count(*) AS n FROM atendimento.pendencias_mensagens
                                   WHERE estado = 'arquivo_a_validar'""").fetchone()["n"]
        ultimo = con.execute("""SELECT max(criado_em) AS em FROM atendimento.pendencias_mensagens
                                 WHERE classe = 'arquivo' AND arquivo ? 'av_desde'""").fetchone()["em"]
        return {"ligada": aj("pendencias.arquivo_volta") is True, "em_transito": transito,
                "antivirus_fora_desde": aj("pendencias.antivirus_fora_desde"),
                "ultimo_antivirus_indisponivel": ultimo.isoformat() if ultimo else None}

    # ── login (copia do AxiaMarketing) ───────────────────────────────────────

    def usuario(request: Request) -> dict:
        with conexao(cfg) as con:
            u = seguranca.usuario_da_sessao(con, request.cookies.get(COOKIE))
        if not u:
            raise HTTPException(status_code=401, detail="entre com o seu usuário")
        return u

    app.state.usuario = usuario

    @app.post("/api/entrar")
    def entrar(dados: Entrada, response: Response):
        login = dados.login.strip().lower()
        if seguranca.trancado(login):
            raise HTTPException(status_code=429,
                                detail="muitas senhas erradas; espere cinco minutos")
        with conexao(cfg) as con:
            u = con.execute("SELECT id, login, nome, senha_hash FROM casa.usuarios"
                            " WHERE login = %s AND ativo", (login,)).fetchone()
            if not u:
                seguranca.gastar_tempo_de_senha(dados.senha)
            if not u or not seguranca.conferir_senha(dados.senha, u["senha_hash"]):
                seguranca.anotar_erro(login)
                raise HTTPException(status_code=401, detail="usuário ou senha não conferem")
            seguranca.limpar_erros(login)
            token = seguranca.abrir_sessao(con, u["id"], cfg.sessao_horas)
        response.set_cookie(COOKIE, token, max_age=cfg.sessao_horas * 3600, httponly=True,
                            secure=cfg.cookie_seguro, samesite="strict", path="/")
        return {"login": u["login"], "nome": u["nome"]}

    @app.post("/api/sair")
    def sair(request: Request, response: Response):
        with conexao(cfg) as con:
            seguranca.fechar_sessao(con, request.cookies.get(COOKIE))
        response.delete_cookie(COOKIE, path="/")
        return {"saiu": True}

    @app.get("/api/eu")
    def eu(u: dict = Depends(usuario)):
        return {"login": u["login"], "nome": u["nome"]}

    # ── as tres telas (F1): Recepcao, Envios e Destinos ──
    from .rotas_telas import rotas as rotas_telas
    app.include_router(rotas_telas(cfg, usuario), prefix="/api")
    from .rotas_custos import rotas as rotas_custos   # #1223: a tela Custos, so para quem esta na lista
    app.include_router(rotas_custos(cfg, usuario), prefix="/api")
    from .rotas_chaves import rotas as rotas_chaves   # #2436: a tela Chaves, so para quem esta na lista
    app.include_router(rotas_chaves(cfg, usuario), prefix="/api")

    # ── a porta do AxiaMarketing (E1 e E5): fora de /api, com a chave do pedido ──
    from .rotas_pedido import rotas as rotas_pedido
    app.include_router(rotas_pedido(cfg))
    # ── o canal de campo (#970): o marketing busca o que a equipe mandou, com a mesma chave ──
    from .rotas_campo import rotas as rotas_campo
    app.include_router(rotas_campo(cfg))
    # ── as logos de cliente (#1037): o marketing puxa o que a equipe mandou, com a mesma chave ──
    from .rotas_logos import rotas as rotas_logos
    app.include_router(rotas_logos(cfg))

    # ── a tela ───────────────────────────────────────────────────────────────

    @app.get("/{caminho:path}", include_in_schema=False)
    def tela(caminho: str):
        if caminho.startswith(("api/", "pedido/", "campo/")):
            raise HTTPException(status_code=404)
        raiz = cfg.tela.resolve()
        pedido = (raiz / caminho).resolve()
        if caminho and pedido.is_file() and pedido.is_relative_to(raiz):
            return FileResponse(pedido)
        indice = raiz / "index.html"
        if not indice.is_file():
            return JSONResponse({"detail": "a tela ainda não foi construída (frontend/dist)"},
                                status_code=503)
        return FileResponse(indice, headers={"Cache-Control": "no-cache"})

    return app


def __getattr__(nome: str):
    # `uvicorn backend.main:app`: o app so nasce quando alguem o pede, para importar este
    # modulo nos testes nao abrir o ambiente do padrao.
    if nome == "app":
        global app
        app = criar_app()
        return app
    raise AttributeError(nome)
