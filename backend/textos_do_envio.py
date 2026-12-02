"""#2169 / #2264: o texto do boletim e o da parceria, por envio, vindos do Marketing (congelados na aprovacao da
Agenda). Spec e plano: C:\\AxiaMarketing\\docs\\specs\\2026-12-02-texto-do-boletim-chega-a-olivia*.md.

Tres casos para a OlivIA (D3), com a chave `olivia.textos_do_envio` LIGADA:
- A: o cliente recebeu um envio -> o texto da peca que ELE recebeu e a parceria dessa onda;
- B: o numero esta na lista PREVISTA de uma onda aprovada que ainda nao saiu -> o conteudo e a parceria
  dela, sem dizer "como voce viu" e sem prometer o envio (a lista muda ate o disparo);
- C: nenhum dos dois -> sem boletim e sem parceria.
Desligada, nada aqui e lido: a OlivIA usa docs/olivia/*.md como antes.

Quem escreve: as rotas de rotas_pedido (/pedido/onda, /pedido/onda/retirar, /pedido/parceria) e
envio.receber_pedido. O Marketing nunca e chamado daqui (a seta da casa nao inverte).
"""
from . import motor

CHAVE = "olivia.textos_do_envio"
BOLETIM_ATE = 8000
PARCERIA_ATE = 2000


def ligada(con) -> bool:
    return motor._ajuste(con, CHAVE, False) is True


def _limpo(texto, ate: int) -> str:
    return (texto or "").replace("\r\n", "\n").strip()[:ate]


def parceria_atual(con, pedido_ref: str) -> str:
    """A ultima versao da parceria daquela onda (D6), ou ''."""
    v = con.execute("""SELECT texto FROM atendimento.parceria_versoes WHERE pedido_ref = %s
                        ORDER BY id DESC LIMIT 1""", (pedido_ref,)).fetchone()
    return v["texto"] if v else ""


def _nova_versao(con, pedido_ref: str, texto: str, por: str) -> bool:
    """Grava a versao se for diferente da atual. Devolve se gravou."""
    if not texto or texto == parceria_atual(con, pedido_ref):
        return False
    con.execute("INSERT INTO atendimento.parceria_versoes (pedido_ref, texto, por) VALUES (%s, %s, %s)",
                (pedido_ref, texto, por or ""))
    return True


def gravar_onda(con, dados: dict) -> dict:
    """A onda aprovada na Agenda: textos e lista prevista. Idempotente pelo `pedido_ref`: a mesma onda aprovada de
    novo troca textos e lista. Se o pedido ja virou envio (o backfill de uma onda que saiu antes do #2169), os
    textos VAZIOS do envio sao preenchidos e a lista prevista nao importa mais."""
    ref = dados["pedido_ref"]
    boletim = _limpo(dados.get("boletim_texto"), BOLETIM_ATE)
    parceria = _limpo(dados.get("parceria_texto"), PARCERIA_ATE)
    por = dados.get("aprovado_por") or ""
    envio = con.execute("SELECT id, boletim_texto, parceria_texto FROM atendimento.envios WHERE pedido_ref = %s",
                        (ref,)).fetchone()
    _nova_versao(con, ref, parceria, por)
    if envio:
        con.execute("""UPDATE atendimento.envios
                          SET boletim_texto = CASE WHEN boletim_texto = '' THEN %s ELSE boletim_texto END,
                              parceria_texto = %s
                        WHERE id = %s""", (boletim, parceria_atual(con, ref) or envio["parceria_texto"], envio["id"]))
        return {"pedido_ref": ref, "situacao": "envio", "envio_id": envio["id"]}
    con.execute(
        """INSERT INTO atendimento.ondas_previstas (pedido_ref, peca, boletim_texto, parceria_texto, aprovado_em)
           VALUES (%s, %s, %s, %s, %s)
           ON CONFLICT (pedido_ref) DO UPDATE SET peca = EXCLUDED.peca, boletim_texto = EXCLUDED.boletim_texto,
                  parceria_texto = EXCLUDED.parceria_texto, aprovado_em = EXCLUDED.aprovado_em,
                  recebida_em = now(), retirada_em = NULL""",
        (ref, dados.get("peca") or "", boletim, parceria_atual(con, ref), dados.get("aprovado_em")))
    con.execute("DELETE FROM atendimento.ondas_previstas_clientes WHERE pedido_ref = %s", (ref,))
    from .envio import com_nove, so_digitos
    n = 0
    for c in dados.get("clientes") or []:
        numero = com_nove(so_digitos(c.get("whatsapp") or ""))
        if not numero:
            continue
        n += con.execute("""INSERT INTO atendimento.ondas_previstas_clientes (pedido_ref, whatsapp, erp_codigo)
                            VALUES (%s, %s, %s) ON CONFLICT DO NOTHING""",
                         (ref, numero, c.get("erp_codigo"))).rowcount
    return {"pedido_ref": ref, "situacao": "prevista", "clientes": n}


