"""O motor da OlivIA: o que fazer com cada mensagem que chega. #950, Fase D do plano.

ENTRADA: um evento ja gravado em `atendimento.eventos_meta` (o receptor grava e responde 200; o
motor processa depois, um por um). SAIDA: o que a `Saida` manda e o estado da conversa.

AS REGRAS DO DONO (spec, Decisao, 09/10/2026):
- **Tudo e botao.** Ate 3 opcoes, botao na mensagem; mais de 3, lista. Nunca "tente de novo".
- **Quem escreve em vez de tocar:** a IA propoe o motivo e a pessoa confirma com "Sim" ou "Ver
  todas as opcoes". A IA so devolve uma chave do menu; o link sai sempre da tabela de destinos.
- **Todo destino e link** (wa.me) de quem atende. Fora do horario, o link vai igual, com aviso.
- **Depois de 4h30**, a pergunta "recebeu o atendimento?": Sim leva a nota em tres botoes (Bom, Normal, Ruim); o Nao e o Ruim avisam o
  dono (fila de avisos, que o despachante manda por modelo de Utilidade).
- **Uma pergunta por pessoa por dia** (#969, etapa 2, dono 10/10/2026): as 4h30 contam da ULTIMA
  mensagem da pessoa, e as conversas com link do mesmo dia ficam cobertas por essa pergunta. Ela so
  sai em horario comercial (ajuste `pergunta_janela`: seg a sab, 08-11 e 14-17); fora dele, espera a
  proxima faixa, se ainda couber na janela de 24h da Meta. A nota vai logo depois do "Sim".

O QUE VOLTA NO TOQUE (o `id` do botao ou da linha), e a unica coisa que o motor confia:
    menu:<chave>      uma opcao do menu
    ia:sim:<chave>    a pessoa confirmou o que a IA propos
    ia:menu           a pessoa pediu o menu inteiro
    pos:sim | pos:nao a resposta da pergunta das 4h30
    nota:<bom|normal|ruim>  a nota da pesquisa (1..5 = a lista antiga)
    envio:...         resposta a um convite da carteira (tratada pelo modulo de envio, Fase E)
    reabrir:<numero>  o Ver da reabertura dos avisos internos (#1188, tratado pelo modulo de envio)
"""
import unicodedata
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from . import agenda, audio, boletos, casa, clientes_do_dia, internos, logos, pendencias, roteador, vaga
from .envio import com_nove, primeiro_nome
from .saida import MAX_BOTOES, Opcao, Saida

FUSO = ZoneInfo("America/Sao_Paulo")

# #1028: o que este processo deixou de mandar desde que subiu. Vai ao /saude do recepcionista, e
# existe para a etapa nao ser ela mesma um fracasso silencioso: regra que cala sem deixar rastro e
# justamente o que este projeto combate. ZERO NAO QUER DIZER DESLIGADA -- quer dizer que ninguem
# esbarrou nela, ou que o servico acabou de subir.
calados = {"lista_recusada": 0, "nao_entendo": 0}


@dataclass
class Pessoa:
    bsuid: str
    wa_id: str | None
    nome: str

    @property
    def para(self) -> str:
        # Responde-se pelo numero quando a Meta o manda; quem so tem nome de usuario, pelo BSUID.
        return self.wa_id or self.bsuid


@dataclass
class Midia:
    """#970: a foto ou o video que veio na mensagem (o arquivo fica na Meta ate alguem baixar)."""
    id: str
    tipo: str                     # foto | video
    mime: str = ""
    legenda: str = ""


@dataclass
class Documento:
    """#1036: o arquivo que nao e foto nem video (a logo de cliente chega assim).

    NAO e `midia`, e isso e deliberado: `campo.receber` toma tudo o que e `midia`, e logo de cliente
    nao e material de campo -- misturar poria uma logo no catalogo do marketing como foto de lavoura.
    """
    id: str
    mime: str = ""
    nome_arquivo: str = ""
    legenda: str = ""


@dataclass
class Audio:
    """#1238: o audio que veio na mensagem. So o de interno e transcrito (backend/audio.py)."""
    id: str
    mime: str = ""


@dataclass
class Entrada:
    """O que a pessoa fez, ja lido do aviso da Meta."""
    wamid: str
    pessoa: Pessoa
    toque: str | None = None      # o id do botao ou da linha tocada
    texto: str | None = None      # o que ela escreveu (ou None para audio, foto...)
    contexto: str | None = None   # a mensagem nossa a que ela respondeu
    midia: Midia | None = None    # #970: foto ou video (so o canal de campo a usa)
    documento: Documento | None = None   # #1036: a logo de cliente; #1098: o curriculo em PDF
    anuncio: str | None = None    # #1098: o `referral.source_id` de quem chegou por um anuncio
    enviado_em: datetime | None = None   # #1099: a hora em que a pessoa MANDOU (`msg.timestamp`)
    tipo: str = ""                # o `type` da Meta: text, interactive, button, image, reaction, sticker...
    audio: Audio | None = None    # #1238: o audio (so o de interno e transcrito)
    chegou_em: datetime | None = None    # #1929: a hora em que o aviso chegou AQUI (`eventos_meta.recebido_em`)


class Adiar(Exception):
    """#1929: esta mensagem espera `segundos` antes de ser respondida (a rajada: quem escreve "Olá!" e "Boa
    tarde" em seguida recebe UMA resposta). Quem levanta nao mandou nem gravou nada; `processar_pendentes`
    desfaz o que houver, deixa o evento sem `processado_em` e volta a ele depois da espera."""

    def __init__(self, segundos: float):
        super().__init__("adiada por %.1f s" % segundos)
        self.segundos = segundos


# ── leitura do aviso ────────────────────────────────────────────────────────

def ler_mensagem(valor: dict, msg: dict) -> Entrada:
    """`valor` e o `value` do aviso (com `contacts`), `msg` uma das `messages`."""
    contato = next((c for c in valor.get("contacts", [])
                    if c.get("wa_id") == msg.get("from") or c.get("user_id") == msg.get("from_user_id")),
                   (valor.get("contacts") or [{}])[0])
    bsuid = contato.get("user_id") or msg.get("from_user_id") or msg.get("from") or ""
    wa_id = contato.get("wa_id") or msg.get("from") or None
    pessoa = Pessoa(bsuid=bsuid, wa_id=wa_id, nome=(contato.get("profile") or {}).get("name", ""))
    e = Entrada(wamid=msg["id"], pessoa=pessoa, contexto=(msg.get("context") or {}).get("id"),
                anuncio=(msg.get("referral") or {}).get("source_id") or None)
    if str(msg.get("timestamp") or "").isdigit():
        from datetime import timezone
        e.enviado_em = datetime.fromtimestamp(int(msg["timestamp"]), tz=timezone.utc)
    tipo = msg.get("type")
    e.tipo = tipo or ""
    if tipo == "interactive":
        i = msg.get("interactive", {})
        e.toque = (i.get("button_reply") or i.get("list_reply") or {}).get("id")
    elif tipo == "button":   # o botao de resposta rapida de um MODELO (o convite)
        e.toque = (msg.get("button") or {}).get("payload")
    elif tipo == "text":
        e.texto = (msg.get("text") or {}).get("body", "")
    elif tipo in ("image", "video"):   # #970: lida so pelo canal de campo; para o resto segue "sem texto"
        m = msg.get(tipo) or {}
        if m.get("id"):
            e.midia = Midia(id=m["id"], tipo="foto" if tipo == "image" else "video",
                            mime=m.get("mime_type", ""), legenda=m.get("caption", "") or "")
    elif tipo == "document":   # #1036: a logo de cliente. Campo proprio, nao `midia` -- ver Documento
        d = msg.get("document") or {}
        if d.get("id"):
            e.documento = Documento(id=d["id"], mime=d.get("mime_type", ""),
                                    nome_arquivo=d.get("filename", "") or "",
                                    legenda=d.get("caption", "") or "")
    elif tipo == "audio":   # #1238: so o de interno, com `audio.transcrever` ligado, vira texto
        a = msg.get("audio") or {}
        if a.get("id"):
            e.audio = Audio(id=a["id"], mime=a.get("mime_type", "") or "")
    return e


# ── o menu ──────────────────────────────────────────────────────────────────

def _ajuste(con, chave, padrao=None):
    r = con.execute("SELECT valor FROM atendimento.ajustes WHERE chave = %s", (chave,)).fetchone()
    return r["valor"] if r else padrao


def _no(con, chave: str):
    return con.execute("SELECT * FROM atendimento.menu WHERE chave = %s AND ativo", (chave,)).fetchone()


def _filhos(con, no_id: int):
    return con.execute("SELECT * FROM atendimento.menu WHERE pai_id = %s AND ativo ORDER BY ordem",
                       (no_id,)).fetchall()


RAIZ = "raiz"                  # a arvore do cliente
RAIZ_INTERNA = "raiz_interna"  # a arvore de quem e da casa (#1031)
RAIZ_CARTEIRA = "raiz_carteira"  # o "outro assunto" do cliente da carteira (#1189)
RAIZES = (RAIZ, RAIZ_INTERNA, RAIZ_CARTEIRA)


def folhas_e_menus(con) -> list[dict]:
    """O que a IA pode propor: toda opcao ativa DA ARVORE DO CLIENTE, com o caminho ate ela.

    PARTE DA RAIZ DO CLIENTE, e nao de `pai_id IS NULL` como partia (#1031). Essa linha era o fio
    mais perigoso desta etapa: com a segunda raiz no banco e a CTE partindo de toda raiz, a IA
    passaria a alcancar a arvore interna, e um CLIENTE escrevendo texto livre poderia ouvir
    "Entendi que voce quer: Mandar foto do campo. E isso?". Nao e hipotese remota -- e o caminho de
    todo mundo que escreve em vez de tocar, e a IA e oferecida a toda conversa.
    """
    linhas = con.execute("""
        WITH RECURSIVE c AS (
            SELECT id, chave, rotulo, descricao, acao, ARRAY[]::text[] AS caminho
              FROM atendimento.menu WHERE chave = %s AND ativo
            UNION ALL
            SELECT m.id, m.chave, m.rotulo, m.descricao, m.acao, c.caminho || m.rotulo
              FROM atendimento.menu m JOIN c ON m.pai_id = c.id WHERE m.ativo)
        SELECT chave, rotulo, descricao, acao, caminho FROM c
         WHERE chave <> %s AND acao <> 'encerrar' ORDER BY chave""", (RAIZ, RAIZ)).fetchall()
    return [dict(r) for r in linhas]


# #1028: a lista que a Meta recusou nao e tentada de novo para aquele destino. Em 15/10/2026 um robo
# do outro lado (5511933157031) produziu 7 envios com 131026 Message undeliverable em 100 minutos, e
# e a nota do numero que libera o envio em degraus -- regra permanente 1 do projeto.
# O discriminador e o 131026, NUNCA o texto da mensagem: consertar pela lista AUTOMATICA esta
# descartado pelo critorio escrito dela ("so frases que gente pedindo algo nao escreve"), porque
# "nao consegui entender" e exatamente o que pessoa confusa escreve.
# E cala a LISTA, nao o destino: medido naquele numero, texto entregou 13 de 13 e lista falhou 7 de 7.
ERRO_NAO_ENTREGAVEL = "131026"


def lista_recusada(con, para: str) -> bool:
    """O WhatsApp desse destino ja recusou uma lista interativa? Entao nao mandamos outra."""
    return con.execute("""SELECT 1 FROM atendimento.enviadas
                           WHERE para = %s AND tipo = 'lista' AND erro LIKE %s LIMIT 1""",
                       (para, ERRO_NAO_ENTREGAVEL + "%")).fetchone() is not None


