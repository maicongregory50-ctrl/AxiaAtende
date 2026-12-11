"""A porta do AxiaMarketing para o AxiaAtende: o pedido de envio e o resumo do KR2. #950, E1 e E5.

So no servidor (127.0.0.1:8009, o processo das telas) e so com a chave do pedido no cabecalho
`X-Axiaatende-Chave`. A chave mora no `.env.secrets` daqui e no `.env.publicador` do Marketing (o
instalador escreve as duas); sem ela configurada, a porta recusa tudo. O motivo: cada convite e
uma mensagem paga a um cliente, e nao pode sair de qualquer programa desta maquina.

O PEDIDO chega depois da aprovacao do dono no Marketing (trava D7 do #923). As imagens vem como
caminho de arquivo no disco do servidor e sao COPIADAS para `envios_pasta`, onde o recepcionista
(LocalService) as le: ele nao enxerga as pastas do Marketing.
"""
import hashlib
import hmac
import shutil
from datetime import datetime
from pathlib import Path
from typing import Annotated, Literal

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

from . import envio as E
from .banco import conexao
from .motor import _ajuste

TIPOS = {".jpg", ".jpeg", ".png"}


class Cliente(BaseModel):
    erp_codigo: int
    nome: str
    cidade: str = ""
    uf: str = ""
    whatsapp: str = ""
    faturamento: float = 0
    responsavel_nome: str = ""
    responsavel_whatsapp: str = ""
    sugestao_vendedor: str = ""
    aceite_cadastro: bool | None = None    # o aceite do cadastro (#952): True, False (recusou) ou None
    capa: str | None = None                # a versao deste cliente (a peca da revenda com a logo dela)
    imagens: list[str] | None = None
    # #1142: quem e este contato no cliente (#1141, uma linha por contato), e o CANAL do responsavel
    # no ERP -- e por ele que o resumo do lote vai so a representante e corretor, porque este projeto
    # nao sabe qual numero e o do dono. Ausentes no pedido de antes, e ai ficam nulos.
    papel: Literal["comprador", "tecnico"] | None = None
    responsavel_canal: Literal["representante", "corretor", "dono", "flutuante"] | None = None


class UsoIA(BaseModel):
    """#1223: uma chamada ao Gemini feita no AxiaMarketing, com o id da linha de la."""
    id: int
    em: datetime
    funcao: str = Field(min_length=1, max_length=40)
    modelo: str = Field(min_length=1, max_length=80)
    entrada: int = Field(ge=0)
    saida: int = Field(ge=0)


class LoteUsoIA(BaseModel):
    usos: list[UsoIA] = Field(min_length=1, max_length=200)


class AnuncioPago(BaseModel):
    """#2594 (D8): o anuncio pago que o Marketing criou na Meta e que leva a um atendimento."""
    codigo: str = Field(pattern=r"^ANU-[0-9]{4,}$")
    meta_id: str = Field(pattern=r"^[0-9]{5,30}$")
    atendimento: Literal["cooperante"]
    estado: Literal["aprovado", "rodando", "pausado", "encerrado", "recusado", "falhou", "cancelado"]


class Pedido(BaseModel):
    pedido_ref: str = Field(min_length=1, max_length=120)
    tipo: Literal["material", "direta"] = "material"
    modelo: str                            # o nome do modelo no cadastro (atendimento.modelos)
    campanha: str
    peca: str
    assunto: str = ""                      # o {{2}} da direta: "plantio do Trigo Mourisco"
    capa: str
    imagens: list[str] = Field(default_factory=list, max_length=20)
    aprovado_por: str
    aprovado_em: datetime
    lote_tamanho: int = 50                 # #2600: o lote do dia (envio.LOTE_DO_DIA); eram 20
    passa_do_teto: bool = False            # #1175: a peca a mais, que o dono manda alem do teto do mes
    # #1754 (D10): os rotulos das culturas do boletim ("aveia preta", "nabo forrageiro"). Opcional: sem ele a
    # OlivIA nao anota interesse e so passa o representante. E a lista FECHADA de anotar_interesse.
    culturas: list[Annotated[str, Field(min_length=1, max_length=40)]] = Field(default_factory=list, max_length=12)
    # #2169: o que a peca diz (as paginas, congeladas na aprovacao da Agenda) e o texto da parceria daquela onda.
    # Opcionais: sem eles, com a chave olivia.textos_do_envio ligada, a OlivIA trata quem recebeu como o caso C.
    boletim_texto: str = Field(default="", max_length=8000)
    parceria_texto: str = Field(default="", max_length=2000)
    clientes: list[Cliente] = Field(min_length=1)


