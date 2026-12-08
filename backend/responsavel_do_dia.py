"""O responsavel gravado nas linhas de envio segue o ERP (#1285, o caso Ceres; #1288, o caminho B).

O responsavel de cada cliente e gravado em `envio_destinatarios` quando o pedido nasce, e e DA LINHA que leem o
botao "Falar com meu atendimento", a copia, o resumo do lote, o aviso de recusa e a frase do portao da carteira
("Quem cuida de voce e ..."). Quando o cadastro do ERP muda (um representante sai, o dono troca quem cuida de um
cliente), a linha gravada continua apontando a pessoa antiga.

DOIS CAMINHOS, UM MIOLO:

- **A mao** (#1285): `scripts\\reatribuir_responsavel.py`, com o CSV dos responsaveis de hoje que nasce no
  marketing. Mostra, grava com o "antes" e desfaz. Continua valendo, e e o caminho de uma troca grande.
- **Sozinho** (#1288, dono em 08/12/2026: "fica pronto antes de vermos novo erro"): `seguir`, chamado pelas TELAS
  logo depois de a agenda do cadastro ser lida (ao subir e de hora em hora, #2520). Desde o #2133 a agenda ja traz quem cuida
  de cada cadastro: nao ha rota nova no ERP nem regra do dono fora do marketing.

AS TRAVAS DO CAMINHO SOZINHO, e por que cada uma existe:

1. a chave `envio.responsavel_segue_erp` nasce DESLIGADA (ausente = desligada) e liga pela tela Chaves;
2. so o WHATSAPP decide: grafia diferente do mesmo nome nao e troca (na rodada de 09/11, 37 das 90 linhas
   eram so a grafia do nome do dono);
3. a linha `sem_responsavel` NAO e religada sozinha: religar poe o cliente de volta na fila e um convite sai;
   isso continua sendo ato de pessoa, pelo script;
4. um TETO por rodada (`TETO`): acima dele nada e gravado e o dono e avisado -- uma agenda errada nao reescreve
   a carteira inteira; a saida da Ceres mexeu em 53 linhas, e um caso desse tamanho se roda a mao, olhando;
5. o "antes" e gravado em arquivo ANTES de qualquer UPDATE, e e por ele que o script desfaz.
"""
import csv
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from . import motor
from .banco import conexao
from .envio import CELULAR, RESUMO, Envio, _ja_recebeu, _nao_e_whatsapp, _ultimo_consentimento, com_nove

CANAIS = ("representante", "corretor", "dono", "flutuante")
CAMPOS = ("responsavel_nome", "responsavel_whatsapp", "responsavel_canal", "situacao")
CAMPOS_AVISO = ("nao_visto_em", "erro")
MOTIVO = "responsável saiu do atendimento (#1285)"
ANTES = ["tabela", "id", "campo", "valor_antigo"]

AJUSTE = "envio.responsavel_segue_erp"   # #1288: ausente = desligada; liga e desliga pela tela Chaves
TETO = 40                                # linhas por rodada; acima disso nao grava e avisa o dono
AVISO = "olivia_resumo"                  # o aviso de texto livre ao dono (o mesmo modelo do resumo da OlivIA)
FUSO = ZoneInfo("America/Sao_Paulo")


def ligado(con) -> bool:
    return motor._ajuste(con, AJUSTE, False) is True


# ── o miolo (era do script; #1285) ─────────────────────────────────────────────────────────────────────────

def _no_recorte(con, agora):
    return con.execute(
        """SELECT d.*, e.peca, e.tipo AS envio_tipo, e.situacao AS envio_situacao
             FROM atendimento.envio_destinatarios d
             JOIN atendimento.envios e ON e.id = d.envio_id
            WHERE e.situacao <> 'concluido'
               OR d.convite_em > %s
               OR (e.tipo = 'direta' AND d.convite_em IS NOT NULL)
            ORDER BY d.envio_id, d.posicao, d.id""",
        (agora - timedelta(days=Envio.PORTAO_DIAS),)).fetchall()