def perguntar(con, saida: Saida, pessoa: Pessoa, no, texto_antes: str = "", esconder: tuple = ()) -> str | None:
    """Manda a pergunta do no com os filhos como botoes (ate 3) ou lista (mais de 3).

    None quando a lista foi calada pelo #1028 -- e `_registrar` nao grava envio que nao aconteceu.
    `esconder`: chaves de filhos que esta pessoa nao ve (#1090: "Meus clientes" so para o piloto).
    """
    filhos = [f for f in _filhos(con, no["id"]) if f["chave"] not in esconder]
    opcoes = [Opcao("menu:%s" % f["chave"], f["rotulo"], f["descricao"]) for f in filhos]
    texto = (texto_antes + "\n\n" if texto_antes else "") + no["pergunta"]
    if len(opcoes) <= MAX_BOTOES:
        return saida.botoes(pessoa.para, texto, opcoes)
    if lista_recusada(con, pessoa.para):
        # o caminho de botoes acima NAO e calado: so a lista foi medida recusando (#1028)
        calados["lista_recusada"] += 1
        print("motor: %s ja recusou lista (131026): o menu '%s' nao foi mandado"
              % (pessoa.para, no["chave"]), flush=True)
        return None
    return saida.lista(pessoa.para, texto, "Ver opções", opcoes)


def dentro_do_horario(con, agora: datetime, chave: str = "horario", padrao=None) -> bool:
    h = _ajuste(con, chave, padrao or {})
    local = agora.astimezone(FUSO)
    if local.isoweekday() not in h.get("dias", []):
        return False
    hm = local.strftime("%H:%M")
    return any(ini <= hm < fim for ini, fim in h.get("faixas", []))


# Quando a pergunta "recebeu o atendimento?" pode sair (dono, 10/10/2026). Sabado entra para quem
# chamou sexta a tarde nao perder a janela de 24h ate segunda.
JANELA_DA_PERGUNTA = {"dias": [1, 2, 3, 4, 5, 6], "faixas": [["08:00", "11:00"], ["14:00", "17:00"]]}