def retirar_onda(con, pedido_ref: str) -> bool:
    """A onda recusada, cancelada ou devolvida no Marketing: sai do caso B. Envio que ja saiu nao muda."""
    return con.execute("""UPDATE atendimento.ondas_previstas SET retirada_em = now()
                           WHERE pedido_ref = %s AND retirada_em IS NULL AND envio_id IS NULL""",
                       (pedido_ref,)).rowcount > 0


def corrigir_parceria(con, pedido_ref: str, texto: str, por: str) -> dict:
    """D6: so a parceria se corrige depois da aprovacao (as paginas sao a arte). Vale na hora."""
    texto = _limpo(texto, PARCERIA_ATE)
    if not texto:
        raise ValueError("texto da parceria vazio")
    envio = con.execute("SELECT id FROM atendimento.envios WHERE pedido_ref = %s", (pedido_ref,)).fetchone()
    onda = con.execute("SELECT 1 FROM atendimento.ondas_previstas WHERE pedido_ref = %s", (pedido_ref,)).fetchone()
    if not envio and not onda:
        raise LookupError("nenhuma onda nem envio com a referência %s" % pedido_ref)
    gravou = _nova_versao(con, pedido_ref, texto, por)
    if envio:
        con.execute("UPDATE atendimento.envios SET parceria_texto = %s WHERE id = %s", (texto, envio["id"]))
    if onda:
        con.execute("UPDATE atendimento.ondas_previstas SET parceria_texto = %s WHERE pedido_ref = %s",
                    (texto, pedido_ref))
    return {"pedido_ref": pedido_ref, "mudou": gravou}


def no_disparo(con, pedido_ref: str, envio_id: int, parceria: str = "", por: str = "") -> None:
    """envio.receber_pedido: a onda prevista vira envio; a parceria do pedido entra no historico, e a ultima
    versao e a que vale."""
    con.execute("UPDATE atendimento.ondas_previstas SET envio_id = %s WHERE pedido_ref = %s", (envio_id, pedido_ref))
    _nova_versao(con, pedido_ref, _limpo(parceria, PARCERIA_ATE), por)
    atual = parceria_atual(con, pedido_ref)
    if atual:
        con.execute("UPDATE atendimento.envios SET parceria_texto = %s WHERE id = %s", (atual, envio_id))


def ler_onda(con, pedido_ref: str) -> dict | None:
    """Para o conferidor do Marketing: o que esta guardado aqui daquela onda."""
    e = con.execute("SELECT id, boletim_texto, parceria_texto FROM atendimento.envios WHERE pedido_ref = %s",
                    (pedido_ref,)).fetchone()
    o = con.execute("""SELECT boletim_texto, parceria_texto, retirada_em,
                              (SELECT count(*) FROM atendimento.ondas_previstas_clientes c
                                WHERE c.pedido_ref = o.pedido_ref) AS clientes
                         FROM atendimento.ondas_previstas o WHERE pedido_ref = %s""", (pedido_ref,)).fetchone()
    if not e and not o:
        return None
    base = e or o
    return {"pedido_ref": pedido_ref, "situacao": "envio" if e else ("retirada" if o["retirada_em"] else "prevista"),
            "boletim_texto": base["boletim_texto"], "parceria_texto": base["parceria_texto"],
            "clientes_previstos": o["clientes"] if o else None}


def prevista_do_numero(con, numero: str):
    """Caso B: a onda aprovada, nao retirada e ainda NAO enviada mais recente com este numero na lista prevista."""
    return con.execute(
        """SELECT o.pedido_ref, o.peca, o.boletim_texto, o.parceria_texto
             FROM atendimento.ondas_previstas o
             JOIN atendimento.ondas_previstas_clientes c ON c.pedido_ref = o.pedido_ref
            WHERE c.whatsapp = %s AND o.retirada_em IS NULL AND o.envio_id IS NULL
            ORDER BY o.aprovado_em DESC NULLS LAST, o.recebida_em DESC LIMIT 1""", (numero,)).fetchone()


def caso(con, numero: str, d: dict | None) -> dict:
    """O caso D3 de quem conversa. `d` e a linha do envio (caso A, com `boletim_texto`/`parceria_texto`) ou a do
    cadastro (`id` None). Devolve {"caso", "boletim", "parceria", "recebeu"}."""
    if d is not None and d.get("id") is not None and (d.get("boletim_texto") or d.get("parceria_texto")):
        return {"caso": "A", "boletim": d.get("boletim_texto") or "", "parceria": d.get("parceria_texto") or "",
                "recebeu": True}
    p = prevista_do_numero(con, numero) if numero else None
    if p and (p["boletim_texto"] or p["parceria_texto"]):
        return {"caso": "B", "boletim": p["boletim_texto"], "parceria": p["parceria_texto"], "recebeu": False}
    return {"caso": "C", "boletim": "", "parceria": "", "recebeu": False}


def alguma_parceria(con) -> bool:
    """A trava do modo carteira com a chave ligada: ha parceria aprovada em alguma onda (no lugar do arquivo)."""
    return con.execute("SELECT 1 FROM atendimento.parceria_versoes LIMIT 1").fetchone() is not None