class ClientePrevisto(BaseModel):
    erp_codigo: int | None = None
    whatsapp: str = ""


class Onda(BaseModel):
    """#2169 (caminho B): a onda APROVADA na Agenda do Marketing, antes do disparo. A lista e a PREVISTA (o ERP
    recalcula ate a hora de sair); por isso a OlivIA nao promete o envio a quem esta nela."""
    pedido_ref: str = Field(min_length=1, max_length=120)
    peca: str = ""
    boletim_texto: str = Field(default="", max_length=8000)
    parceria_texto: str = Field(default="", max_length=2000)
    aprovado_por: str = ""
    aprovado_em: datetime | None = None
    clientes: list[ClientePrevisto] = Field(default_factory=list, max_length=5000)


class Retirada(BaseModel):
    pedido_ref: str = Field(min_length=1, max_length=120)


class Parceria(BaseModel):
    pedido_ref: str = Field(min_length=1, max_length=120)
    texto: str = Field(min_length=1, max_length=2000)
    por: str = ""


def rotas(cfg) -> APIRouter:
    r = APIRouter()

    def conferir(chave: str | None):
        if not cfg.chave_pedido or not chave or not hmac.compare_digest(chave, cfg.chave_pedido):
            raise HTTPException(status_code=403, detail="chave do pedido ausente ou errada")

    def copiar(origem: str, destino: Path) -> str:
        p = Path(origem)
        if p.suffix.lower() not in TIPOS or not p.is_file():
            raise HTTPException(status_code=422, detail="imagem não encontrada ou de tipo errado: %s" % p.name)
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, destino.with_suffix(p.suffix.lower()))
        return str(destino.with_suffix(p.suffix.lower()))

    @r.post("/pedido/envio")
    def pedir_envio(pedido: Pedido, x_axiaatende_chave: str | None = Header(default=None)):
        conferir(x_axiaatende_chave)
        if pedido.tipo == "material" and not pedido.imagens and not any(c.imagens for c in pedido.clientes):
            raise HTTPException(status_code=422, detail="envio de material sem imagens")
        pasta = cfg.envios_pasta / hashlib.sha256(pedido.pedido_ref.encode()).hexdigest()[:16]
        capa = copiar(pedido.capa, pasta / "capa")
        imagens = [copiar(img, pasta / ("%02d" % i)) for i, img in enumerate(pedido.imagens, start=1)]
        clientes = []
        for c in pedido.clientes:
            d = c.model_dump()
            sub = pasta / str(c.erp_codigo)
            if c.capa:
                d["capa"] = copiar(c.capa, sub / "capa")
            if c.imagens:
                d["imagens"] = [copiar(img, sub / ("%02d" % i)) for i, img in enumerate(c.imagens, start=1)]
            clientes.append(d)
        dados = pedido.model_dump()
        dados.update(capa=capa, imagens=imagens, clientes=clientes)
        with conexao(cfg) as con:
            novo = con.execute("SELECT 1 FROM atendimento.envios WHERE pedido_ref = %s",
                               (pedido.pedido_ref,)).fetchone() is None
            try:
                envio_id = E.receber_pedido(con, dados)
            except E.PedidoInvalido as erro:
                raise HTTPException(status_code=422, detail=str(erro)) from None
            # #1169: com o "segurar tudo" ligado o pedido entra e nasce suspenso (decisao 1 do dono)
            from . import segurar
            segurar.no_pedido(con, envio_id, novo, datetime.now().astimezone())
            contagem = {x["situacao"]: x["n"] for x in con.execute(
                """SELECT situacao, count(*) AS n FROM atendimento.envio_destinatarios
                    WHERE envio_id = %s GROUP BY situacao""", (envio_id,))}
        return {"envio_id": envio_id, "situacoes": contagem}

    # ── #2169: os textos da OlivIA, congelados na aprovacao da Agenda do Marketing ───────────────
    from . import textos_do_envio as T

    @r.post("/pedido/onda")
    def onda_aprovada(onda: Onda, x_axiaatende_chave: str | None = Header(default=None)):
        """A onda aprovada (textos e lista prevista). Mesma referencia de novo troca tudo. Referencia que ja virou
        envio: preenche os textos vazios do envio (o backfill das ondas que sairam antes do #2169)."""
        conferir(x_axiaatende_chave)
        with conexao(cfg) as con:
            return T.gravar_onda(con, onda.model_dump(mode="json"))

    @r.post("/pedido/onda/retirar")
    def onda_retirada(pedido: Retirada, x_axiaatende_chave: str | None = Header(default=None)):
        conferir(x_axiaatende_chave)
        with conexao(cfg) as con:
            return {"pedido_ref": pedido.pedido_ref, "retirada": T.retirar_onda(con, pedido.pedido_ref)}

    @r.post("/pedido/parceria")
    def parceria_corrigida(pedido: Parceria, x_axiaatende_chave: str | None = Header(default=None)):
        """D6: o texto da parceria corrigido depois da aprovacao (ou do envio). As paginas nao se corrigem."""
        conferir(x_axiaatende_chave)
        with conexao(cfg) as con:
            try:
                return T.corrigir_parceria(con, pedido.pedido_ref, pedido.texto, pedido.por)
            except LookupError as erro:
                raise HTTPException(status_code=404, detail=str(erro)) from None
            except ValueError as erro:
                raise HTTPException(status_code=422, detail=str(erro)) from None

    @r.get("/pedido/onda/{pedido_ref}")
    def onda_guardada(pedido_ref: str, x_axiaatende_chave: str | None = Header(default=None)):
        """Para o conferidor do Marketing: o texto que a OlivIA tem daquela onda."""
        conferir(x_axiaatende_chave)
        with conexao(cfg) as con:
            o = T.ler_onda(con, pedido_ref)
        if o is None:
            raise HTTPException(status_code=404, detail="onda não encontrada")
        return o

    @r.get("/pedido/modelos")
    def modelos(x_axiaatende_chave: str | None = Header(default=None)):
        """Os modelos ativos do cadastro, para a ficha do marketing oferecer so os que existem."""
        conferir(x_axiaatende_chave)
        with conexao(cfg) as con:
            return {"modelos": [dict(m) for m in con.execute(
                """SELECT nome, categoria, uso, cabecalho_imagem, variaveis, botao, texto
                     FROM atendimento.modelos WHERE ativo ORDER BY uso, nome""")]}

    class Numeros(BaseModel):
        numeros: list[str] = Field(max_length=5000)

    @r.post("/pedido/aceites")
    def aceites(pedido: Numeros, x_axiaatende_chave: str | None = Header(default=None)):
        """O ultimo toque de cada numero ("aceite" ou "recusa"); quem nunca tocou nao aparece.
        A conferencia da comunicacao direta usa isto junto com o aceite do cadastro."""
        conferir(x_axiaatende_chave)
        numeros = sorted({E.so_digitos(n) for n in pedido.numeros if n})
        with conexao(cfg) as con:
            linhas = con.execute(
                """SELECT DISTINCT ON (whatsapp) whatsapp, tipo FROM atendimento.consentimentos
                    WHERE whatsapp = ANY(%s) ORDER BY whatsapp, em DESC, id DESC""", (numeros,)).fetchall()
        return {"aceites": {l["whatsapp"]: l["tipo"] for l in linhas}}

    @r.post("/pedido/teto")
    def teto(pedido: Numeros, x_axiaatende_chave: str | None = Header(default=None)):
        """#1163: quantas mensagens de envio cada numero recebeu no MES de agora (Sao Paulo), e o teto
        do comprador. E a previa da tela Publicacoes, antes de o dono agendar: quem decide de verdade
        e o laco do lote, na hora de sair. A chave do resultado e o numero como veio."""
        conferir(x_axiaatende_chave)
        agora = datetime.now(E.FUSO)
        with conexao(cfg) as con:
            no_mes = {n: E.Envio.recebidas_no_mes(con, E.so_digitos(n), agora) for n in dict.fromkeys(pedido.numeros) if n}
        return {"teto": E.TETO_DO_COMPRADOR, "no_mes": no_mes}

    @r.get("/pedido/resumo")
    def resumo(desde: datetime, ate: datetime, x_axiaatende_chave: str | None = Header(default=None)):
        """O KR2: no periodo, quantos clientes receberam convite, quantos responderam (tocaram ou
        escreveram) e quantos aceitaram. Por cliente (codigo do ERP), nao por mensagem."""
        conferir(x_axiaatende_chave)
        with conexao(cfg) as con:
            r1 = con.execute(
                """SELECT count(DISTINCT erp_codigo) FILTER (WHERE convite_em >= %(d)s AND convite_em < %(a)s) AS convidados,
                          count(DISTINCT erp_codigo) FILTER (WHERE resposta IS NOT NULL
                                                             AND resposta_em >= %(d)s AND resposta_em < %(a)s) AS responderam,
                          count(DISTINCT erp_codigo) FILTER (WHERE resposta = 'quero'
                                                             AND resposta_em >= %(d)s AND resposta_em < %(a)s) AS aceitaram,
                          count(DISTINCT erp_codigo) FILTER (WHERE resposta = 'nao_quero'
                                                             AND resposta_em >= %(d)s AND resposta_em < %(a)s) AS recusaram
                     FROM atendimento.envio_destinatarios""", {"d": desde, "a": ate}).fetchone()
        return dict(r1)

    # #1172 (D1 da spec do #1114, Marketing): o estado da Meta por mensagem, para o que o publicador manda
    # pelo numero do atendimento (as artes de Status ao dono). O recepcionista guarda TODO aviso de status
    # em eventos_meta e so aplica os dos wamids que ele mesmo mandou; os do Marketing ficavam sem leitor.
    # So leitura, atras da chave do pedido, ate 50 wamids por chamada. O estado e o mais alto na ordem
    # sent < delivered < read; "failed" vence com o codigo do erro da Meta; wamid sem aviso = null.
    ORDEM_STATUS = {"sent": 1, "delivered": 2, "read": 3}

    @r.get("/pedido/mensagens")
    def mensagens(wamid: str = "", x_axiaatende_chave: str | None = Header(default=None)):
        conferir(x_axiaatende_chave)
        pedidos = [w.strip() for w in wamid.split(",") if w.strip()]
        if not pedidos:
            raise HTTPException(status_code=422, detail="wamid vazio: ?wamid=<a>,<b>,... (ate 50)")
        if len(pedidos) > 50:
            raise HTTPException(status_code=422, detail="ate 50 wamids por chamada")
        estados: dict[str, dict | None] = {w: None for w in pedidos}
        with conexao(cfg) as con:
            for st in con.execute("""SELECT corpo FROM atendimento.eventos_meta
                                      WHERE tipo = 'status' AND corpo->>'id' = ANY(%s) ORDER BY id""", (pedidos,)).fetchall():
                c = st["corpo"] or {}
                w, s = c.get("id"), c.get("status")
                quando = c.get("timestamp")
                item = {"estado": s, "quando": quando, "codigo": None, "erro": None}
                if s == "failed":
                    e = (c.get("errors") or [{}])[0]
                    item.update(codigo=e.get("code"), erro=e.get("title") or e.get("message"))
                    estados[w] = item   # o fracasso e terminal: vence o que veio antes e o que vier depois
                    continue
                atual = estados.get(w)
                if atual and atual["estado"] == "failed":
                    continue
                if atual is None or ORDEM_STATUS.get(s, 0) >= ORDEM_STATUS.get(atual["estado"], 0):
                    estados[w] = item
        return {"mensagens": estados}

    class Aviso(BaseModel):
        tipo: Literal["plano_sem_registro", "status_do_dia"]
        partes: list[str] = Field(default_factory=list, max_length=3)
        # #1207: o status do dia -- as artes do Stories, na ordem, e a legenda que vai na ultima
        imagens: list[str] = Field(default_factory=list, max_length=10)
        legenda: str = ""
        ref: str = Field(default="", max_length=120)   # o codigo da publicacao no Marketing (PUB-0000)

    # quem recebe cada aviso pedido pelo Marketing (o ajuste aponta para um destino)
    PARA = {"plano_sem_registro": "avisado_no_nao", "status_do_dia": "status_do_dia_para"}

    @r.post("/pedido/aviso")
    def pedir_aviso(pedido: Aviso, x_axiaatende_chave: str | None = Header(default=None)):
        """O aviso ao dono pedido pelo Marketing: o do plano (#926, o Controle do plano) e o status do
        dia (#1207, as artes do Stories para ele postar). Vai para a fila de avisos, para quem o ajuste
        do tipo aponta, e sai na volta do envio. Os outros avisos nascem aqui dentro."""
        conferir(x_axiaatende_chave)
        if pedido.tipo == "plano_sem_registro":
            if not pedido.partes:
                raise HTTPException(status_code=422, detail="aviso do plano sem as partes")
            if any("|" in p for p in pedido.partes):
                raise HTTPException(status_code=422, detail="parte do aviso com barra vertical")
            sobre = "|".join(pedido.partes)
        else:
            if not pedido.imagens:
                raise HTTPException(status_code=422, detail="status do dia sem imagens")
            sobre = "%s · %d imagem(ns)" % (pedido.ref or "status do dia", len(pedido.imagens))
        imagens = []
        if pedido.imagens:
            pasta = cfg.envios_pasta / "avisos" / hashlib.sha256(
                ("%s|%s" % (pedido.ref, datetime.now().isoformat())).encode()).hexdigest()[:16]
            imagens = [copiar(img, pasta / ("%02d" % i)) for i, img in enumerate(pedido.imagens, start=1)]
        with conexao(cfg) as con:
            quem = con.execute("SELECT nome, whatsapp FROM atendimento.destinos WHERE id = %s",
                               (_ajuste(con, PARA[pedido.tipo]),)).fetchone()
            if not quem:
                raise HTTPException(status_code=422, detail="ninguém configurado para receber o aviso")
            a = con.execute("""INSERT INTO atendimento.avisos (tipo, para_nome, para_whatsapp, sobre, imagens, legenda)
                               VALUES (%s, %s, %s, %s, %s, %s) RETURNING id""",
                            (pedido.tipo, quem["nome"], quem["whatsapp"], sobre, imagens,
                             pedido.legenda)).fetchone()
        return {"aviso_id": a["id"]}

    @r.get("/pedido/aviso/{aviso_id}")
    def situacao_do_aviso(aviso_id: int, x_axiaatende_chave: str | None = Header(default=None)):
        """Na fila (sem enviado_em e sem erro), enviado (com a hora) ou com o erro. So os que o
        Marketing pede (o do plano e o status do dia, #1207). #1188: a `situacao` continua nesses tres valores (o CHECK do marketing so os aceita); o
        guardado (esperando o toque em Ver) e o nao visto vem ao lado, e na fila continuam."""
        conferir(x_axiaatende_chave)
        with conexao(cfg) as con:
            a = con.execute("""SELECT criado_em, enviado_em, erro, guardado_em, nao_visto_em FROM atendimento.avisos
                                WHERE id = %s AND tipo IN ('plano_sem_registro', 'status_do_dia')""",
                            (aviso_id,)).fetchone()
        if not a:
            raise HTTPException(status_code=404, detail="aviso não encontrado")
        situacao = "erro" if a["erro"] else ("enviado" if a["enviado_em"] else "na_fila")
        return {"situacao": situacao, "criado_em": a["criado_em"], "enviado_em": a["enviado_em"],
                "erro": a["erro"], "guardado": a["guardado_em"] is not None and not a["enviado_em"],
                "nao_visto": a["nao_visto_em"] is not None}

    @r.post("/pedido/uso-ia")
    def receber_uso_ia(lote: LoteUsoIA, x_axiaatende_chave: str | None = Header(default=None)):
        """#1223 (emenda do dono, 31/10/2026): o AxiaMarketing EMPURRA o uso real do Gemini, com a mesma
        chave do pedido, e a tela Custos daqui o soma. A seta da casa nao inverte: o Atende nunca chama o
        Marketing. Idempotente por (origem, id): o lote reenviado depois de uma queda vira nada novo, e
        a resposta devolve TODOS os ids do lote, para o Marketing marcar como entregues."""
        conferir(x_axiaatende_chave)
        with conexao(cfg) as con:
            for u in lote.usos:
                con.execute(
                    """INSERT INTO atendimento.uso_ia (em, origem, id_origem, servico, funcao, modelo, entrada, saida)
                       VALUES (%s, 'axiamarketing', %s, 'gemini', %s, %s, %s, %s)
                       ON CONFLICT (origem, id_origem) DO NOTHING""",
                    (u.em, u.id, u.funcao, u.modelo, u.entrada, u.saida))
        return {"aceitos": [u.id for u in lote.usos]}

    @r.post("/pedido/anuncio")
    def receber_anuncio(a: AnuncioPago, x_axiaatende_chave: str | None = Header(default=None)):
        """#2594 (D8): o publicador do Marketing EMPURRA o anuncio pago que leva a um atendimento -- ao criar na Meta
        e a cada mudanca de estado. Idempotente pelo numero da Meta: o aviso repetido so atualiza o estado. A seta da
        casa nao inverte: o Atende nunca chama o Marketing."""
        conferir(x_axiaatende_chave)
        with conexao(cfg) as con:
            con.execute(
                """INSERT INTO atendimento.anuncios (meta_id, codigo, atendimento, estado) VALUES (%s, %s, %s, %s)
                   ON CONFLICT (meta_id) DO UPDATE SET codigo = excluded.codigo, atendimento = excluded.atendimento,
                          estado = excluded.estado, atualizado_em = now()""",
                (a.meta_id, a.codigo, a.atendimento, a.estado))
        return {"meta_id": a.meta_id, "estado": a.estado}

    return r