def hora_da_pergunta(con, ultima: datetime) -> datetime:
    """4h30 depois da ultima mensagem, empurrada para a proxima faixa da janela da pergunta."""
    horas = float(_ajuste(con, "pergunta_horas", 4.5))
    j = _ajuste(con, "pergunta_janela", JANELA_DA_PERGUNTA)
    t = (ultima + timedelta(hours=horas)).astimezone(FUSO)
    for _ in range(8):
        if t.isoweekday() in j["dias"]:
            for ini, fim in sorted(j["faixas"]):
                a = t.replace(hour=int(ini[:2]), minute=int(ini[3:]), second=0, microsecond=0)
                b = t.replace(hour=int(fim[:2]), minute=int(fim[3:]), second=0, microsecond=0)
                if t < b:
                    return max(t, a)
        t = (t + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    return ultima + timedelta(hours=horas)   # janela sem dia nenhum: como era


# #1031: a linha de quem chegou ao proprio destino. Diz o que aconteceu e oferece o caminho de
# volta, em vez de mandar a pessoa conversar consigo mesma.
ESSE_E_VOCE = ("Esse atendimento é você mesmo, {nome}. Se quiser falar com outra pessoa da equipe, "
               "escreva *menu* e escolha outro caminho.")


def mandar_link(con, saida: Saida, pessoa: Pessoa, no, agora: datetime) -> str:
    """O destino. `link_formato` (ajuste): `cartao` (o padrao, decisao do dono no ensaio de
    09/10/2026: o endereco solto "nao sai bonito") manda o texto e depois o cartao de contato de
    quem atende; `texto` manda o endereco wa.me no texto, como era."""
    d = con.execute("SELECT nome, whatsapp FROM atendimento.destinos WHERE id = %s",
                    (no["destino_id"],)).fetchone()
    if internos.destino_proprio(con, pessoa.wa_id, no["destino_id"]):
        # #1031: ninguem recebe o proprio cartao. Medido em 15/10/2026: o Benedito percorreu o menu
        # de cliente e recebeu o cartao de contato DELE MESMO tres vezes, por ser o destino de
        # Fretes. A conversa segue marcada com link (ela chegou ao fim do caminho); o que nao sai e
        # o cartao, porque mandar a pessoa conversar consigo e a unica resposta que nao serve.
        print("motor: %s escolheu o destino que e ele mesmo (%s): sem cartao" % (pessoa.wa_id, d["nome"]), flush=True)
        # #1036: por `primeiro_nome` e nao `.split()[0]` -- este nome vem da tela Destinos, que e
        # bem escrita, mas a mesma funcao serve ao nome do ERP, que vem em caixa alta.
        return saida.texto(pessoa.para, ESSE_E_VOCE.format(nome=primeiro_nome(d["nome"])))
    cartao = _ajuste(con, "link_formato", "cartao") == "cartao"
    partes = []
    if no["texto_antes"]:
        partes.append(no["texto_antes"])
    if cartao:
        partes.append(_ajuste(con, "link_cartao", "Para falar com {nome}, toque em Conversar no contato abaixo.")
                      .format(nome=d["nome"].split()[0]))
    else:
        partes.append(_ajuste(con, "link", "{nome}: {link}").format(
            nome=d["nome"], link="https://wa.me/%s" % d["whatsapp"]))
    if not dentro_do_horario(con, agora):
        partes.append(_ajuste(con, "fora_do_horario", ""))
    w = saida.texto(pessoa.para, "\n\n".join(p for p in partes if p))
    if cartao:
        w = saida.contato(pessoa.para, d["nome"], d["whatsapp"])
    return w


# ── a conversa ──────────────────────────────────────────────────────────────

def _conversa_aberta(con, pessoa: Pessoa):
    return con.execute("""SELECT * FROM atendimento.conversas WHERE bsuid = %s AND situacao = 'em_curso'
                           ORDER BY id DESC LIMIT 1""", (pessoa.bsuid,)).fetchone()


def _ultima_pergunta(con, pessoa: Pessoa):
    """A conversa que levou a ultima pergunta: a resposta vale para todas as que ela cobre."""
    return con.execute("""SELECT * FROM atendimento.conversas WHERE bsuid = %s AND pergunta_da = id
                           ORDER BY pergunta_feita_em DESC, id DESC LIMIT 1""", (pessoa.bsuid,)).fetchone()


def _conversa_retomada(con, pessoa: Pessoa, agora: datetime):
    """A ultima conversa desta pessoa que a OlivIA retomou e que voltou a parar (ate 24 h): reaberta."""
    c = con.execute("""SELECT * FROM atendimento.conversas
                        WHERE bsuid = %s AND situacao = 'parou_no_meio' AND retomada_em IS NOT NULL
                          AND retomada_em > %s ORDER BY id DESC LIMIT 1""",
                    (pessoa.bsuid, agora - timedelta(hours=24))).fetchone()
    if c:
        con.execute("UPDATE atendimento.conversas SET situacao = 'em_curso' WHERE id = %s", (c["id"],))
    return c


def _chegou(con, pessoa: Pessoa, conversa, agora: datetime) -> None:
    """Toda mensagem conta como a ultima interacao, e a pergunta ainda nao feita anda junto."""
    con.execute("UPDATE atendimento.conversas SET ultimo_toque_em = %s WHERE id = %s", (agora, conversa["id"]))
    _empurrar_a_pergunta(con, pessoa, agora)


def _empurrar_a_pergunta(con, pessoa: Pessoa, agora: datetime) -> None:
    """As 4h30 contam da ultima mensagem da pessoa, inclusive do "obrigado" que nao abre conversa."""
    con.execute("""UPDATE atendimento.conversas SET pergunta_em = %s
                    WHERE bsuid = %s AND situacao = 'com_link' AND pergunta_feita_em IS NULL""",
                (hora_da_pergunta(con, agora), pessoa.bsuid))


def _nova_conversa(con, pessoa: Pessoa, agora: datetime, origem: str = "mensagem"):
    # Uma conversa que ficou em curso sem link e a pessoa voltou: a antiga parou no meio (a de vaga,
    # #1098, termina com ou sem curriculo).
    con.execute("UPDATE atendimento.conversas SET situacao = " + _SITUACAO_DA_PARADA +
                " WHERE bsuid = %s AND situacao = 'em_curso'", (pessoa.bsuid,))
    c = con.execute("""INSERT INTO atendimento.conversas (bsuid, wa_id, nome_perfil, iniciada_em, ultimo_toque_em, origem)
                          VALUES (%s, %s, %s, %s, %s, %s) RETURNING *""",
                    (pessoa.bsuid, pessoa.wa_id, pessoa.nome, agora, agora, origem)).fetchone()
    # #969: quem e, pelo cadastro do ERP. So o retrato na conversa: o caminho nao muda por isso.
    quem = agenda.reconhecer(con, pessoa.wa_id)
    if quem:
        c = con.execute("""UPDATE atendimento.conversas
                              SET erp_cadastros = %(erp_cadastros)s, erp_codigo = %(erp_codigo)s,
                                  erp_nome = %(erp_nome)s, erp_papeis = %(erp_papeis)s,
                                  erp_contato_setor = %(erp_contato_setor)s, erp_contato_nome = %(erp_contato_nome)s
                            WHERE id = %(id)s RETURNING *""", dict(quem, id=c["id"])).fetchone()
    # #2543 (D1, D2): com a chave, o ponto de partida que a ficha deu fica na conversa (a ficha ao setor e a Recepcao
    # o leem). Desligada, a coluna fica vazia e nada muda.
    from . import quem_e
    if quem and quem_e.ligado(con):
        ponto = quem_e.partida(quem_e.ficha(con, pessoa.wa_id, agora))
        if ponto:
            c = con.execute("UPDATE atendimento.conversas SET finalidade_reconhecida = %s WHERE id = %s RETURNING *",
                            (ponto, c["id"])).fetchone()
    return c


def _registrar(con, conversa_id, para, tipo, resumo, wamid):
    if not wamid:
        return   # #1028: envio calado nao deixa linha -- enviadas conta o que a Meta aceitou
    con.execute("""INSERT INTO atendimento.enviadas (wamid, conversa_id, para, tipo, resumo)
                   VALUES (%s, %s, %s, %s, %s)""", (wamid, conversa_id, para, tipo, resumo[:200]))


def _tocar(con, conversa, no, agora):
    con.execute("""UPDATE atendimento.conversas
                      SET no_atual_id = %s, caminho = caminho || %s::text, ultimo_toque_em = %s
                    WHERE id = %s""", (no["id"], no["rotulo"], agora, conversa["id"]))


FORNECEDOR_QUE_OFERECE = "fornecedores.ainda"
SEM_DEMANDA = ("No momento não temos demanda aberta para novos fornecedores. A sua mensagem fica registrada "
               "aqui e, havendo demanda, a nossa equipe retorna. Obrigado pelo contato.")


def filtra_fornecedor(con) -> bool:
    """O mesmo ajuste que a OlivIA le (`olivia.filtra_fornecedor`; ausente = ligado). Sem restart."""
    return _ajuste(con, "olivia.filtra_fornecedor", True) is not False


def _apresentar_antes_do_cartao(con, saida: Saida, pessoa: Pessoa, conversa, no) -> None:
    """Dono, 18/11/2026: "nao simplesmente jogar o cartao na tela". O #1660 garantiu a frase no caminho em que
    a OlivIA passa o contato; em 24/11 (conversa 375) o cartao do consultor saiu sozinho, pelo toque nos botoes
    do Comercial. Na conversa que ela conduz, a folha do Comercial tocada no menu ganha a mesma apresentacao --
    a nao ser que ela ja tenha apresentado quem atende nesta conversa."""
    if not no["chave"].startswith("comercial.") or conversa.get("conduzida_por") != "olivia" or not no["destino_id"]:
        return
    if con.execute("""SELECT 1 FROM atendimento.enviadas WHERE conversa_id = %s AND resumo LIKE 'olivia: fala%%'
                         AND resumo ILIKE '%%quem atende%%' LIMIT 1""", (conversa["id"],)).fetchone():
        return
    d = con.execute("SELECT nome FROM atendimento.destinos WHERE id = %s", (no["destino_id"],)).fetchone()
    if not d or not (d["nome"] or "").strip():
        return
    texto = "Na sua região quem atende é o nosso consultor %s. Segue o contato dele." % primeiro_nome(d["nome"])
    w = saida.texto(pessoa.para, texto)
    _registrar(con, conversa["id"], pessoa.para, "texto", "olivia: fala: %s" % texto, w)


def escolher(con, saida: Saida, pessoa: Pessoa, conversa, no, agora: datetime, apresentada: bool = False) -> None:
    """A pessoa escolheu `no` (tocando, ou confirmando o que a IA propos). `apresentada`: quem chama ja disse
    quem atende (a OlivIA, em `passar_contato` e no cartao do lead), e a frase nao sai de novo aqui."""
    _tocar(con, conversa, no, agora)
    if no["acao"] == "menu":
        w = perguntar(con, saida, pessoa, no)
        _registrar(con, conversa["id"], pessoa.para, "botoes", no["pergunta"], w)
    elif no["acao"] == "destino" and no["chave"] == FORNECEDOR_QUE_OFERECE and filtra_fornecedor(con):
        # dono, 30/11/2026: quem quer VENDER a Renascer nao recebe contato -- nem pela OlivIA (que nao oferece
        # mais esta opcao) nem tocando no menu. A linha fixa, e a conversa encerra.
        w = saida.texto(pessoa.para, SEM_DEMANDA)
        con.execute("UPDATE atendimento.conversas SET situacao = 'encerrada' WHERE id = %s", (conversa["id"],))
        _registrar(con, conversa["id"], pessoa.para, "texto", "diz: %s (sem demanda)" % no["chave"], w)
    elif no["acao"] == "destino":
        if not apresentada:
            _apresentar_antes_do_cartao(con, saida, pessoa, conversa, no)
        # #2543 (D3, D5, D8): a conversa reconhecida pelo cadastro chega ao setor com a ficha de quem e
        from . import quem_e
        quem_e.mandar_ao_setor(con, saida, conversa, no["destino_id"], agora)
        w = mandar_link(con, saida, pessoa, no, agora)
        con.execute("""UPDATE atendimento.conversas
                          SET situacao = 'com_link', destino_id = %s, link_em = %s, pergunta_em = %s
                        WHERE id = %s""", (no["destino_id"], agora, hora_da_pergunta(con, agora), conversa["id"]))
        _registrar(con, conversa["id"], pessoa.para, "texto", "link: %s" % no["chave"], w)
    elif no["acao"] == "texto":
        # #1031: o no diz a sua linha e PARA. Serve a opcao interna que explica o canal de campo:
        # nao leva a destino nem abre submenu, porque o que vem depois e a pessoa mandar a foto.
        w = saida.texto(pessoa.para, no["pergunta"])
        _registrar(con, conversa["id"], pessoa.para, "texto", "diz: %s" % no["chave"], w)
    elif no["acao"] == "vaga":
        # #1098: o Trabalhe conosco abre a conversa da vaga (requisitos, so PDF, a pre-triagem)
        vaga.do_menu(con, saida, pessoa, conversa, no, agora)
    elif no["acao"] == "clientes":
        # #1090 etapa 3: um cliente da fila por vez; o consultor conta como foi
        clientes_do_dia.do_menu(con, saida, pessoa, conversa, no, agora)
    elif no["acao"] == "menu_cliente":
        # #1031: a saida de quem e da casa para o atendimento de cliente -- e por onde falar com um
        # colega continua acontecendo, ja que "falar com um colega" nao e opcao do menu interno.
        mostrar_menu(con, saida, pessoa, conversa, False)
    else:   # encerrar
        w = saida.texto(pessoa.para, _ajuste(con, "encerrar", "Obrigado."))
        con.execute("UPDATE atendimento.conversas SET situacao = 'encerrada' WHERE id = %s", (conversa["id"],))
        _registrar(con, conversa["id"], pessoa.para, "texto", "encerrar", w)


def mostrar_menu(con, saida: Saida, pessoa: Pessoa, conversa, com_boas_vindas: bool) -> None:
    raiz = _no(con, RAIZ)
    antes = _ajuste(con, "boas_vindas", "") if com_boas_vindas else ""
    w = perguntar(con, saida, pessoa, raiz, antes)
    con.execute("UPDATE atendimento.conversas SET no_atual_id = %s WHERE id = %s", (raiz["id"], conversa["id"]))
    _registrar(con, conversa["id"], pessoa.para, "lista", "menu principal", w)


def mostrar_menu_interno(con, saida: Saida, pessoa: Pessoa, conversa) -> None:
    """O menu da casa (#1031), chamando a pessoa PELO NOME (#1036).

    Sem boas-vindas de cliente: quem e da casa nao precisa ser acolhido.

    O TEXTO E CADASTRO e o NOME E CODIGO: a `pergunta` do no traz `{nome}` e aqui ele e formatado
    com `primeiro_nome`, que tambem resolve a caixa alta do ERP ("BENEDITO  VASKEVICZ" ->
    "Benedito"). Quem editar a frase e tirar o marcador recebe a frase SEM o nome, nao um erro --
    e por isso o `format` nao pode ser usado cru aqui.

    Se a raiz interna nao existir (migracao 018 nao aplicada), cai no menu do cliente -- degradar
    para o comportamento de antes e melhor que nao responder a ninguem.
    """
    raiz = _no(con, RAIZ_INTERNA)
    if not raiz:
        print("motor: raiz_interna ausente (migracao 018?): menu de cliente", flush=True)
        mostrar_menu(con, saida, pessoa, conversa, True)
        return
    quem = internos.quem_e(con, pessoa.wa_id)
    raiz = dict(raiz)
    raiz["pergunta"] = (raiz["pergunta"] or "").replace("{nome}", primeiro_nome((quem or {}).get("nome") or ""))
    # #1090 etapa 3: "📋 Meus clientes" so para quem esta no piloto
    esconder = () if clientes_do_dia.consultor(con, pessoa.wa_id) else ("interna.clientes",)
    w = perguntar(con, saida, pessoa, raiz, esconder=esconder)
    con.execute("UPDATE atendimento.conversas SET no_atual_id = %s WHERE id = %s", (raiz["id"], conversa["id"]))
    # "botoes" e nao "lista": sao duas opcoes, e `perguntar` manda botoes com MAX_BOTOES ou menos
    _registrar(con, conversa["id"], pessoa.para, "botoes", "menu da casa", w)


NAO_ENTENDO = ("Recebi, mas por aqui eu entendo texto e os botões. Me conta em uma linha o que você "
               "precisa.")

# #1027 (dono, 15/10/2026): ARQUIVO tem linha propria. A Yasmin mandou um PDF de apresentacao e
# recebeu a frase de cima, que nao diz POR QUE o arquivo nao serve nem abre caminho. A de cima fica
# para figurinha, localizacao, contato e `unsupported`.
# SO ESTES TRES TIPOS, e a lista e curta de proposito: `document` e o unico caso medido (2 envios);
# imagem fica fora porque de quem e da equipe ela e o canal de campo e de cliente NUNCA chegou (0);
# e `unsupported` fica fora porque os 13 sao do robo do #1028 -- chamar aquilo de arquivo seria
# dizer a quem mandou uma coisa falsa.
TIPOS_DE_ARQUIVO = ("document", "audio", "video")
NAO_ABRO_ARQUIVO = ("Recebi o arquivo, mas não consigo abrir arquivo por aqui. Me conte em uma linha "
                    "o que você precisa, ou escreva *menu* para ver as opções.")


def linha_do_que_nao_leio(tipo: str | None) -> str:
    return NAO_ABRO_ARQUIVO if tipo in TIPOS_DE_ARQUIVO else NAO_ENTENDO

# #1028: o teto do "nao entendo". POR DESTINO e nao por conversa, de proposito -- a linha so e
# registrada quando ha conversa aberta, entao contar por conversa deixaria o caso SEM conversa
# sempre em zero, que e justamente onde o teto precisa engatar.
# Medido em 15/10/2026: gente de verdade levou UM "nao entendo" cada (tres casos em 169 envios); o
# robo levou 13 numa conversa. O teto tem folga de 100% sobre o pior caso real.
TETO_NAO_ENTENDO = 2
TETO_JANELA_H = 24
JANELA_NAO_ENTENDO = timedelta(hours=TETO_JANELA_H)


def _ja_avisou_bastante(con, para: str, agora: datetime) -> bool:
    """Ja mandamos a linha curta TETO_NAO_ENTENDO vezes para esse destino na janela? (#1028)

    LIMITE CONHECIDO: a linha curta so e REGISTRADA quando ha conversa aberta (ver o `if aberta` no
    fim de `processar`), entao o teto so engata nesse caso -- que era o do robo de 15/10 (conversa
    34, 13 linhas). Um robo que mandasse so `unsupported`, sem nunca escrever texto, nao abriria
    conversa e nao seria contado. Fechar isso exigiria gravar linha de envio calado, o que a spec
    deste chamado decidiu NAO fazer (nada escrito nesta etapa); se acontecer, e chamado proprio.
    """
    r = con.execute("""SELECT count(*) AS n FROM atendimento.enviadas
                        WHERE para = %s AND resumo LIKE 'nao entendo:%%' AND enviada_em > %s""",
                    (para, agora - JANELA_NAO_ENTENDO)).fetchone()
    return r["n"] >= TETO_NAO_ENTENDO


LISTA_ANTIGA = "Essa lista é antiga; escolha de novo aqui:"


def _no_atual(con, conversa):
    """O no cujas opcoes estao na tela da pessoa (o ultimo escolhido, ou a raiz); None sem nenhum."""
    if not conversa or not conversa["no_atual_id"]:
        return None
    return con.execute("SELECT * FROM atendimento.menu WHERE id = %s AND ativo", (conversa["no_atual_id"],)).fetchone()


def _no_por_id(con, toque: str):
    """O toque numerico de uma lista antiga: quando e o id de um no ativo, e esse no."""
    if not (toque or "").strip().isdigit():
        return None
    # #1031: as DUAS raizes ficam fora. Um toque numerico que acertasse o id da raiz interna poria
    # um cliente dentro da arvore da casa -- e e justamente de lista velha que vem esse toque.
    return con.execute("""SELECT * FROM atendimento.menu
                           WHERE id = %s AND ativo AND chave <> ALL(%s)""",
                       (int(toque), list(RAIZES))).fetchone()


def _sem_acento(t: str) -> str:
    return unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower().strip()


def casar_opcao(con, ia, no, texto: str):
    """O texto escrito contra as opcoes do no onde a pessoa esta. Devolve (certo, parecido): `certo`
    e o UNICO filho cujo rotulo (ou o fim da chave) e o texto, sem acento nem maiuscula ("Sc" = SC,
    "revenda" = Revendedor); `parecido` e o que a IA, restrita a esses filhos, propoe quando nao ha
    casamento exato. Os dois None: nada aqui, segue o caminho de antes."""
    t = _sem_acento(texto)
    if not no or not t or len(t) > 80:
        return None, None
    filhos = [f for f in _filhos(con, no["id"]) if f["acao"] != "encerrar"]
    if not filhos:
        return None, None
    exatos = [f for f in filhos if _sem_acento(f["rotulo"]) == t or f["chave"].rsplit(".", 1)[-1] == t
              or _sem_acento(f["rotulo"]).split()[0] == t]
    if len(exatos) == 1:
        return exatos[0], None
    if ia is None:
        return None, None
    try:
        chave = ia.classificar(texto, [{"chave": f["chave"], "rotulo": f["rotulo"], "descricao": f["descricao"],
                                        "acao": f["acao"], "caminho": []} for f in filhos])
    except Exception:   # noqa: BLE001 -- a IA nunca derruba o atendimento
        chave = None
    parecido = next((f for f in filhos if chave and f["chave"] == chave), None)
    return None, parecido


def reperguntar(con, saida: Saida, pessoa: Pessoa, conversa, aviso: str) -> None:
    """A pergunta do no atual de novo, com uma linha antes (se houver); sem no, o menu (com a linha)."""
    no = _no_atual(con, conversa)
    if no and no["chave"] != "raiz" and _filhos(con, no["id"]):
        w = perguntar(con, saida, pessoa, no, aviso)
        _registrar(con, conversa["id"], pessoa.para, "botoes", "de novo: %s" % no["chave"], w)
        return
    if aviso:
        w = saida.texto(pessoa.para, aviso)
        _registrar(con, conversa["id"], pessoa.para, "texto", "lista antiga", w)
    mostrar_menu(con, saida, pessoa, conversa, False)


def propor(con, saida: Saida, ia, pessoa: Pessoa, conversa, texto: str, com_boas_vindas: bool, no=None,
           antes: str = "") -> None:
    """Quem escreveu: a IA propoe; sem proposta (ou sem IA), o menu. `no` ja proposto (pelas opcoes
    do no atual, #988) pula a IA sobre a arvore inteira. `antes`: a linha que vai antes da proposta
    quando nao ha boas-vindas (o representante, no portao do #1189)."""
    chave = None
    if no is None and ia is not None and texto.strip():
        try:
            chave = ia.classificar(texto, folhas_e_menus(con))
        except Exception:   # noqa: BLE001 -- a IA nunca derruba o atendimento
            chave = None
    no = no if no is not None else (_no(con, chave) if chave else None)
    if not no or no["chave"] == "raiz" or no["acao"] == "encerrar":
        mostrar_menu(con, saida, pessoa, conversa, com_boas_vindas)
        return
    explica = no["descricao"] or no["rotulo"]
    antes = _ajuste(con, "boas_vindas", "") + "\n\n" if com_boas_vindas else (antes + "\n\n" if antes else "")
    w = saida.botoes(pessoa.para, "%sEntendi que você quer: %s. É isso?" % (antes, explica),
                     [Opcao("ia:sim:%s" % no["chave"], "Sim"), Opcao("ia:menu", "Ver todas as opções")])
    con.execute("UPDATE atendimento.conversas SET ia_proposta_id = %s WHERE id = %s", (no["id"], conversa["id"]))
    _registrar(con, conversa["id"], pessoa.para, "botoes", "ia propos %s" % no["chave"], w)


def fechar_do_menu_interno(con, pessoa: Pessoa, agora: datetime, situacao: str) -> None:
    """#1097: a foto ou a logo chegou depois de "Foto do campo" (opcao `texto` do menu da casa): a
    conversa termina com o que chegou, e nao "parou no meio". So a ultima conversa da pessoa nas 24 h,
    em curso ou parada, cuja ultima escolha foi uma opcao `texto`; a segunda foto do lote ja nao acha
    nenhuma e nao muda nada. Conversa de cliente nunca passa por esse no."""
    con.execute("""UPDATE atendimento.conversas c SET situacao = %s
                    WHERE c.id = (SELECT c2.id FROM atendimento.conversas c2
                                    JOIN atendimento.menu n ON n.id = c2.no_atual_id AND n.acao = 'texto'
                                   WHERE c2.bsuid = %s AND c2.situacao IN ('em_curso', 'parou_no_meio')
                                     AND c2.iniciada_em > %s
                                   ORDER BY c2.id DESC LIMIT 1)""",
                (situacao, pessoa.bsuid, agora - timedelta(hours=24)))


# ── o portao do cliente da carteira (#1189, dono 28/10/2026) ─────────────────
# "Se clientes comecarem a voltar, precisamos ajustar o atendimento personalizado, nao podemos ligar
# no fluxo geral." O cliente que recebeu um envio da carteira nos ultimos 30 dias e escreve recebe o
# contato do REPRESENTANTE dele e, para outro assunto, o menu `raiz_carteira`: boleto e nota, carga,
# qualidade (os destinos de sempre) e "Falar com a empresa" (o dono: o comercial de quem nao quer o
# representante, e a reclamacao -- "cliente quer reclamar, estiver zangado, ai fala comigo").
# A linha do representante sai UMA vez por dia. O texto que nao diz assunto, depois dela no mesmo dia,
# fica anotado e nao recebe nada: do outro lado pode estar a resposta automatica do WhatsApp Business
# do cliente, e duas maquinas nao ficam se respondendo.

PORTAO_RESUMO = "portao do cliente"
OBRIGADO = "Obrigado pela mensagem!"
SEM_REPRESENTANTE = "Sobre o que você quer falar? Escolha abaixo."


def _portao_hoje(con, para: str, agora: datetime) -> bool:
    return con.execute("""SELECT 1 FROM atendimento.enviadas
                           WHERE para = %s AND resumo LIKE %s
                             AND (enviada_em AT TIME ZONE 'America/Sao_Paulo')::date = %s LIMIT 1""",
                       (para, PORTAO_RESUMO + "%", agora.astimezone(FUSO).date())).fetchone() is not None


def _registrar_portao(con, conversa_id, para, tipo, erp_codigo, wamid, agora: datetime) -> None:
    """Como `_registrar`, com a hora de agora: e por ela que `_portao_hoje` conta o dia."""
    if wamid:
        con.execute("""INSERT INTO atendimento.enviadas (wamid, conversa_id, para, tipo, resumo, enviada_em)
                       VALUES (%s, %s, %s, %s, %s, %s)""",
                    (wamid, conversa_id, para, tipo, "%s: %s" % (PORTAO_RESUMO, erp_codigo or ""), agora))


def assunto_da_carteira(con, ia, raiz, texto: str):
    """(certo, parecido) entre as opcoes da `raiz_carteira`. O texto curto vai por `casar_opcao`
    (o casamento exato, e a IA restrita); o longo -- a reclamacao costuma ser longa -- direto a IA,
    que `casar_opcao` nao chama acima de 80 letras."""
    if len(_sem_acento(texto)) <= 80:
        return casar_opcao(con, ia, raiz, texto)
    if ia is None:
        return None, None
    filhos = [f for f in _filhos(con, raiz["id"]) if f["acao"] != "encerrar"]
    try:
        chave = ia.classificar(texto, [{"chave": f["chave"], "rotulo": f["rotulo"], "descricao": f["descricao"],
                                        "acao": f["acao"], "caminho": []} for f in filhos])
    except Exception:   # noqa: BLE001 -- a IA nunca derruba o atendimento
        chave = None
    return None, next((f for f in filhos if chave and f["chave"] == chave), None)


def portao_do_cliente(con, saida: Saida, ia, e: Entrada, agora: datetime, envio, origem: str = "mensagem") -> bool:
    """True = a mensagem foi tratada aqui e NAO segue para o menu geral nem para a OlivIA geral.

    So a mensagem que ABRIRIA conversa: toque (o do proprio portao inclusive) e quem ja esta numa
    conversa seguem o caminho de sempre, que conhece a `raiz_carteira` como no atual.

    `origem` (#1204): 'portao_retroativo' quando quem chama e o script, e nao a mensagem chegando --
    a conversa nasce dizendo que fomos nos que escrevemos, e a Recepcao nao a conta como chegada."""
    p = e.pessoa
    if envio is None or e.toque or e.tipo == "reaction":
        return False
    if _ajuste(con, "portao.ligado", True) is False:
        return False
    raiz = _no(con, RAIZ_CARTEIRA)
    if not raiz or internos.e_interno(con, p.wa_id) or _conversa_aberta(con, p) is not None:
        return False
    d = envio.convidado_recente(con, p.wa_id, agora)
    if not d:
        return False
    if e.texto:
        envio.tratar_texto_de_convidado(con, e, agora)
        # a resposta automatica e o "obrigado" depois do link: as regras de sempre (silencio, "por nada")
        if depois_do_atendimento(con, saida, p, e.texto, agora):
            return True
    ja = _portao_hoje(con, p.para, agora)
    if ja and not e.texto:
        return False   # a foto ou o audio depois da linha de hoje: a linha curta de sempre
    certo, parecido = assunto_da_carteira(con, ia, raiz, e.texto) if e.texto else (None, None)
    if ja and not (certo or parecido):
        print("portao: %s escreveu de novo sem assunto (%s): anotado, sem resposta" % (p.para, e.wamid), flush=True)
        return True
    conversa = _nova_conversa(con, p, agora, origem)
    _chegou(con, p, conversa, agora)
    con.execute("UPDATE atendimento.conversas SET no_atual_id = %s WHERE id = %s", (raiz["id"], conversa["id"]))
    conversa = _conversa_aberta(con, p)
    representante = envio.linha_do_representante(d)
    linha = "" if ja else "\n\n".join(x for x in (OBRIGADO, representante) if x)
    if certo:
        if linha:
            _registrar_portao(con, conversa["id"], p.para, "texto", d["erp_codigo"], saida.texto(p.para, linha), agora)
        escolher(con, saida, p, conversa, certo, agora)
    elif parecido:
        propor(con, saida, ia, p, conversa, e.texto, False, no=parecido, antes=linha)
        if linha:
            # a proposta levou a linha do representante: e ela que conta o dia
            con.execute("""UPDATE atendimento.enviadas SET resumo = %s, enviada_em = %s
                            WHERE id = (SELECT max(id) FROM atendimento.enviadas WHERE conversa_id = %s)""",
                        ("%s: %s" % (PORTAO_RESUMO, d["erp_codigo"] or ""), agora, conversa["id"]))
    else:
        pergunta = dict(raiz)
        if not representante:
            pergunta["pergunta"] = SEM_REPRESENTANTE
        w = perguntar(con, saida, p, pergunta, linha)
        if w is None and linha:
            w = saida.texto(p.para, linha)   # #1028: a lista calada para este numero; o representante sai
        _registrar_portao(con, conversa["id"], p.para, "lista", d["erp_codigo"], w, agora)
    return True


def tratar(con, saida: Saida, ia, e: Entrada, agora: datetime, envio=None, campo=None,
           pular_pendencias: bool = False, olivia=None) -> None:
    """Uma mensagem que chegou. `envio` trata as respostas ao convite da carteira (Fase E);
    `campo` (#970) toma a foto ou o video de equipe/representante e as respostas as perguntas dele,
    antes de qualquer conversa de atendimento abrir. `olivia` (#1520): a voz da OlivIA para quem e de
    fora, so com a chave `OLIVIA_FALA` ligada; None = o menu de sempre."""
    p = e.pessoa
    # #1620: quem recebeu o material personalizado e manda QUALQUER coisa (texto, toque, foto, audio) abriu a
    # janela: as artes pendentes ficam anotadas para sair no minuto. Antes de decidir o caminho, e nao manda nada.
    if envio is not None and p.wa_id and not pular_pendencias and hasattr(envio, "reabrir_material"):
        envio.reabrir_material(con, p.wa_id, agora)
    # #1542: "Recebi e estou ciente" do termo de reprovacao. Nao abre menu nem OlivIA.
    if e.toque and e.toque.startswith("termo:ciente:"):
        from . import termo_erp
        termo_erp.tocar(con, saida, e, agora)
        return
    # #1664: quem recebeu um AVISO DE CONTRATO (hoje, o termo de reprovacao) e escreve dentro do prazo recebe
    # a resposta padrao e o cartao do contato legal, e o contato e avisado. Antes do portao do cliente, que o
    # trataria como cliente da carteira. So com a chave `cooperante.resposta_padrao` ligada; toque de botao
    # segue o caminho de sempre; False (chave desligada, sem aviso, erro) segue a corrente de hoje.
    if not e.toque:
        from . import cooperante
        if cooperante.tratar(con, saida, e, agora):
            return
    # #1927 B: "Receber o PDF" do pedido de venda. Nao abre menu nem OlivIA.
    if e.toque and e.toque.startswith("pedido:"):
        from . import pedido_erp
        pedido_erp.tocar(con, saida, e, agora)
        return
    if e.toque and e.toque.startswith("envio:"):
        if envio is not None:
            envio.tratar_toque(con, saida, e, agora)
        return
    # #1188: o Ver da reabertura solta os avisos guardados. Nao abre o menu nem a OlivIA.
    if e.toque and e.toque.startswith("reabrir:"):
        if envio is not None:
            envio.tratar_reabrir(con, saida, e, agora)
        if p.wa_id and com_nove(p.wa_id) == com_nove(e.toque.partition(":")[2]):
            pendencias.soltar_agora(con, saida, p.wa_id, agora)   # #1222: o chamado que esperava o Ver
        return
    # #1238: os botoes da duvida do roteador ("E sobre ...?", a lista dos assuntos). "Outro assunto"
    # devolve o texto guardado, e a corrente roda de novo sem o roteador e sem a oferta do chamado.
    if e.toque and e.toque.startswith("rot:"):
        r = roteador.tocar(con, saida, ia, e, agora, campo)
        if isinstance(r, str):
            tratar(con, saida, ia, replace(e, texto=r, toque=None, contexto=None), agora, envio, campo,
                   pular_pendencias=True, olivia=olivia)
        return
    # #1222: o chamado no WhatsApp, no TOPO da corrente -- a resposta CITADA a uma mensagem de
    # pendencia, os toques `pend:` e o motivo do "Nao ficou bom" nao tem duvida, e nenhum filtro
    # abaixo pode toma-los (o texto de interno viraria a legenda da proxima foto). "Outro assunto"
    # devolve o texto, e a corrente roda de novo sem este degrau.
    # 08/12/2026 (o Benedito e o banner do frete): a resposta AUTOMATICA do WhatsApp de quem e da casa ao que
    # mandamos (banner, aviso, chamado) nao e resposta de ninguem. Fica sem resposta e NAO segue a corrente: mais
    # abaixo ela poderia ser levada a um chamado aberto como se a pessoa tivesse escrito.
    if (e.texto and not e.toque and not e.contexto and p.wa_id and automatica_a_mensagem_nossa(con, p, e.texto, agora)
            and internos.e_interno(con, p.wa_id)):
        print("motor: resposta automatica de quem e da casa (%s): sem resposta" % e.wamid, flush=True)
        return
    if not pular_pendencias:
        r = pendencias.tratar(con, saida, e, agora)
        if isinstance(r, Entrada):   # #1528: o arquivo era de "Outro assunto" -- segue a corrente de sempre
            tratar(con, saida, ia, r, agora, envio, campo, pular_pendencias=True, olivia=olivia)
            return
        if isinstance(r, str):
            tratar(con, saida, ia, replace(e, texto=r, toque=None, contexto=None), agora, envio, campo,
                   pular_pendencias=True, olivia=olivia)
            return
        if r:
            return
        # o "Bom dia" que encontra mensagem esperando: so as mensagens, sem o menu da casa (decisao 7)
        if (e.texto and not e.toque and p.wa_id and internos.pede_menu(e.texto) and pendencias.ligado(con)
                and internos.e_interno(con, p.wa_id)):
            soltos = pendencias.soltar_agora(con, saida, p.wa_id, agora) if pendencias.tem_esperando(con, p.wa_id) else 0
            if envio is not None:
                soltos += envio.soltar_guardados(con, saida, com_nove(p.wa_id), agora)
            if soltos:
                return
    # #1238: o ROTEADOR com contexto por contato. So com a chave ligada, para interno, texto sem citar e
    # sem toque (a citacao ja foi resolvida acima, sem duvida), e sem o "bom dia" que pede o menu da casa.
    # A foto ou o video de ate 2 min com o grupo aberto vence antes de perguntar a OlivIA (spec). Sem
    # assunto aberto, ou "nenhum" com um assunto so, a corrente de baixo segue como sempre.
    if (not pular_pendencias and e.texto and not e.toque and not e.contexto and roteador.ligado(con)
            and not internos.pede_menu(e.texto) and internos.e_interno(con, p.wa_id)):
        if campo is not None and roteador.foto_primeiro(con, saida, e, agora, campo):
            return
        # #2052 (D8, ponto 2): com o modo casa, a duvida do roteador vai a OlivIA no lugar dos botoes
        duvida = ((lambda rid, assuntos: casa.atender(con, saida, ia, e, agora, envio, "duvida", campo=campo,
                                                      rid=rid, assuntos=assuntos))
                  if casa.atende(con, olivia, e) else None)
        if roteador.aplicar(con, saida, ia, e, agora, campo, duvida=duvida):
            return
    # #1098: o retorno da Fran sobre a triagem vem ANTES do canal de campo -- ela e "da casa", e o
    # comentario dela depois de "Triagem errada" viraria a frase da proxima foto. A conversa de vaga
    # vem antes tambem: o PDF do candidato nao e logo, e a foto dele nao e material de campo.
    if vaga.retorno_da_fran(con, saida, e, agora):
        return
    # #1520 (etapa B, D10): o AUDIO de quem a OlivIA atende, com `audio.de_fora` ligada, vai a fila da
    # transcricao ANTES da conversa de vaga -- o candidato que fala nao recebe "PDF ou foto"; a resposta
    # vem com o texto transcrito. Interno, chave desligada ou teto: False, e segue o de sempre.
    if (e.audio is not None and campo is not None and olivia is not None
            and audio.receber(con, saida, e, agora, campo.pasta, olivia, envio, so_de_fora=True)):
        return
    # #1525 (D1): com a chave `olivia.conduz_vaga` ligada, a OlivIA conduz a conversa de vaga de quem e de
    # fora -- o anuncio, o toque "Trabalhe conosco", e texto, arquivo ou audio transcrito na conversa de vaga.
    # ANTES do fluxo fixo, que vira reserva: `False` (API fora, erro antes da primeira fala) segue para ele.
    # Os toques `vaga:*` (mensagens antigas) e o retorno da Fran (acima) ficam onde estao.
    if (olivia is not None and hasattr(olivia, "conduz_vaga") and olivia.conduz_vaga(con)
            and olivia.mensagem_de_vaga(con, e, agora)
            and olivia.atender(con, saida, ia, e, agora, envio, de_vaga=True)):
        return
    if vaga.tratar(con, saida, ia, e, agora):
        return
    # #2594 (D1, D3): o PRODUTOR DO ANUNCIO DE COOPERANTES, com a chave `olivia.atende_cooperante` ligada -- a
    # referencia de um anuncio registrado como de cooperante, ou a conversa ja marcada. Depois da casa e da vaga (a
    # vaga vence o mesmo numero de anuncio), e ANTES de tudo o que o desviaria: o chamado esperando, a logistica, o
    # boleto, o cadastro reconhecido, a carteira, o portao do cliente e o modo de fora (filtro de fornecedor, regiao
    # distante, ficha de empresa). Desligada, ou False dela: o caminho de hoje.
    if olivia is not None:
        from . import multiplicador
        if multiplicador.atende(con, olivia, e, agora) and multiplicador.atender(con, saida, ia, e, agora):
            return
    # #1222 (prova de 03/11/2026): quem tinha chamado esperando resposta E um cliente aberto escrevia sem
    # citar, e o cliente aberto tomava o texto como anotacao de contato antes de a OlivIA perguntar de
    # qual chamado era. Com chamado esperando, a oferta vem ANTES do cliente aberto; "Outro assunto"
    # devolve o texto a corrente sem este degrau (`pular_pendencias`), e ai o cliente o recebe como
    # sempre. Sem chamado esperando, `oferecer` devolve False sem chamar a IA e nada muda. A oferta roda
    # UMA vez por mensagem: `ofereceu` impede os degraus de baixo de perguntar a IA de novo.
    # ...e NAO roda quando ha foto ou video da pessoa esperando o texto dela (03/11, 14:08: a oferta
    # roubou a legenda de um video mandado 26 s antes). Ai o texto segue para o campo, como sempre.
    ofereceu = False
    if (not pular_pendencias and e.texto and not e.toque
            and not (campo is not None and campo.espera_texto(con, p.wa_id, agora))):
        if pendencias.oferecer(con, saida, ia, e, agora):
            return
        ofereceu = True
    # #1238 (03/11/2026, 14:55): a logo que ESPERA o cliente vence o cliente aberto de Meus clientes --
    # a resposta "4543, 4346..." a pergunta da logo virou anotacao de contato. A logo perguntou por
    # ultimo; e a proximidade na forma mais simples, ate o roteador existir. Sem logo esperando, False.
    if logos.responder(con, saida, e, agora):
        return
    # #1090 etapa 3: os toques `cli:` e o texto do consultor que tem um cliente ABERTO. Antes do canal
    # de campo, que tomaria o texto como a frase da proxima foto; sem cliente aberto, devolve False e o
    # texto segue para la como sempre.
    if clientes_do_dia.tratar(con, saida, ia, e, agora):
        return
    if campo is not None:
        if e.midia is not None and campo.receber(con, saida, e, agora):
            fechar_do_menu_interno(con, p, agora, "imagem_recebida")
            return
        # #1036: a LOGO DE CLIENTE, ao lado do campo.receber e nao dentro dele -- logo nao e material
        # de campo. E ANTES do ramo que cala para quem e da casa, que e onde ela se perdia.
        # #2052 (D8, ponto 4; D10): com o modo casa, o documento de quem e da casa e identificado por codigo
        # ANTES de virar logo: o PDF vai ao transito do #1952; o que volta de la (nao e boleto, nao lido, 10 min
        # sem veredito) e o que nao e PDF vao a OlivIA, que pergunta para que e. False dela: a logo, como hoje.
        if e.documento is not None and casa.atende(con, olivia, e):
            if boletos.tratar(con, saida, e, agora, casa=True):
                return
            if casa.atender(con, saida, ia, e, agora, envio, "arquivo", campo=campo):
                return
        if e.documento is not None and logos.receber(con, saida, e, agora, campo.pasta):
            fechar_do_menu_interno(con, p, agora, "logo_recebida")
            return
        if campo.responder(con, saida, e, agora):
            return
        # #1036: a resposta da logo vem DEPOIS de campo.responder (para nao roubar a resposta de uma
        # pergunta de foto ja aberta) e ANTES de texto_de_interno (senao "7687" viraria a frase da
        # proxima foto, e a logo ficaria para sempre sem cliente). A ordem destas tres linhas e
        # trava, nao gosto.
        if logos.responder(con, saida, e, agora):
            return
        # #1222: no lugar do pega-tudo -- quem tem chamado esperando resposta e escreveu sem citar
        # (desde 03/11 a oferta ja rodou acima, antes do cliente aberto; aqui so se ainda nao rodou)
        if not pular_pendencias and not ofereceu and pendencias.oferecer(con, saida, ia, e, agora):
            return
        # #2052 (D8, ponto 3): com o modo casa, o texto solto que nenhum fluxo tomou vai a OlivIA no lugar do
        # "Anotado"; o pedido de menu passa (ponto 1, abaixo). False dela: o "Anotado", como hoje.
        if (e.texto and not e.toque and not internos.pede_menu(e.texto) and casa.atende(con, olivia, e)
                and casa.atender(con, saida, ia, e, agora, envio, "texto", campo=campo)):
            return
        if campo.texto_de_interno(con, saida, e, agora):
            return
    elif not pular_pendencias and not ofereceu and pendencias.oferecer(con, saida, ia, e, agora):
        return
    # #2520 (D3, D5a): o CONTATO DE LOGISTICA (finalidade Logistica no cadastro do ERP), com a chave
    # `olivia.atende_logistica` ligada, vai a OlivIA no modo logistica -- ANTES do caminho do boleto (decisao do dono,
    # 08/12/2026, caminho A: nenhum arquivo dele e baixado) e antes da carteira e do portao do cliente (o contato de
    # transportadora que tambem e cliente fica na logistica). Depois de tudo o que e da casa. False: o caminho de hoje.
    if (olivia is not None and hasattr(olivia, "atende_logistica")
            and olivia.atende_logistica(con, saida, ia, e, agora)):
        return
    # #1952: o BOLETO em PDF de quem e de fora, com a chave `boletos.receber` ligada: vai ao ERP (antivirus,
    # conteudo, leitura por codigo) e a pessoa ouve "Recebi o arquivo, estou conferindo". ANTES do portao do
    # cliente e da OlivIA (o fornecedor que tambem e cliente da carteira nao cai no menu dele), e DEPOIS de
    # tudo o que e da casa e da vaga. Chave desligada, interno ou nao-PDF: False, e o caminho de hoje.
    if boletos.tratar(con, saida, e, agora):
        return
    # #2543 (D2, D3): com `olivia.confronta_cadastro` ligada, quem esta no cadastro e parte do financeiro, da saudacao
    # ou do fornecedor vai a OlivIA com a ficha -- antes da carteira (que tomaria o financeiro do cliente como
    # comprador) e do portao do cliente. Desligada, ou False dela: o caminho de hoje.
    if (olivia is not None and hasattr(olivia, "atende_reconhecido")
            and olivia.atende_reconhecido(con, saida, ia, e, agora, envio)):
        return
    # #1189: o CLIENTE da carteira que escreve vai ao representante e ao menu dele, nunca ao fluxo
    # geral. Depois do canal de campo e dos clientes do dia (que sao da equipe) e antes de tudo o que
    # abre conversa.
    # #1754 (D1b): ANTES do portao, o texto de quem recebeu um boletim com "Quero saber mais" nos ultimos 7
    # dias vai a OlivIA no modo carteira -- so com a chave `olivia.atende_carteira` ligada e o texto da parceria
    # aprovado. Fora disso (False), o portao de sempre.
    if (olivia is not None and hasattr(olivia, "atende_carteira")
            and olivia.atende_carteira(con, saida, ia, e, agora, envio)):
        return
    if portao_do_cliente(con, saida, ia, e, agora, envio):
        return
    # #1520: a OLIVIA QUE FALA, com a chave ligada. Depois do portao do cliente (#1189) e de tudo o que e
    # da casa, e ANTES do "nao e texto nem botao" e da `propor`: e onde ela entra (D3). Texto, PDF ou foto
    # de quem e de fora; o toque continua no caminho de hoje (os botoes sao dela tambem), a reacao segue
    # ignorada, e o audio de fora fica com a linha curta. O agradecimento e a resposta automatica depois
    # do atendimento continuam com as regras de sempre (silencio, "por nada"), antes dela.
    if (olivia is not None and not e.toque and e.tipo != "reaction"
            and (e.texto or e.documento is not None or e.midia is not None)):
        if e.texto and depois_do_atendimento(con, saida, p, e.texto, agora):
            return
        if olivia.atender(con, saida, ia, e, agora, envio):
            return
    # O que nao e texto nem botao (dono, 12/10/2026, depois de um menu as 00:15): a REACAO (o joinha
    # numa mensagem nossa) nao e pedido de nada e nao se responde; figurinha, audio, foto de quem
    # nao e da equipe, localizacao, contato e documento recebem uma linha curta, nunca as
    # boas-vindas com o menu inteiro -- o menu vem quando a pessoa escrever.
    if e.tipo == "reaction":
        return
    # #1238: o audio de quem e da casa, com `audio.transcrever` ligado: baixado e na fila da transcricao,
    # sem resposta agora (ela vem com o texto). De fora, chave desligada ou download falho: o de sempre.
    if e.audio is not None and campo is not None and audio.receber(con, saida, e, agora, campo.pasta, olivia, envio):
        return
    if not e.texto and not e.toque:
        # quem e da equipe com o canal de campo ligado nao recebe esta linha: o que ele manda e
        # material, e a duvida fica no log (12/10/2026: a segunda foto do lote do dono recebeu-a)
        if campo is not None and campo.e_interno(con, p.wa_id):
            print("campo: %s de %s (%s) sem texto nem midia: ignorado" % (e.tipo or "?", p.wa_id, e.wamid), flush=True)
            return
        if _ja_avisou_bastante(con, p.para, agora):
            # #1028: avisar uma terceira vez nao ajuda ninguem, e do outro lado pode ser maquina
            calados["nao_entendo"] += 1
            print("motor: %s de %s (%s): ja avisei %d vezes em %dh -- calado"
                  % (e.tipo or "?", p.wa_id, e.wamid, TETO_NAO_ENTENDO, TETO_JANELA_H), flush=True)
            return
        print("motor: %s de %s (%s) nao e texto nem botao: linha curta" % (e.tipo or "?", p.wa_id, e.wamid), flush=True)
        w = saida.texto(p.para, linha_do_que_nao_leio(e.tipo))
        aberta = _conversa_aberta(con, p)
        if aberta:
            _chegou(con, p, aberta, agora)
            _registrar(con, aberta["id"], p.para, "texto", "nao entendo: %s" % (e.tipo or "?"), w)
        return

    # A pergunta das 4h30 e a nota respondem a ULTIMA pergunta (e todas as conversas que ela cobre).
    if e.toque in ("pos:sim", "pos:nao") or (e.toque or "").startswith("nota:"):
        c = _ultima_pergunta(con, p)
        if c:
            responder_pos(con, saida, p, c, e.toque, agora)
        return

    if e.texto and not e.toque and depois_do_atendimento(con, saida, p, e.texto, agora):
        return

    # #2052 (D8, ponto 1): com o modo casa, o pedido de menu e a saudacao de quem e da casa vao a OlivIA, sem
    # menu. A saudacao que encontra mensagem esperando ja foi tratada acima (so solta as mensagens). False: o menu.
    if (e.texto and not e.toque and internos.pede_menu(e.texto) and casa.atende(con, olivia, e)
            and casa.atender(con, saida, ia, e, agora, envio, "menu", campo=campo)):
        return

    conversa = _conversa_aberta(con, p)
    if conversa is None and e.toque and (e.toque.startswith("ia:sim:") or e.toque == "ia:volta"):
        # a resposta a RETOMADA (#989) que chegou depois de a conversa voltar a "parou no meio":
        # cai na conversa retomada, nao numa nova (o Sim manda o link dela)
        conversa = _conversa_retomada(con, p, agora)
    nova = conversa is None
    if nova:
        conversa = _nova_conversa(con, p, agora)
    _chegou(con, p, conversa, agora)

    if e.toque and e.toque.startswith("menu:"):
        no = _no(con, e.toque[5:])
        if no:
            escolher(con, saida, p, conversa, no, agora)
        else:
            mostrar_menu(con, saida, p, conversa, nova)
    elif e.toque and e.toque.startswith("ia:sim:"):
        no = _no(con, e.toque[7:])
        con.execute("UPDATE atendimento.conversas SET ia_confirmou = true WHERE id = %s", (conversa["id"],))
        if no:
            escolher(con, saida, p, conversa, no, agora)
        else:
            mostrar_menu(con, saida, p, conversa, False)
    elif e.toque == "ia:menu":
        con.execute("UPDATE atendimento.conversas SET ia_confirmou = false WHERE id = %s", (conversa["id"],))
        no_atual = _no_atual(con, conversa)
        if no_atual is not None and no_atual["chave"] == RAIZ_CARTEIRA:
            reperguntar(con, saida, p, conversa, "")   # #1189: o cliente da carteira volta ao menu dele
        else:
            mostrar_menu(con, saida, p, conversa, False)
    elif e.toque == "ia:volta":
        # "Ver opcoes" da RETOMADA (#989, dono 13/10/2026): a pergunta do ponto onde a opcao proposta
        # mora (o pai dela: "Em qual estado voce atua?" para SC), com as opcoes daquele ponto -- nao o
        # menu principal. O no atual da conversa nao serve de guia: o texto nao entendido ja a tinha
        # levado a raiz. Sem proposta (ou proposta na raiz), a pergunta do no atual; sem no, o menu.
        con.execute("UPDATE atendimento.conversas SET ia_confirmou = false WHERE id = %s", (conversa["id"],))
        pai = None
        if conversa["ia_proposta_id"]:
            pai = con.execute("""SELECT pai.* FROM atendimento.menu pai JOIN atendimento.menu filho ON filho.pai_id = pai.id
                                  WHERE filho.id = %s AND pai.ativo AND pai.chave <> ALL(%s)""",
                              (conversa["ia_proposta_id"], list(RAIZES))).fetchone()
        if pai:
            con.execute("UPDATE atendimento.conversas SET no_atual_id = %s WHERE id = %s", (pai["id"], conversa["id"]))
            w = perguntar(con, saida, p, pai)
            _registrar(con, conversa["id"], p.para, "botoes", "de novo: %s" % pai["chave"], w)
        else:
            reperguntar(con, saida, p, conversa, "")
    elif e.toque:
        # Toque que o menu de hoje nao conhece (#988, 13/10/2026: a Giovana tocou uma lista antiga,
        # ids 4 e 1, e recebeu o menu principal em silencio, duas vezes). Se o id e o de um no ativo
        # do menu, e esse no; senao, uma linha dizendo que a lista mudou e a pergunta de agora.
        no = _no_por_id(con, e.toque)
        if no:
            escolher(con, saida, p, conversa, no, agora)
        else:
            reperguntar(con, saida, p, conversa, LISTA_ANTIGA)
    else:
        # Quem foi convidado e escreveu: o texto fica tambem na linha dele na tela Envios.
        if envio is not None and e.texto:
            envio.tratar_texto_de_convidado(con, e, agora)
        # #1031: quem e da casa pedindo menu recebe o MENU DA CASA. Era aqui o furo: o Benedito
        # escreveu "Boa Tarde" (que esta no PEDE_MENU), o canal de campo devolveu False por isso, e
        # o fluxo de cliente rodou -- 15 das 20 conversas de interno abriram assim. A pergunta de
        # texto vem antes da do banco de proposito: ela e barata e descarta quase tudo.
        if internos.pede_menu(e.texto or "") and internos.e_interno(con, p.wa_id):
            mostrar_menu_interno(con, saida, p, conversa)
            return
        # Texto numa pergunta de botoes ou lista (#988: o Vinicius escreveu "Sc" no "em qual estado?"
        # e voltou ao menu principal tres vezes): primeiro as opcoes do no onde a pessoa esta --
        # o casamento exato escolhe na hora; a IA restrita as opcoes propoe com a confirmacao de
        # sempre. So depois o caminho de antes: a IA sobre a arvore inteira, e o menu.
        # #1098: quem teve conversa de vaga nos ultimos 30 dias e volta escrevendo ("receberam meu
        # curriculo?") e respondido como da vaga, com "Era outro assunto" para o menu
        if nova and e.texto and vaga.volta(con, saida, ia, p, conversa, e.texto, agora):
            return
        no_atual = _no_atual(con, conversa)
        if no_atual is not None and no_atual["chave"] == RAIZ_CARTEIRA:
            # #1189: na conversa do cliente da carteira, so as opcoes dele -- nunca a arvore geral
            certo, parecido = assunto_da_carteira(con, ia, no_atual, e.texto or "")
            if certo:
                escolher(con, saida, p, conversa, certo, agora)
            elif parecido:
                propor(con, saida, ia, p, conversa, e.texto or "", False, no=parecido)
            else:
                reperguntar(con, saida, p, conversa, "")
            return
        certo, parecido = casar_opcao(con, ia, no_atual, e.texto or "")
        if certo:
            escolher(con, saida, p, conversa, certo, agora)
        elif parecido:
            propor(con, saida, ia, p, conversa, e.texto or "", nova, no=parecido)
        else:
            propor(con, saida, ia, p, conversa, e.texto or "", nova)


# ── depois do link: o joinha e a resposta automatica (dono, 14/10/2026) ──────
# Os dois "parados" de 13 e 14/10 eram isto: o dionaton mandou "👍🏻" dois minutos depois do link,
# e a ausencia automatica da Giovana respondeu a pergunta das 4h30 no mesmo minuto. Os dois abriram
# conversa, levaram o menu principal e viraram "parou no meio". Decisao do dono, sem IA (so regra):
# - a resposta automatica, a qualquer hora em que mandamos algo nas ultimas 24h: SILENCIO, porque
#   do outro lado e uma maquina e responder arrisca o vaivem entre os dois robos;
# - o agradecimento (so emoji, ou so palavras de "obrigado/ok/valeu"), sem conversa em curso e com
#   link, encerramento ou pergunta nas ultimas 24h: UMA LINHA CURTA, nunca silencio -- se a regra
#   errar, quem pediu algo le "Por nada" e escreve de novo, e a segunda mensagem segue o caminho normal.
# Nenhum dos dois abre conversa nem entra na conta de "pararam no meio".

DEPOIS_DO_ATENDIMENTO = timedelta(hours=24)
POR_NADA = "Por nada! Se precisar de mais alguma coisa, é só escrever."
# so frases que gente pedindo algo nao escreve: "assim que possivel" ficou de fora de proposito
# ("preciso do boleto assim que possivel" seria silenciado)
AUTOMATICA = ("mensagem automatica", "resposta automatica", "nao estou disponivel", "nao estamos disponiveis",
              "agradeco sua mensagem", "agradecemos sua mensagem", "agradecemos o contato", "agradecemos seu contato",
              "obrigado por entrar em contato", "obrigada por entrar em contato", "obrigado pelo contato",
              "obrigada pelo contato",
              # 03/12/2026, a Agro Simil: "Juciane Perotti agradece seu contato. Retornarei assim que possível."
              # ("assim que possivel" sozinho continua de fora; com o verbo de quem promete retorno, e ausencia)
              "agradece seu contato", "agradece o seu contato", "agradece o contato", "agradece sua mensagem",
              "agradece a sua mensagem", "retornarei assim que possivel", "retornaremos assim que possivel",
              "responderei assim que possivel", "responderemos assim que possivel", "retorno assim que possivel",
              "respondo assim que possivel", "no momento nao posso responder", "no momento nao podemos responder",
              # #1204: a SAUDACAO do WhatsApp Business ("Copermap Compras Como posso lhe ajudar?", 28/10),
              # que responde ao nosso envio -- e quem pede algo a nos nao pergunta como pode nos ajudar
              "como posso ajudar", "como posso lhe ajudar", "como posso te ajudar", "como posso ajuda-lo",
              "em que posso ajudar", "em que posso lhe ajudar", "em que posso te ajudar",
              "como podemos ajudar", "como podemos lhe ajudar", "em que podemos ajudar", "em que podemos lhe ajudar")
AGRADECE = {"obrigado", "obrigada", "obrigadao", "obg", "obgd", "brigado", "brigada", "valeu", "vlw", "ok", "okay",
            "blz", "beleza", "show", "top", "certo", "perfeito", "otimo", "grato", "grata", "agradeco", "joia", "tmj",
            # 03/12/2026 (o Alex): "Obrigado igualmente" e "Tá bom" abriram conversa nova, e cada uma levou a despedida
            "igualmente", "combinado", "fechado", "entendido", "tranquilo"}
ACOMPANHA = {"muito", "mt", "mto", "muitissimo", "de", "nada", "boa", "bom", "tarde", "noite", "dia", "entao", "ta",
             "tudo", "sim", "e", "a", "o", "pela", "pelo", "ajuda", "atencao", "abraco", "abs", "att", "deus", "abencoe",
             "tambem", "tmb", "tbm", "voce", "vc", "pra", "para", "mesmo", "esta", "bem", "amem"}
#: frases inteiras de quem so esta fechando a conversa, sem nenhuma palavra de AGRADECE ("Tá bom", 03/12/2026).
#: Com "?" nao vale: "tudo bem?" e cumprimento de quem vai pedir algo.
FECHA = {"ta bom", "ta bem", "ta otimo", "ta certo", "esta bom", "esta bem", "tudo bem", "tudo certo"}
#: depois do nosso "Por nada" (ou da despedida), a segunda cortesia em seguida fica sem resposta: sao duas pessoas
#: se despedindo, e responder de novo e o vaivem que o Alex e o Flavio viram (02 e 03/12/2026)
SEM_SEGUNDO_POR_NADA = timedelta(minutes=30)


def _enderecos(pessoa: Pessoa) -> list[str]:
    """Os enderecos sob os quais uma mensagem NOSSA a esta pessoa pode estar gravada: o numero como a Meta o manda
    (sem o 9), o mesmo com o 9 (como o envio do Marketing o grava) e o BSUID. Ate 03/12/2026 a procura era so pelo
    numero da Meta, e a resposta automatica a um CONVITE nunca achava o convite: a Copermap (02/12) e a Agro Simil
    (03/12) responderam com a ausencia automatica e receberam as paginas do boletim e a oferta do relatorio."""
    return sorted({x for x in (pessoa.wa_id, pessoa.bsuid, com_nove(pessoa.wa_id or "")) if x})


def e_automatica(texto: str) -> bool:
    t = _sem_acento(texto)
    return any(f in t for f in AUTOMATICA)


def e_agradecimento(texto: str) -> bool:
    """So emoji (e pontuacao), ou so palavras de agradecimento com pelo menos uma de AGRADECE."""
    if len(texto or "") > 60:
        return False
    palavras = "".join(c if c.isalnum() else " " for c in _sem_acento(texto)).split()
    if not palavras:   # so emoji: pelo menos um simbolo fora do ASCII ("?" sozinho nao e joinha)
        return any(ord(c) > 0x2000 for c in texto or "")
    if " ".join(palavras) in FECHA and "?" not in (texto or ""):
        return True
    return all(w in AGRADECE or w in ACOMPANHA for w in palavras) and any(w in AGRADECE for w in palavras)


def automatica_a_mensagem_nossa(con, pessoa: Pessoa, texto: str, agora: datetime) -> bool:
    """A resposta automatica (ausencia, saudacao do WhatsApp Business) de quem recebeu algo nosso nas ultimas 24 h.
    Vale COM OU SEM conversa aberta, e para quem e da casa tambem: em 08/12/2026 o banner do frete liberado chegou ao
    Benedito, o WhatsApp dele respondeu "Agradecemos sua mensagem. Não estamos disponíveis no momento..." e a OlivIA
    respondeu a maquina, porque a conversa da manha ainda estava aberta e a regra so valia sem conversa."""
    if not e_automatica(texto):
        return False
    return con.execute("SELECT 1 FROM atendimento.enviadas WHERE para = ANY(%s) AND enviada_em > %s LIMIT 1",
                       (_enderecos(pessoa), agora - DEPOIS_DO_ATENDIMENTO)).fetchone() is not None


def depois_do_atendimento(con, saida: Saida, pessoa: Pessoa, texto: str, agora: datetime) -> bool:
    """True quando a mensagem foi tratada aqui (e nao abre conversa)."""
    desde = agora - DEPOIS_DO_ATENDIMENTO
    if e_automatica(texto):
        if automatica_a_mensagem_nossa(con, pessoa, texto, agora):
            print("motor: resposta automatica de %s: sem resposta" % pessoa.para, flush=True)
            return True
        return False
    if not e_agradecimento(texto) or _conversa_aberta(con, pessoa):
        return False
    c = con.execute("""SELECT id FROM atendimento.conversas
                        WHERE bsuid = %s AND situacao IN ('com_link', 'encerrada', 'curriculo_recebido', 'sem_curriculo')
                          AND GREATEST(link_em, pergunta_feita_em, ultimo_toque_em) > %s
                        ORDER BY id DESC LIMIT 1""", (pessoa.bsuid, desde)).fetchone()
    if not c:
        return False
    _empurrar_a_pergunta(con, pessoa, agora)
    if con.execute("""SELECT 1 FROM atendimento.enviadas
                       WHERE para = ANY(%s) AND enviada_em > %s
                         AND (resumo LIKE 'por nada:%%' OR resumo LIKE 'olivia: ferramenta encerrar%%') LIMIT 1""",
                   (_enderecos(pessoa), agora - SEM_SEGUNDO_POR_NADA)).fetchone():
        print("motor: segunda cortesia de %s depois da despedida: sem resposta" % pessoa.para, flush=True)
        return True
    w = saida.texto(pessoa.para, _ajuste(con, "agradecimento", POR_NADA))
    _registrar(con, c["id"], pessoa.para, "texto", "por nada: %s" % texto, w)
    return True


# ── depois do link: a pergunta das 4h30 ─────────────────────────────────────

_PENDENTES = "bsuid = %s AND situacao = 'com_link' AND pergunta_feita_em IS NULL"


def fazer_perguntas_vencidas(con, saida: Saida, agora: datetime) -> int:
    """Uma pergunta por pessoa por dia, 4h30 depois da ultima mensagem dela (o `pergunta_em` anda a
    cada mensagem, em `_chegou`), so na janela da pergunta. A pergunta sai na conversa com link mais
    nova; as outras pendentes da pessoa ficam cobertas por ela. Devolve quantas perguntas sairam."""
    pessoas = con.execute("""SELECT bsuid, max(id) AS conversa_id, max(link_em) AS link_em
                               FROM atendimento.conversas
                              WHERE situacao = 'com_link' AND pergunta_feita_em IS NULL AND pergunta_em <= %s
                              GROUP BY bsuid ORDER BY min(pergunta_em) LIMIT 50""", (agora,)).fetchall()
    na_janela = dentro_do_horario(con, agora, "pergunta_janela", JANELA_DA_PERGUNTA)
    feitas = 0
    for p in pessoas:
        # o dia e o do atendimento: quem chamou quinta a tarde e foi perguntado quinta nao e de novo sexta
        dia = p["link_em"].astimezone(FUSO).replace(hour=0, minute=0, second=0, microsecond=0)
        hoje = con.execute("""SELECT id FROM atendimento.conversas
                               WHERE bsuid = %s AND pergunta_da = id AND pergunta_feita_em >= %s
                               ORDER BY pergunta_feita_em DESC LIMIT 1""", (p["bsuid"], dia)).fetchone()
        if hoje:
            # Ja se perguntou naquele dia: fica coberta por aquela pergunta, sem mensagem nova.
            con.execute("UPDATE atendimento.conversas SET pergunta_feita_em = %s, pergunta_da = %s WHERE " + _PENDENTES,
                        (agora, hoje["id"], p["bsuid"]))
            continue
        ultima = con.execute("SELECT max(ultimo_toque_em) AS em FROM atendimento.conversas WHERE bsuid = %s",
                             (p["bsuid"],)).fetchone()["em"]
        if agora - ultima > timedelta(hours=23):
            # Fora da janela de 24h a mensagem livre nao sai; nao se insiste.
            con.execute("UPDATE atendimento.conversas SET pergunta_feita_em = %s WHERE " + _PENDENTES,
                        (agora, p["bsuid"]))
            continue
        if not na_janela:
            continue    # o servico ficou fora na hora certa: espera a proxima faixa
        c = con.execute("SELECT * FROM atendimento.conversas WHERE id = %s", (p["conversa_id"],)).fetchone()
        _fazer_a_pergunta(con, saida, c, agora, "pergunta das 4h30")
        feitas += 1
    return feitas


def _fazer_a_pergunta(con, saida: Saida, c, agora: datetime, registro: str) -> None:
    para = c["wa_id"] or c["bsuid"]
    w = saida.botoes(para, _ajuste(con, "pergunta_recebeu", "Recebeu o atendimento?"),
                     [Opcao("pos:sim", "Sim, fui atendido"), Opcao("pos:nao", "Ainda não")])
    con.execute("UPDATE atendimento.conversas SET pergunta_feita_em = %s, pergunta_da = %s WHERE " + _PENDENTES,
                (agora, c["id"], c["bsuid"]))
    _registrar(con, c["id"], para, "botoes", registro, w)


def perguntar_agora(con, saida: Saida, conversa_id: int, agora: datetime) -> bool:
    """A pergunta de UMA conversa, ja, sem esperar as 4h30 nem a faixa (prova pedida pelo dono em
    11/10/2026, `python -m backend.pergunta_agora`). So a que esta com link, sem pergunta feita e
    dentro das 24h da ultima mensagem; qualquer outra devolve False e nada sai."""
    c = con.execute("""SELECT * FROM atendimento.conversas
                        WHERE id = %s AND situacao = 'com_link' AND pergunta_feita_em IS NULL""",
                    (conversa_id,)).fetchone()
    if not c or agora - c["ultimo_toque_em"] > timedelta(hours=23):
        return False
    _fazer_a_pergunta(con, saida, c, agora, "pergunta pedida a mao")
    return True


#: A nota em tres botoes, direto na tela (dono, 11/10/2026): a lista de cinco pedia abrir, escolher
#: e confirmar. Gravada 3, 2, 1. O toque numerico e o da lista antiga, que ainda pode chegar de
#: quem a recebeu antes: 5 e 4 = bom, 3 = normal, 2 e 1 = ruim.
NOTAS = (("bom", 3, "😃 Bom"), ("normal", 2, "😐 Normal"), ("ruim", 1, "🙁 Ruim"))
_NOTA_DO_TOQUE = {"bom": 3, "normal": 2, "ruim": 1, "5": 3, "4": 3, "3": 2, "2": 1, "1": 1}


def _avisar_o_gestor(con, c, tipo: str) -> None:
    """O aviso ao gestor (o "Nao" e a nota ruim), com todos os assuntos do dia que a pergunta cobriu."""
    quem = con.execute("SELECT nome, whatsapp FROM atendimento.destinos WHERE id = %s",
                       (_ajuste(con, "avisado_no_nao"),)).fetchone()
    if not quem:
        return
    cobertas = con.execute("""SELECT c.caminho, d.nome FROM atendimento.conversas c
                                LEFT JOIN atendimento.destinos d ON d.id = c.destino_id
                               WHERE c.pergunta_da = %s ORDER BY c.id""", (c["id"],)).fetchall()
    # as tres partes do modelo de aviso: quem, sobre o que, o contato
    sobre = "|".join([
        "%s (%s)" % (c["nome_perfil"] or "quem chamou", c["wa_id"] or "sem número"),
        "; ".join("%s, com %s" % (" › ".join(x["caminho"]) or "?", x["nome"] or "?") for x in cobertas),
        "https://wa.me/%s" % c["wa_id"] if c["wa_id"] else "sem número (veja a Recepção)"])
    con.execute("""INSERT INTO atendimento.avisos (tipo, para_nome, para_whatsapp, sobre)
                   VALUES (%s, %s, %s, %s)""", (tipo, quem["nome"], quem["whatsapp"], sobre))


def responder_pos(con, saida: Saida, pessoa: Pessoa, c, toque: str, agora: datetime) -> None:
    if toque == "pos:sim":
        con.execute("UPDATE atendimento.conversas SET recebeu = true WHERE pergunta_da = %s", (c["id"],))
        w = saida.botoes(pessoa.para, "Como foi nosso atendimento?",
                         [Opcao("nota:" + chave, rotulo) for chave, _, rotulo in NOTAS])
        _registrar(con, c["id"], pessoa.para, "botoes", "pesquisa", w)
    elif toque == "pos:nao":
        con.execute("UPDATE atendimento.conversas SET recebeu = false, aviso_nao_em = %s WHERE pergunta_da = %s",
                    (agora, c["id"]))
        w = saida.texto(pessoa.para, _ajuste(con, "nao_recebeu", ""))
        _registrar(con, c["id"], pessoa.para, "texto", "nao recebeu", w)
        _avisar_o_gestor(con, c, "sem_atendimento")
    elif toque.startswith("nota:") and toque[5:] in _NOTA_DO_TOQUE:
        nota = _NOTA_DO_TOQUE[toque[5:]]
        # so a primeira nota ruim avisa: tocar de novo no botao nao manda outro aviso
        ja_ruim = con.execute("SELECT satisfacao FROM atendimento.conversas WHERE id = %s", (c["id"],)).fetchone()["satisfacao"] == 1
        con.execute("UPDATE atendimento.conversas SET satisfacao = %s WHERE pergunta_da = %s", (nota, c["id"]))
        w = saida.texto(pessoa.para, _ajuste(con, "encerrar", "Obrigado."))
        _registrar(con, c["id"], pessoa.para, "texto", "obrigado pela nota", w)
        if nota == 1 and not ja_ruim:
            _avisar_o_gestor(con, c, "avaliacao_ruim")


# #1098: a conversa de vaga nunca "para no meio": termina com o curriculo recebido ou sem ele.
_SITUACAO_DA_PARADA = """CASE WHEN NOT trabalhe THEN 'parou_no_meio'
                          WHEN EXISTS (SELECT 1 FROM atendimento.candidaturas k WHERE k.conversa_id = conversas.id)
                          THEN 'curriculo_recebido' ELSE 'sem_curriculo' END"""


def marcar_paradas(con, agora: datetime, minutos: int = 30) -> int:
    """D5: conversa em curso sem link 30 min depois do ultimo toque parou no meio."""
    return con.execute("UPDATE atendimento.conversas SET situacao = " + _SITUACAO_DA_PARADA +
                       " WHERE situacao = 'em_curso' AND ultimo_toque_em < %s",
                       (agora - timedelta(minutes=minutos),)).rowcount


# ── a retomada pela OlivIA (#989, dono 13/10/2026) ───────────────────────────

RETOMADA_PADRAO = "Pelo que entendi da nossa conversa, você quer: {opcao}. É isso?"
JANELA_DA_META = timedelta(hours=24)


def _o_que_a_pessoa_disse(con, conversa) -> str:
    """Os textos e os titulos dos toques da pessoa nesta conversa, juntos: e o que a IA rele.
    Pelo `processado_em`, e nao pelo `recebido_em` (14/10/2026): o evento e gravado quando a Meta
    avisa e a conversa nasce quando ele e processado, com o MESMO momento do `processado_em`. Pelo
    `recebido_em` a mensagem que abriu a conversa ficava de fora, e quem mandou uma so dava "sem texto"."""
    partes = []
    for e in con.execute("""SELECT corpo FROM atendimento.eventos_meta
                             WHERE tipo = 'mensagem' AND processado_em >= %s
                               AND (bsuid = %s OR corpo->'msg'->>'from' = %s) ORDER BY id""",
                         (conversa["iniciada_em"], conversa["bsuid"], conversa["wa_id"] or "")).fetchall():
        msg = (e["corpo"] or {}).get("msg") or {}
        if msg.get("type") == "text":
            partes.append((msg.get("text") or {}).get("body", ""))
        elif msg.get("type") == "interactive":
            i = msg.get("interactive") or {}
            partes.append((i.get("button_reply") or i.get("list_reply") or {}).get("title", ""))
    return " / ".join(p.strip() for p in partes if p and p.strip())[:1000]


def retomar_paradas(con, saida: Saida, ia, agora: datetime) -> int:
    """Para cada conversa que parou no meio e ainda nao foi retomada: dentro das 24 h da ultima
    mensagem da pessoa, a IA rele o que ela disse e propoe a opcao do menu que resolve, com Sim e
    Ver opcoes. UMA tentativa por conversa, com ou sem mensagem: `retomada_em` e a marca. Nunca
    texto livre: so o que o menu ja daria. Devolve quantas mensagens sairam."""
    from .campo import ultima_mensagem_de   # o mesmo relogio da janela do canal de campo
    mandadas = 0
    paradas = con.execute("""SELECT * FROM atendimento.conversas
                              WHERE situacao = 'parou_no_meio' AND retomada_em IS NULL AND iniciada_em > %s
                                AND origem = 'mensagem'   -- #1204: a que nos abrimos nao tem o que reler
                                AND conduzida_por = 'menu'   -- #1520: a conversa da OlivIA, ela mesma rele
                              ORDER BY id LIMIT 20""", (agora - timedelta(days=2),)).fetchall()
    if ia is None:
        return 0   # a IA fora nao gasta a tentativa: a conversa espera o minuto em que ela voltar
    for c in paradas:
        motivo = None
        no = _no_atual(con, c)
        if no is not None and no["acao"] == "texto":
            # #1097: "Foto do campo" e o canal da equipe -- o que vem depois e a foto, nao uma opcao do
            # menu. A IA nao e gasta aqui (as 5 de antes deram "sem opcao").
            con.execute("UPDATE atendimento.conversas SET retomada_em = %s, retomada_chave = 'canal interno' WHERE id = %s",
                        (agora, c["id"]))
            continue
        ultima = ultima_mensagem_de(con, c["wa_id"])
        if ultima is None or agora - ultima >= JANELA_DA_META:
            motivo = "fora da janela"
        texto = "" if motivo else _o_que_a_pessoa_disse(con, c)
        if not motivo and not texto:
            motivo = "sem texto"
        no_parado = no
        no = None
        if not motivo:
            # #1189: a conversa do cliente da carteira se retoma so com as opcoes dele
            if no_parado is not None and no_parado["chave"] == RAIZ_CARTEIRA:
                opcoes = [{"chave": f["chave"], "rotulo": f["rotulo"], "descricao": f["descricao"],
                           "acao": f["acao"], "caminho": []} for f in _filhos(con, no_parado["id"])]
            else:
                opcoes = folhas_e_menus(con)
            try:
                chave = ia.classificar(texto, opcoes)
            except Exception:   # noqa: BLE001 -- a IA nunca derruba o laco
                chave = None
            no = _no(con, chave) if chave else None
            if not no or no["chave"] == "raiz" or no["acao"] == "encerrar":
                no, motivo = None, "sem opcao"
        if no is None:
            con.execute("UPDATE atendimento.conversas SET retomada_em = %s, retomada_chave = %s WHERE id = %s",
                        (agora, motivo, c["id"]))
            continue
        caminho = [r["rotulo"] for r in _caminho_ate(con, no)]
        opcao = no["rotulo"] + ((" (%s)" % " › ".join(caminho[:-1])) if len(caminho) > 1 else "")
        frase = str(_ajuste(con, "retomada", RETOMADA_PADRAO) or RETOMADA_PADRAO).replace("{opcao}", opcao)
        para = c["wa_id"] or c["bsuid"]
        try:
            w = saida.botoes(para, frase, [Opcao("ia:sim:%s" % no["chave"], "Sim"), Opcao("ia:volta", "Ver opções")])
        except Exception as falha:   # noqa: BLE001 -- a Meta recusou: uma tentativa, fica dito
            con.execute("UPDATE atendimento.conversas SET retomada_em = %s, retomada_chave = %s WHERE id = %s",
                        (agora, ("erro: %s" % falha)[:200], c["id"]))
            continue
        # a conversa volta a `em_curso` com o toque de agora: o Sim cai NELA (escolher manda o link),
        # e sem resposta `marcar_paradas` a marca de novo em 30 min -- sem segunda retomada
        con.execute("""UPDATE atendimento.conversas
                          SET situacao = 'em_curso', ultimo_toque_em = %s, ia_proposta_id = %s,
                              retomada_em = %s, retomada_chave = %s
                        WHERE id = %s""", (agora, no["id"], agora, no["chave"], c["id"]))
        _registrar(con, c["id"], para, "botoes", "ia retomou %s" % no["chave"], w)
        mandadas += 1
    return mandadas


def _caminho_ate(con, no) -> list:
    """Os nos da raiz ate `no` (sem a raiz)."""
    caminho, atual = [], no
    while atual and atual["pai_id"]:
        caminho.append(atual)
        atual = con.execute("SELECT * FROM atendimento.menu WHERE id = %s", (atual["pai_id"],)).fetchone()
    return list(reversed(caminho))
