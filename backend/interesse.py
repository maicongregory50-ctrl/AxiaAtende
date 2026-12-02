"""#1754: o cliente da carteira que quer saber mais do boletim -- a conversa, o interesse e a FICHA.

Spec: docs/specs/2026-11-24-olivia-atende-a-carteira-no-boletim.md (D1 a D12). Manual: docs/manuais/olivia.md.

QUEM ENTRA (D1): quem tocou "Quero saber mais" num boletim (modelo de botao `saber_e_parar`), ou quem recebeu
um boletim assim nos ultimos 7 DIAS e escreve. Fora disso, o portao do cliente de hoje (#1189).

A CHAVE (D11): `olivia.atende_carteira`, em `atendimento.ajustes`, nasce desligada (077) e so o dono liga
(`scripts/olivia.py ligar-carteira`). E so vale com o texto da parceria APROVADO pelo dono
(`docs/olivia/parceria-da-carteira.md`): sem ele, `atende` responde False, como a chave desligada.

A CONVERSA DA CARTEIRA e a que tem uma linha em `atendimento.interesses`. Ela nasce com o no atual na
`raiz_carteira`, para o "Ver todas as opcoes" de um botao cair no menu do cliente, nunca no geral.

O PRIMEIRO BLOCO E DO CODIGO (D3): a saudacao pelo primeiro nome, as imagens da versao maior e o texto da
parceria, literal. Nenhuma fala de IA nele.

O CLIENTE DO CADASTRO (#2129, spec docs/specs/2026-12-01-o-cliente-do-cadastro-fala-sempre-com-a-olivia.md):
com a chave `olivia.carteira_sempre` (que so vale com a de cima), quem esta na agenda do ERP como `cliente`, sem
`equipe` nem `representante`, e escreve sem boletim nos 7 dias, entra no mesmo modo (`do_cadastro`). Ele nao tem
linha de envio: o "cliente da conversa" e um dicionario com as MESMAS chaves da linha do envio (`id = None`,
`origem = 'cadastro'`), e `linha` devolve um ou outro. Quem cuida dele (D7): o responsavel da agenda (#2133), o
da linha de envio mais recente do numero, ou o destino de "Falar com a empresa" (`canal = 'empresa'`).

A FICHA E DO CODIGO (D7): uma por conversa, ao WhatsApp do RESPONSAVEL DA LINHA DO ENVIO -- texto dentro da
janela de 24 h dele, o modelo `olivia_resumo` fora dela. `mandar` NUNCA levanta: a falha vai para
`interesses.erro` e devolve False, e e por esse False que a OlivIA nao diz que avisou quem cuida do cliente.
"""
import re
from datetime import datetime, timedelta
from pathlib import Path

from . import motor, textos_do_envio
from .envio import Envio, com_nove, janela_aberta, modelo_do_uso, nome_de_quem_atende, primeiro_nome

AJUSTE = "olivia.atende_carteira"
AJUSTE_SEMPRE = "olivia.carteira_sempre"   # #2129
AJUSTE_GRUPO = "olivia.reconhece_grupo"    # #2163 (D9)
UNIDADES_NA_FICHA = 5                      # #2163 (D7): ate cinco, a ficha lista as unidades
FOLHA_DA_EMPRESA = "carteira.empresa"      # #2129 (D7): sem responsavel conhecido, o destino de "Falar com a empresa"
TITULO_BOLETIM = "Interesse no boletim"
TITULO_CADASTRO = "Interesse de cliente da carteira"
EQUIPE_COMERCIAL = "nossa equipe comercial"
PARCERIA = Path(__file__).resolve().parent.parent / "docs" / "olivia" / "parceria-da-carteira.md"
BOLETIM = Path(__file__).resolve().parent.parent / "docs" / "olivia" / "boletim-de-safra.md"   # #2162
DIAS = timedelta(days=7)
BOTAO = "saber_e_parar"
USO_DO_MODELO = "aviso_olivia_resumo"
RESUMO_SAUDACAO = "carteira: saudacao"
RESUMO_PARCERIA = "carteira: parceria"
RESUMO_REPRESENTANTE = "carteira: representante"
RESUMO_FICHA = "carteira: ficha"
TEXTO_ATE = 600
LINHA_ATE = 900   # o corpo do modelo e "Resumo da OlivIA: {{1}} O detalhe ...": a Meta aceita ate 1024
PAPEL_DITO = {"comprador": "comprador", "tecnico": "técnico"}
_SITUACAO = re.compile(r"^\*\*Situa[cç][aã]o:\*\*\s*(\S+)", re.MULTILINE)
_TEXTO = re.compile(r"<!-- texto -->\s*(.*?)\s*<!-- /texto -->", re.DOTALL)