def planejar(con, novos: dict, agora: datetime | None = None, so_whatsapp: bool = False,
             religar: bool = True) -> dict:
    """O que mudaria: {"linhas": [(d, novo, o que acontece, {campo: valor novo})], "avisos": [aviso]}.
    `so_whatsapp` (#1288): a linha so muda se o WhatsApp do responsavel mudou. `religar=False` (#1288): a linha
    `sem_responsavel` fica como esta (religar e ato de pessoa)."""
    agora = agora or datetime.now(timezone.utc)
    linhas = []
    for d in _no_recorte(con, agora):
        r = novos.get(d["erp_codigo"])
        if not r:
            continue
        if so_whatsapp:
            if com_nove(d["responsavel_whatsapp"] or "") == com_nove(r["responsavel_whatsapp"]):
                continue
        elif (d["responsavel_nome"], d["responsavel_whatsapp"]) == (r["responsavel_nome"], r["responsavel_whatsapp"]):
            continue
        valores = {"responsavel_nome": r["responsavel_nome"], "responsavel_whatsapp": r["responsavel_whatsapp"],
                   "responsavel_canal": r["responsavel_canal"]}
        if d["situacao"] == "sem_responsavel":
            if not religar:
                continue
            # a regra do #1197 (`religar_sem_responsavel.py`), pelas mesmas funcoes do envio
            if _ultimo_consentimento(con, d["whatsapp"]) == "recusa":
                linhas.append((d, r, "fica fora: recusou antes", {}))
                continue
            if _ja_recebeu(con, d["whatsapp"], d["peca"]):
                linhas.append((d, r, "fica fora: já recebeu esta peça", {}))
                continue
            if _nao_e_whatsapp(con, d["whatsapp"]):
                linhas.append((d, r, "fica fora: o número não é WhatsApp", {}))
                continue
            valores["situacao"] = "aguardando"
            linhas.append((d, r, "volta à fila", valores))
        else:
            linhas.append((d, r, "muda", valores))
    hoje = {r["responsavel_whatsapp"] for r in novos.values()}
    antigos = {d["responsavel_whatsapp"] for d, _r, _o, v in linhas
               if v and d["responsavel_whatsapp"] and d["responsavel_whatsapp"] not in hoje}
    avisos = con.execute(
        """SELECT * FROM atendimento.avisos
            WHERE tipo = %s AND enviado_em IS NULL AND nao_visto_em IS NULL AND para_whatsapp = ANY(%s)
            ORDER BY id""", (RESUMO, sorted(antigos))).fetchall() if antigos else []
    return {"linhas": linhas, "avisos": avisos}


def _valor(v):
    return v.isoformat() if isinstance(v, datetime) else v


def gravar(con, plano: dict, antes: str) -> None:
    """Escreve o "antes" (um registro por campo mudado) e SO DEPOIS faz os UPDATE, numa transacao."""
    registros = []
    for d, _r, _o, valores in plano["linhas"]:
        registros += [("envio_destinatarios", d["id"], c, d[c]) for c, v in valores.items() if d[c] != v]
    for a in plano["avisos"]:
        registros += [("avisos", a["id"], c, a[c]) for c in CAMPOS_AVISO]
    with open(antes, "x", encoding="utf-8", newline="") as fh:   # "x": nunca sobrescreve um "antes"
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(ANTES)
        for tabela, id_, campo, valor in registros:
            w.writerow([tabela, id_, campo, json.dumps(_valor(valor), ensure_ascii=False)])
    for d, _r, _o, valores in plano["linhas"]:
        if valores:
            con.execute("UPDATE atendimento.envio_destinatarios SET %s WHERE id = %%s"
                        % ", ".join("%s = %%s" % c for c in valores), (*valores.values(), d["id"]))
    for a in plano["avisos"]:
        con.execute("UPDATE atendimento.avisos SET nao_visto_em = now(), erro = %s WHERE id = %s", (MOTIVO, a["id"]))


def desfazer(con, antes: str, gravar_: bool) -> list:
    """Devolve cada campo pelo id, como estava no "antes". [(tabela, id, campo, valor)]."""
    with open(antes, encoding="utf-8") as fh:
        registros = [(r["tabela"], int(r["id"]), r["campo"], json.loads(r["valor_antigo"]))
                     for r in csv.DictReader(fh)]
    permitidos = {"envio_destinatarios": CAMPOS, "avisos": CAMPOS_AVISO}
    for tabela, id_, campo, valor in registros:
        if campo not in permitidos.get(tabela, ()):
            raise SystemExit("campo fora do que este script grava: %s.%s" % (tabela, campo))
        if gravar_:
            con.execute("UPDATE atendimento.%s SET %s = %%s WHERE id = %%s" % (tabela, campo), (valor, id_))
    return registros


# ── o caminho sozinho (#1288) ──────────────────────────────────────────────────────────────────────────────