# ── a chave e o texto do dono ───────────────────────────────────────────────

LINHA = "olivia.culturas_da_linha"
FORA_ATE = 120


def culturas_da_linha(con) -> list[str]:
    """D13 (emenda de 25/11): a lista fechada de anotar_interesse, a linha inteira da Renascer (078), conferida
    pelo dono. As culturas do envio sao so o destaque "do boletim"."""
    v = motor._ajuste(con, LINHA, None)
    return [str(x) for x in v if str(x).strip()] if isinstance(v, list) else []


def _chave(c: str) -> str:
    import unicodedata
    return "".join(x for x in unicodedata.normalize("NFD", (c or "").strip().lower()) if unicodedata.category(x) != "Mn")


def marcadas(culturas, do_boletim, fora_da_linha=()) -> str:
    """D14: cada cultura com a marca "do boletim" ou "fora do boletim"; o pedido fora da linha, literal."""
    boletim = {_chave(c) for c in do_boletim or []}
    partes = ["%s (%s)" % (c, "do boletim" if _chave(c) in boletim else "fora do boletim") for c in culturas or []]
    partes += ["\"%s\" (fora da linha)" % f for f in fora_da_linha or [] if f]
    return "; ".join(partes)


def parceria(caminho: Path | None = None) -> tuple[bool, str]:
    """(aprovado, texto). O texto e o que esta entre as marcas, literal; aprovado so com a situacao
    APROVADO (a palavra RASCUNHO, ou o arquivo ausente, e nao). Relido a cada vez: o dono corrige sem restart."""
    try:
        bruto = (caminho or PARCERIA).read_text(encoding="utf-8")
    except OSError:
        return False, ""
    m, t = _SITUACAO.search(bruto), _TEXTO.search(bruto)
    texto = t.group(1).strip() if t else ""
    return bool(m and m.group(1).strip(" .—-").upper() == "APROVADO" and texto), texto


def boletim(caminho: Path | None = None) -> tuple[bool, str]:
    """#2162: (aprovado, texto) do que o boletim de safra da vez diz -- as paginas que o cliente recebe depois
    do toque, transcritas das pecas do dono. E com isto, e so com isto, que a OlivIA fala de disponibilidade e
    de qualidade. O mesmo formato e a mesma regra de `parceria`: relido a cada vez; em rascunho ou ausente,
    devolve (False, ...) e ela sabe so o texto da parceria. NAO entra em `atende`: sem o boletim o modo
    carteira continua de pe."""
    return parceria(caminho or BOLETIM)


def ligado(con) -> bool:
    return motor._ajuste(con, AJUSTE, False) is True


def atende(con, caminho: Path | None = None) -> bool:
    """A chave ligada E o texto da parceria aprovado. #2169: com `olivia.textos_do_envio` ligada, a parceria vem
    das ondas aprovadas no Marketing (ha alguma), e nao do arquivo."""
    if not ligado(con):
        return False
    if textos_do_envio.ligada(con):
        return textos_do_envio.alguma_parceria(con)
    return parceria(caminho)[0]


def textos(con, d) -> dict:
    """#2169 (D3): o que ela sabe da safra para o cliente `d` (linha do envio ou do cadastro). Chave desligada: os
    dois arquivos de docs/olivia, como antes (caso "arquivo"). Ligada: A, B ou C de textos_do_envio.caso."""
    if not textos_do_envio.ligada(con):
        ok, boletim_txt = boletim()
        return {"caso": "arquivo", "boletim": boletim_txt if ok else "", "parceria": parceria()[1],
                "recebeu": not e_do_cadastro(d)}
    return textos_do_envio.caso(con, com_nove((d or {}).get("whatsapp") or ""), d)


def sempre_ligado(con) -> bool:
    """#2129 (D10): a chave do cliente do cadastro, sozinha (o `/saude` e o script mostram)."""
    return motor._ajuste(con, AJUSTE_SEMPRE, False) is True


def sempre(con, caminho: Path | None = None) -> bool:
    """#2129 (D10): o cliente do cadastro entra so com esta chave E a da carteira E a parceria aprovada."""
    return sempre_ligado(con) and atende(con, caminho)


def reconhece_grupo(con) -> bool:
    """#2163 (D9): o numero em varias unidades do mesmo grupo e reconhecido pelo grupo."""
    return motor._ajuste(con, AJUSTE_GRUPO, False) is True


def grupo_do_numero(clientes: list) -> dict | None:
    """#2163 (D2, D3): os cadastros de cliente de um numero (linhas da agenda), quando sao MAIS DE UM e TODOS do
    mesmo grupo (a chave do ERP, nao vazia). O nome e o do grupo (ou, sem ele, o do menor codigo); o codigo e o
    menor entre os ativos (NULL = o ERP nao disse: vale como ativo); as unidades, pelo codigo. None: um cadastro so,
    grupos diferentes ou o ERP sem o grupo (#2170)."""
    if len(clientes) < 2:
        return None
    grupos = {(a["grupo"] or "").strip() for a in clientes}
    if len(grupos) != 1 or "" in grupos:
        return None
    ordem = sorted(clientes, key=lambda a: a["codigo"])
    ativos = [a for a in ordem if a["ativo"] is not False] or ordem
    nomes = [n for n in ((a["grupo_nome"] or "").strip() for a in ordem) if n]
    return {"grupo": grupos.pop(), "nome": nomes[0] if nomes else (ordem[0]["nome"] or "").strip(),
            "codigo": ativos[0]["codigo"], "unidades": [" ".join((a["nome"] or "").split()) for a in ordem]}


# ── quem e ──────────────────────────────────────────────────────────────────

def _destinatario(con, dest_id):
    return con.execute("""SELECT d.*, e.imagens AS imagens_envio, e.peca, e.culturas, e.modelo,
                                 e.pedido_ref, e.boletim_texto, e.parceria_texto
                            FROM atendimento.envio_destinatarios d JOIN atendimento.envios e ON e.id = d.envio_id
                           WHERE d.id = %s""", (dest_id,)).fetchone()


def do_boletim(con, wa_id: str, agora: datetime):
    """D1b: o destinatario do boletim com "Quero saber mais" mais recente a este numero, com o convite nos
    ultimos 7 dias e sem recusa. None: nao recebeu, passou dos 7 dias, ou pediu para parar."""
    r = con.execute("""SELECT d.id FROM atendimento.envio_destinatarios d
                         JOIN atendimento.envios e ON e.id = d.envio_id
                         JOIN atendimento.modelos m ON m.nome = e.modelo
                        WHERE d.whatsapp = %s AND d.convite_em > %s AND m.botao = %s
                          AND d.resposta IS DISTINCT FROM 'nao_quero'
                        ORDER BY d.convite_em DESC LIMIT 1""",
                    (com_nove(wa_id), agora - DIAS, BOTAO)).fetchone()
    return _destinatario(con, r["id"]) if r else None


def e_do_cadastro(d) -> bool:
    return d is not None and d.get("id") is None


def linha(con, d):
    """#2129: a linha do envio, relida, quando o cliente da conversa veio pelo boletim; o proprio dicionario
    quando veio do cadastro (nao ha linha a reler)."""
    return d if e_do_cadastro(d) else _destinatario(con, d["id"])


def titulo(d) -> str:
    """D8: a ficha diz de onde veio."""
    return TITULO_CADASTRO if e_do_cadastro(d) else TITULO_BOLETIM


def _destino_da_empresa(con):
    return con.execute("""SELECT d.nome, d.whatsapp FROM atendimento.menu m
                            JOIN atendimento.destinos d ON d.id = m.destino_id AND d.ativo
                           WHERE m.chave = %s AND m.ativo""", (FOLHA_DA_EMPRESA,)).fetchone()


def quem_cuida(con, numero: str, da_agenda: list) -> tuple[str, str, str]:
    """D7, nesta ordem: o responsavel que a agenda trouxe (#2133); o da linha de envio mais recente deste numero;
    o destino de "Falar com a empresa" (canal `empresa`). (nome, whatsapp, canal); vazio se nem ele existir."""
    for a in da_agenda:
        w = "".join(c for c in (a.get("responsavel_whatsapp") or "") if c.isdigit())
        if w:
            return (a.get("responsavel_nome") or "").strip(), w, (a.get("responsavel_canal") or "").strip() or "agenda"
    r = con.execute("""SELECT responsavel_nome, responsavel_whatsapp FROM atendimento.envio_destinatarios
                        WHERE whatsapp = %s AND coalesce(responsavel_whatsapp, '') <> ''
                        ORDER BY convite_em DESC NULLS LAST, id DESC LIMIT 1""", (numero,)).fetchone()
    if r:
        return (r["responsavel_nome"] or "").strip(), "".join(c for c in r["responsavel_whatsapp"] if c.isdigit()), "envio"
    e = _destino_da_empresa(con)
    if e:
        return (e["nome"] or "").strip(), "".join(c for c in e["whatsapp"] if c.isdigit()), "empresa"
    return "", "", ""