def da_agenda(con) -> dict:
    """{erp_codigo: {responsavel_nome, responsavel_whatsapp, responsavel_canal}}, da agenda lida do ERP (#2133).
    So o cadastro com UM responsavel valido (nome, celular e canal da casa). O que a agenda nao diz, ou diz de
    dois jeitos, fica de fora -- e a linha de envio desse cadastro fica como esta."""
    vistos: dict[int, set] = {}
    for a in con.execute("""SELECT DISTINCT codigo, responsavel_nome, responsavel_whatsapp, responsavel_canal
                              FROM atendimento.agenda WHERE coalesce(responsavel_whatsapp, '') <> ''"""):
        vistos.setdefault(a["codigo"], set()).add(
            ((a["responsavel_nome"] or "").strip(), com_nove(a["responsavel_whatsapp"]), (a["responsavel_canal"] or "").strip()))
    novos = {}
    for codigo, quem in vistos.items():
        if len({w for _n, w, _c in quem}) != 1:
            continue
        nome, whats, canal = sorted(quem)[0]
        if nome and CELULAR.match(whats) and canal in CANAIS:
            novos[codigo] = {"responsavel_nome": nome, "responsavel_whatsapp": whats, "responsavel_canal": canal}
    return novos


def _resumo(mudam: list) -> str:
    """De quem para quem, com a contagem: "3 de Ceres para Maicon"."""
    pares: dict[tuple, int] = {}
    for d, r, _o, _v in mudam:
        k = (motor.primeiro_nome(d["responsavel_nome"]) or "ninguém", motor.primeiro_nome(r["responsavel_nome"]))
        pares[k] = pares.get(k, 0) + 1
    return "; ".join("%d de %s para %s" % (n, de, para) for (de, para), n in sorted(pares.items(), key=lambda x: -x[1]))


def seguir(cfg, agora: datetime | None = None, pasta: Path | None = None) -> dict:
    """A rodada do dia, depois da agenda lida. Devolve {"estado": desligada | sem_agenda | nada | gravado | teto,
    "linhas": n, "avisos": n, "antes": caminho}. Nunca levanta para quem chama decidir: o chamador so loga."""
    agora = agora or datetime.now(timezone.utc)
    with conexao(cfg) as con:
        if not ligado(con):
            return {"estado": "desligada", "linhas": 0}
        novos = da_agenda(con)
        if not novos:
            return {"estado": "sem_agenda", "linhas": 0}   # o ERP sem o #2133, ou a agenda vazia: nada se afirma
        plano = planejar(con, novos, agora, so_whatsapp=True, religar=False)
        mudam = [x for x in plano["linhas"] if x[3]]
        if not mudam:
            return {"estado": "nada", "linhas": 0}
        from .vigia import _avisar
        if len(mudam) > TETO:
            _avisar(con, AVISO, ["Responsável dos envios: %d linhas apontam alguém diferente do cadastro de hoje (%s). "
                                 "É mais que o teto de %d por dia: NADA foi trocado. Confira o cadastro e rode a "
                                 "troca pelo script reatribuir_responsavel, olhando." % (len(mudam), _resumo(mudam), TETO)])
            print("responsavel: %d linhas divergem, acima do teto de %d: nada gravado" % (len(mudam), TETO), flush=True)
            return {"estado": "teto", "linhas": len(mudam)}
        pasta = Path(pasta) if pasta else Path(cfg.logs)
        pasta.mkdir(parents=True, exist_ok=True)
        antes = pasta / ("responsavel-antes-%s.csv" % agora.astimezone(FUSO).strftime("%Y%m%d-%H%M%S"))
        with con.transaction():
            gravar(con, {"linhas": mudam, "avisos": plano["avisos"]}, str(antes))
            _avisar(con, AVISO, ["Responsável dos envios: %d linha%s de envio passaram a seguir o cadastro de hoje "
                                 "(%s)%s. Para desfazer, o arquivo é %s." % (
                                     len(mudam), "" if len(mudam) == 1 else "s", _resumo(mudam),
                                     ("; %d resumo(s) guardado(s) do número antigo não saem mais" % len(plano["avisos"]))
                                     if plano["avisos"] else "", antes.name)])
        print("responsavel: %d linha(s) regravada(s), %d aviso(s) calado(s); antes em %s"
              % (len(mudam), len(plano["avisos"]), antes), flush=True)
        return {"estado": "gravado", "linhas": len(mudam), "avisos": len(plano["avisos"]), "antes": str(antes)}