def do_cadastro(con, wa_id: str, agora: datetime):
    """#2129 (D1, D4): o "cliente da conversa" de quem NAO veio pelo boletim, ou None. Entra o numero com `cliente`
    nos papeis de algum cadastro da agenda e SEM `equipe` nem `representante` em nenhum. Com um cadastro de
    cliente so, o codigo e o nome dele; com mais de um, nenhum dos dois (ela nao diz de qual cadastro e).
    `agora` fica na assinatura para o par com `do_boletim`."""
    numero = com_nove(wa_id or "")
    if not numero:
        return None
    todos = con.execute("SELECT * FROM atendimento.agenda WHERE numero = %s ORDER BY codigo", (numero,)).fetchall()
    papeis = {p for a in todos for p in (a["papeis"] or [])}
    if "cliente" not in papeis or papeis & {"equipe", "representante"}:
        return None
    clientes = [a for a in todos if "cliente" in (a["papeis"] or [])]
    um = clientes[0] if len(clientes) == 1 else None
    # #2163 (D2): com a chave, o numero em varias unidades do MESMO grupo e o grupo; grupos diferentes, como hoje
    g = grupo_do_numero(clientes) if um is None and reconhece_grupo(con) else None
    contatos = {(a["contato_nome"] or "").strip() for a in clientes} - {""}
    setores = {(a["contato_setor"] or "").strip() for a in clientes} - {""}
    nome, whats, canal = quem_cuida(con, numero, clientes)
    return {"id": None, "origem": "cadastro",
            "nome": (um["nome"] if um else g["nome"] if g else "") or "",
            "erp_codigo": um["codigo"] if um else g["codigo"] if g else None, "cadastros": len(clientes),
            "grupo": g["nome"] if g else "", "unidades": g["unidades"] if g else [],
            "contato_nome": contatos.pop() if len(contatos) == 1 else "",
            "contato_setor": setores.pop() if len(setores) == 1 else "",
            "papel": None, "whatsapp": numero, "cidade": "", "uf": "",
            "responsavel_nome": "" if canal == "empresa" else nome, "responsavel_whatsapp": whats,
            "canal": canal, "destino_nome": nome if canal == "empresa" else "",
            "culturas": [], "imagens": [], "imagens_envio": [], "imagens_enviadas": 0, "peca": "", "modelo": ""}


def da_conversa(con, conversa_id):
    """A linha de interesse da conversa: so a conversa da carteira tem."""
    return con.execute("SELECT * FROM atendimento.interesses WHERE conversa_id = %s", (conversa_id,)).fetchone()


def e_da_carteira(con, conversa) -> bool:
    return bool(conversa) and da_conversa(con, conversa["id"]) is not None


# ── a conversa e a resposta ─────────────────────────────────────────────────

def abrir(con, pessoa, d, entrada: str, agora: datetime):
    """(conversa, interesse) da carteira para o destinatario `d`. A conversa dele ainda aberta, ou parada ha
    menos de 7 dias, volta (`em_curso`); senao nasce uma, conduzida pela OlivIA, no no da `raiz_carteira`.
    #2129: o cliente do cadastro acha a dele pelo numero e pela origem; a conversa da carteira que ja esta
    aberta (a do boletim que passou dos 7 dias, por exemplo) continua sendo a dele."""
    aberta = motor._conversa_aberta(con, pessoa)
    if e_do_cadastro(d):
        velha = con.execute("""SELECT c.* FROM atendimento.interesses i
                                 JOIN atendimento.conversas c ON c.id = i.conversa_id
                                WHERE i.origem = 'cadastro' AND i.numero = %s AND c.bsuid = %s
                                  AND c.situacao IN ('em_curso', 'parou_no_meio') AND c.ultimo_toque_em > %s
                                ORDER BY c.id DESC LIMIT 1""", (d["whatsapp"], pessoa.bsuid, agora - DIAS)).fetchone()
        if aberta is not None and e_da_carteira(con, aberta):
            velha = aberta
    else:
        velha = con.execute("""SELECT c.* FROM atendimento.interesses i
                                 JOIN atendimento.conversas c ON c.id = i.conversa_id
                                WHERE i.destinatario_id = %s AND c.bsuid = %s
                                  AND c.situacao IN ('em_curso', 'parou_no_meio') AND c.ultimo_toque_em > %s
                                ORDER BY c.id DESC LIMIT 1""", (d["id"], pessoa.bsuid, agora - DIAS)).fetchone()
    if velha is not None and (aberta is None or aberta["id"] == velha["id"]):
        conversa = con.execute("UPDATE atendimento.conversas SET situacao = 'em_curso' WHERE id = %s RETURNING *",
                               (velha["id"],)).fetchone()
    else:
        conversa = motor._nova_conversa(con, pessoa, agora)
        raiz = motor._no(con, motor.RAIZ_CARTEIRA)
        conversa = con.execute("""UPDATE atendimento.conversas SET conduzida_por = 'olivia', no_atual_id = %s
                                   WHERE id = %s RETURNING *""",
                               (raiz["id"] if raiz else None, conversa["id"])).fetchone()
        con.execute("""INSERT INTO atendimento.interesses (destinatario_id, conversa_id, entrada, papel, criado_em,
                                                         erp_codigo, cliente_nome, numero, responsavel_nome,
                                                         responsavel_whatsapp, origem)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                    (d["id"], conversa["id"], entrada, d["papel"], agora, d["erp_codigo"], d["nome"] or "",
                     com_nove(pessoa.wa_id or "") or d["whatsapp"] or "", d.get("destino_nome") or d["responsavel_nome"] or "",
                     d["responsavel_whatsapp"] or "", "cadastro" if e_do_cadastro(d) else "boletim"))
    motor._chegou(con, pessoa, conversa, agora)
    return conversa, da_conversa(con, conversa["id"])


def marcar_saber(con, d, agora: datetime, texto: str | None = None) -> None:
    """A resposta `saber` na linha do envio (D1, D9). Nao passa por cima de recusa nem de aceite; o texto de
    quem entrou escrevendo fica em `resposta_texto`, como o `tratar_texto_de_convidado` de hoje.
    #2129: so com linha de envio (o cliente do cadastro nao tem)."""
    if e_do_cadastro(d):
        return
    con.execute("""UPDATE atendimento.envio_destinatarios
                      SET resposta = 'saber', resposta_em = CASE WHEN resposta = 'saber' THEN resposta_em ELSE %s END,
                          resposta_texto = coalesce(nullif(resposta_texto, ''), %s, resposta_texto)
                    WHERE id = %s AND (resposta IS NULL OR resposta IN ('texto', 'falar', 'saber'))""",
                (agora, (texto or "")[:500] or None, d["id"]))


# ── o primeiro bloco (D3) e a versao maior ──────────────────────────────────

def imagens_do(d) -> list:
    return list(d["imagens"] if d["imagens"] is not None else (d["imagens_envio"] or []))


def faltam_imagens(con, d) -> bool:
    atual = linha(con, d)
    return atual["imagens_enviadas"] < len(imagens_do(atual))


def mandar_material(con, saida, d, conversa_id, agora: datetime) -> int:
    """As imagens da versao maior que ainda nao sairam, na ordem; a primeira com o nome da peca. Quem chama
    sabe que a janela esta aberta (a pessoa acabou de tocar ou escrever). Devolve quantas sairam agora.
    #2129: sem boletim nao ha material (e a ferramenta nem e oferecida)."""
    if e_do_cadastro(d):
        return 0
    atual = _destinatario(con, d["id"])
    imagens = imagens_do(atual)
    con.execute("UPDATE atendimento.envio_destinatarios SET imagens_total = %s WHERE id = %s", (len(imagens), d["id"]))
    feitas = 0
    for i in range(atual["imagens_enviadas"], len(imagens)):
        try:
            w = saida.imagem(atual["whatsapp"], imagens[i], atual["peca"] if i == 0 else "")
        except Exception as falha:   # noqa: BLE001 -- a imagem que falhou fica para a OlivIA oferecer de novo
            con.execute("UPDATE atendimento.envio_destinatarios SET erro = %s WHERE id = %s", (str(falha)[:300], d["id"]))
            break
        motor._registrar(con, conversa_id, atual["whatsapp"], "imagem", "imagem %d de %s" % (i + 1, atual["peca"]), w)
        con.execute("UPDATE atendimento.envio_destinatarios SET imagens_enviadas = %s WHERE id = %s", (i + 1, d["id"]))
        feitas += 1
    return feitas


def saudacao(d, com_material: bool) -> str:
    nome = primeiro_nome(d["nome"])
    if com_material:
        return "Olá, %s! Aqui está o material completo do boletim." % nome
    return "Olá, %s! Que bom que você quer saber mais." % nome


def primeiro_bloco(con, saida, pessoa, d, conversa, agora: datetime, caminho: Path | None = None) -> None:
    """D3: a saudacao, as imagens e o texto da parceria. Do codigo, sem IA."""
    para = pessoa.para
    tem = bool(imagens_do(d))
    w = saida.texto(para, saudacao(d, tem))
    motor._registrar(con, conversa["id"], para, "texto", RESUMO_SAUDACAO, w)
    if tem:
        mandar_material(con, saida, d, conversa["id"], agora)
    texto = textos(con, d)["parceria"] if textos_do_envio.ligada(con) else parceria(caminho)[1]
    if texto:
        w = saida.texto(para, texto)
        motor._registrar(con, conversa["id"], para, "texto", RESUMO_PARCERIA, w)


def bloco_feito(con, conversa_id, d) -> bool:
    """O primeiro bloco ja saiu nesta conversa: a parceria registrada; ou, quando nao ha parceria para este
    cliente (#2169, a onda sem texto), a saudacao. Sem isto, cada toque repetia o bloco inteiro."""
    from .envio import motor_enviou
    if motor_enviou(con, conversa_id, RESUMO_PARCERIA):
        return True
    sem_parceria = not (textos(con, d)["parceria"] if textos_do_envio.ligada(con) else parceria()[1])
    return sem_parceria and motor_enviou(con, conversa_id, RESUMO_SAUDACAO)


def passar_representante(con, saida, pessoa, d, conversa) -> bool:
    """A linha de quem cuida do cliente, com o endereco dele (a mesma do portao e do toque "falar")."""
    if d.get("canal") == "empresa":
        # #2129 (D7): sem responsavel conhecido, o contato e o do canal "Falar com a empresa", sem nome de pessoa
        rep = "".join(c for c in (d["responsavel_whatsapp"] or "") if c.isdigit())
        texto = ("Fale direto com a %s por aqui: https://wa.me/%s" % (EQUIPE_COMERCIAL, rep)) if rep else ""
    else:
        texto = Envio.linha_do_representante(d)
    if not texto:
        return False
    w = saida.texto(pessoa.para, texto)
    motor._registrar(con, conversa["id"], pessoa.para, "texto", RESUMO_REPRESENTANTE, w)
    return bool(w)


# ── o interesse e a ficha (D5, D7) ──────────────────────────────────────────

def anotar(con, interesse, culturas: list[str], validas: list[str], agora: datetime, fora: str = ""):
    """Soma as culturas (so as da lista fechada: a linha, D13) as que ja estavam, e o pedido fora da linha,
    literal (D14). Devolve (a linha nova, se algo novo entrou)."""
    por_nome = {_chave(v): v for v in validas}
    juntas = list(interesse["culturas"] or [])
    foras = list(interesse.get("fora_da_linha") or [])
    novo = False
    for c in culturas or []:
        v = por_nome.get(_chave(c))
        if v and v not in juntas:
            juntas.append(v)
            novo = True
    fora = " ".join((fora or "").split())[:FORA_ATE]
    if fora and _chave(fora) not in {_chave(f) for f in foras}:
        foras.append(fora)
        novo = True
    linha = con.execute("""UPDATE atendimento.interesses SET culturas = %s, fora_da_linha = %s, anotado_em = %s
                            WHERE id = %s RETURNING *""", (juntas, foras, agora, interesse["id"])).fetchone()
    return linha, novo


def o_que_escreveu(con, conversa, atual: str = "") -> str:
    """O que o cliente escreveu nesta conversa, literal, numa linha (os textos e os toques, como a retomada le).
    `atual`: a mensagem desta vez, que ainda nao conta como processada e por isso nao esta no que se le."""
    ja = " ".join(motor._o_que_a_pessoa_disse(con, conversa).split())
    atual = " ".join((atual or "").split())
    if atual and atual not in ja:
        ja = (ja + " / " + atual) if ja else atual
    return ja[:TEXTO_ATE]


def ditas(d, interesse) -> str:
    """D14: as culturas com a marca do boletim, e o pedido fora da linha, literal. #2129: sem boletim, sem marca."""
    if e_do_cadastro(d):
        partes = list(interesse["culturas"] or [])
        partes += ["\"%s\" (fora da linha)" % f for f in interesse.get("fora_da_linha") or [] if f]
        return "; ".join(partes)
    return marcadas(interesse["culturas"], d["culturas"], interesse.get("fora_da_linha"))


def _culturas_ditas(d, interesse) -> str:
    return ditas(d, interesse) or "não indicou"


def _quem(d) -> str:
    local = " · ".join(x for x in ((d["cidade"] or "").strip(), (d["uf"] or "").strip()) if x)
    nome = (d["nome"] or "").strip() or (d.get("contato_nome") or "").strip() or "sem nome"
    if d["erp_codigo"] is None:   # #2129 (D4): o numero esta em cadastros de grupos diferentes
        return "%s (cadastro não identificado%s)" % (nome, (", " + local) if local else "")
    unidades = list(d.get("unidades") or []) if d.get("grupo") else []
    if unidades:   # #2163 (D7): o numero esta em N unidades do mesmo grupo
        lista = (" — unidades: %s" % "; ".join(unidades)) if len(unidades) <= UNIDADES_NA_FICHA else ""
        return "%s (%d unidades; código %s%s)%s" % (nome, len(unidades), d["erp_codigo"],
                                                    (", " + local) if local else "", lista)
    return "%s (código %s%s)" % (nome, d["erp_codigo"], (", " + local) if local else "")


def _papel_dito(d, interesse) -> str:
    papel = PAPEL_DITO.get(interesse["papel"] or "", "contato do cadastro")
    setor = (d.get("contato_setor") or "").strip() if e_do_cadastro(d) else ""
    return "%s (%s)" % (papel, setor) if setor else papel


def _relatorio(interesse) -> str:
    """#2147 (D8): o que a ficha diz do relatorio de produtos ("enviado em ...", "pedido; nao enviado: ..."), ou ""."""
    try:
        return (interesse["relatorio"] or "").strip()
    except (KeyError, TypeError):
        return ""


def texto_da_ficha(d, interesse, texto: str, numero: str, de_novo: bool = False) -> str:
    papel = _papel_dito(d, interesse)
    linhas = ["*%s* (conversa com a OlivIA%s)" % (titulo(d), ", atualizada" if de_novo else ""),
              "Cliente: %s" % _quem(d),
              "Quem falou: %s" % papel,
              "Culturas: %s" % _culturas_ditas(d, interesse),
              "Escreveu: %s" % (("\"%s\"" % texto) if texto else "nada além do toque em Quero saber mais")]
    if _relatorio(interesse):   # #2147 (D8): o relatorio de produtos, quando pedido
        linhas.append("Relatório de produtos: %s" % _relatorio(interesse))
    n = "".join(c for c in (numero or "") if c.isdigit())
    linhas.append(("Conversar com ele: https://wa.me/%s" % n) if n else "Sem número de WhatsApp na conversa.")
    return "\n".join(linhas)


def linha_da_ficha(d, interesse, texto: str, numero: str, de_novo: bool = False) -> str:
    """A ficha numa linha so, para a variavel do `olivia_resumo` (fora da janela): sem quebra nem espaco
    repetido (a Meta recusa os dois numa variavel), com o telefone escrito, cortada para caber."""
    from .lead import limpo, telefone
    papel = _papel_dito(d, interesse)
    # dono, 25/11/2026: a ficha leva o link do WhatsApp do cliente tambem fora da janela (antes, so o telefone)
    n = "".join(c for c in (numero or "") if c.isdigit())
    fim = ("conversar com ele: https://wa.me/%s (telefone %s)." % (n, telefone(numero))) if n else "sem número de WhatsApp."
    partes = ["%s%s: %s" % (titulo(d), " (atualizado)" if de_novo else "", _quem(d)), "falou o %s" % papel,
              "culturas: %s" % _culturas_ditas(d, interesse),
              "escreveu: %s" % (texto or "só tocou em Quero saber mais")]
    if _relatorio(interesse):   # #2147 (D8)
        partes.append("relatório de produtos: %s" % _relatorio(interesse))
    corpo = limpo("; ".join(partes), LINHA_ATE - len(fim) - 2)
    return limpo(corpo + "; " + fim, LINHA_ATE)


def mandar(con, saida, interesse, d, conversa, numero: str, agora: datetime, atual: str = "",
           de_novo: bool = False) -> bool:
    """A ficha a quem cuida do cliente (a linha do envio; #2129: no cliente do cadastro, D7). True: a Meta aceitou. NUNCA levanta. `de_novo` (D15: todo
    interesse declarado gera ficha): a ficha ja foi e entrou cultura nova -- sai outra, marcada atualizada."""
    def falhou(motivo: str) -> bool:
        print("interesse: ficha %d nao saiu: %s" % (interesse["id"], motivo[:200]), flush=True)
        con.execute("UPDATE atendimento.interesses SET erro = %s WHERE id = %s", (motivo[:500], interesse["id"]))
        return False

    if interesse["enviada_em"] is not None and not de_novo:
        return True
    para = "".join(c for c in (d["responsavel_whatsapp"] or "") if c.isdigit())
    if not para:
        return falhou("a linha do envio não tem o WhatsApp do responsável" if not e_do_cadastro(d)
                      else "nem a agenda, nem um envio, nem o destino de Falar com a empresa dão quem cuida dele")
    if com_nove(para) == com_nove(numero):
        return falhou("o responsável é a própria pessoa que conversou")
    texto = o_que_escreveu(con, conversa, atual)
    try:
        if janela_aberta(con, para, agora):
            como, w = "texto", saida.texto(para, texto_da_ficha(d, interesse, texto, numero, de_novo))
        else:
            m = modelo_do_uso(con, USO_DO_MODELO)
            if not m:
                return falhou("nenhum modelo ativo para %s" % USO_DO_MODELO)
            como, w = "modelo", saida.modelo(para, m["nome"], m["idioma"], [linha_da_ficha(d, interesse, texto, numero, de_novo)])
    except Exception as falha:   # noqa: BLE001 -- a ficha nunca derruba a conversa
        return falhou("%s: %s" % (type(falha).__name__, falha))
    if not w:
        return falhou("a Meta não aceitou a mensagem")
    con.execute("INSERT INTO atendimento.enviadas (wamid, para, tipo, resumo) VALUES (%s, %s, %s, %s)",
                (w, para, como, RESUMO_FICHA))
    con.execute("""UPDATE atendimento.interesses SET enviada_em = %s, enviada_como = %s, wamid = %s, erro = '',
                          texto = %s WHERE id = %s""", (agora, como, w, texto, interesse["id"]))
    return True


def quem_atende(d) -> str:
    if d.get("canal") == "empresa":
        return EQUIPE_COMERCIAL   # #2129 (D7): o canal "Falar com a empresa", sem nome de pessoa
    return nome_de_quem_atende(d["responsavel_nome"]) if (d["responsavel_nome"] or "").strip() else "quem cuida de você"


# ── o que vai ao ERP (D9) ───────────────────────────────────────────────────

ERP_ATE = 500
ERP_FECHA = timedelta(hours=24)


def resposta_ao_erp(linha: dict, agora: datetime) -> tuple[str, str | None]:
    """(resposta, texto) que o ERP ja conhece, para a resposta `saber` (passo 2: o ERP grava o texto so no
    estado "respondeu", e o estado so avanca -- o primeiro texto que chega fica). Enquanto a conversa corre:
    `falar` (tocou), sem texto. Com a ficha mandada, a conversa fechada, ou 24 h depois do toque: `texto`,
    com "Quis saber mais. Interesse: ..." e o que ele escreveu, ate 500 letras."""
    if not (linha.get("ficha_em") or not linha.get("conversa_aberta")
            or (linha.get("resposta_em") and agora - linha["resposta_em"] >= ERP_FECHA)):
        return "falar", None
    culturas = [c for c in (linha.get("culturas") or []) if c]
    texto = "Quis saber mais."
    # D14 (emenda de 25/11): cada cultura com a marca do boletim, e o pedido fora da linha, literal
    ditas = marcadas(culturas, linha.get("do_boletim"), [f for f in (linha.get("fora_da_linha") or []) if f])
    if ditas:
        texto += " Interesse: %s." % ditas
    escreveu = " ".join(((linha.get("escreveu") or "") or (linha.get("resposta_texto") or "")).split())
    if escreveu:
        texto += " Escreveu: \"%s\"" % escreveu
    if len(texto) > ERP_ATE:
        texto = texto[:ERP_ATE - 1].rstrip() + "…"
    return "texto", texto
