"""A agenda do cadastro: quem ja e nosso, pelo numero. #969, etapa 1.

DOIS LADOS:
- `atualizar` (processo das TELAS, ao subir e de hora em hora desde o #2520): le o ERP e troca a agenda
  inteira numa transacao. ERP fora do ar, ou agenda vazia: a de ontem continua, e o erro fica em
  `agenda_leitura` para a tela mostrar.
- `reconhecer` (RECEPCIONISTA, na chegada): procura o numero (com o 9, `com_nove`) e devolve o
  retrato que a conversa guarda. So REGISTRA: o motor nao muda de caminho por isso.
"""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from . import erp
from .banco import conexao
from .envio import com_nove

FUSO = ZoneInfo("America/Sao_Paulo")
#: #2520 (D2): de hora em hora (era as 06:00): o contato que o ERP marca como Logistica e reconhecido em ate uma hora
INTERVALO_DA_LEITURA = timedelta(hours=1)


def atualizar(cfg, buscar=erp.agenda, agora: datetime | None = None) -> dict:
    """Le e grava. Devolve {"linhas": n} ou {"erro": motivo}. Sem o segredo, nem tenta."""
    agora = agora or datetime.now(timezone.utc)
    if not cfg.erp_segredo:
        return {"erro": "a leitura do cadastro não está ligada"}
    try:
        linhas = buscar(cfg)
        if not linhas:
            raise erp.ErpIndisponivel("o ERP devolveu a agenda vazia")
    except erp.ErpIndisponivel as e:
        with conexao(cfg) as con:
            con.execute("INSERT INTO atendimento.agenda_leitura (lida_em, linhas, erro) VALUES (%s, NULL, %s)",
                        (agora, str(e)))
        return {"erro": str(e)}
    with conexao(cfg) as con:
        with con.transaction():
            con.execute("DELETE FROM atendimento.agenda")
            with con.cursor() as cur:
                cur.executemany(
                    """INSERT INTO atendimento.agenda (numero, codigo, nome, papeis, contato_setor, contato_nome,
                                                       responsavel_nome, responsavel_whatsapp, responsavel_canal,
                                                       grupo, grupo_nome, grupo_unidades, ativo, faixa, finalidades)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                       ON CONFLICT (numero, codigo) DO NOTHING""",
                    [(com_nove(l["numero"]), int(l["codigo"]), l.get("nome") or "", list(l.get("papeis") or []),
                      l.get("contato_setor") or "", l.get("contato_nome") or "", *_responsavel(l), *_grupo(l), _faixa(l),
                      _finalidades(l))
                     for l in linhas])
            con.execute("INSERT INTO atendimento.agenda_leitura (lida_em, linhas, erro) VALUES (%s, %s, '')",
                        (agora, len(linhas)))
    return {"linhas": len(linhas)}


def _responsavel(l: dict) -> tuple[str, str, str]:
    """#2129 (D7, D12): quem cuida do cadastro, quando o ERP mandar (#2133). A resposta de hoje nao traz as
    chaves: grava vazio. O WhatsApp com o 9, como o numero da agenda."""
    whats = "".join(c for c in str(l.get("responsavel_whatsapp") or "") if c.isdigit())
    return ((l.get("responsavel_nome") or "").strip(), com_nove(whats) if whats else "",
            (l.get("responsavel_canal") or "").strip())


def _grupo(l: dict) -> tuple[str, str, int, bool | None]:
    """#2163 (D8): o grupo do cadastro, quando o ERP mandar (#2170). A resposta de hoje nao traz as chaves: grava
    vazio, 0 e NULL (o ERP nao disse se esta ativo; vale como ativo), e o atendimento se comporta como hoje."""
    try:
        unidades = max(int(l.get("grupo_unidades") or 0), 0)
    except (TypeError, ValueError):
        unidades = 0
    ativo = l.get("ativo")
    return (str(l.get("grupo") or "").strip(), " ".join(str(l.get("grupo_nome") or "").split()), unidades,
            ativo if isinstance(ativo, bool) else None)


# #2279 (D10): as faixas que o ERP usa. A grafia do menos varia (hifen ou sinal de menos); grava o sinal de menos.
FAIXAS = {"A+": "A+", "A": "A", "A-": "A−", "A−": "A−", "A–": "A−", "RECUPERAR": "Recuperar"}


def _faixa(l: dict) -> str:
    """#2279 (D10): a faixa de hoje do cadastro, quando o ERP mandar. Sem o campo ou fora da lista, vazio: a coluna
    e o filtro da tela de Envios ficam em branco e o resto funciona. E coluna de tela: nao vai a OlivIA."""
    return FAIXAS.get(" ".join(str(l.get("faixa") or "").split()).upper(), "")


def _finalidades(l: dict) -> list[str]:
    """#2520 (D2): as finalidades do contato, quando o ERP mandar (#2521). Sem o campo, vazia: ninguem e reconhecido
    como contato de logistica, e o atendimento se comporta como hoje."""
    v = l.get("finalidades") or []
    if isinstance(v, str):
        v = [v]
    return sorted({str(x).strip().lower() for x in v if str(x).strip()})


def proxima_leitura(agora: datetime) -> datetime:
    """#2520 (D2): a proxima hora cheia."""
    alvo = agora.replace(minute=0, second=0, microsecond=0) + INTERVALO_DA_LEITURA
    return alvo


def ultima_leitura(con) -> dict | None:
    """A ultima leitura certa e, se a mais recente falhou, o erro dela."""
    certa = con.execute("""SELECT lida_em, linhas FROM atendimento.agenda_leitura WHERE erro = ''
                            ORDER BY lida_em DESC, id DESC LIMIT 1""").fetchone()
    ultima = con.execute("SELECT erro FROM atendimento.agenda_leitura ORDER BY lida_em DESC, id DESC LIMIT 1").fetchone()
    if not certa and not ultima:
        return None
    return {"lida_em": certa["lida_em"].isoformat() if certa else None,
            "linhas": certa["linhas"] if certa else 0,
            "erro": ultima["erro"] if ultima else ""}


def reconhecer(con, wa_id: str | None) -> dict | None:
    """O retrato para a conversa. None: a agenda nunca foi carregada (nao se afirma nada)."""
    if not con.execute("SELECT 1 FROM atendimento.agenda LIMIT 1").fetchone():
        return None
    achados = con.execute("SELECT * FROM atendimento.agenda WHERE numero = %s ORDER BY codigo",
                          (com_nove(wa_id or ""),)).fetchall()
    if len(achados) != 1:
        return {"erp_cadastros": len(achados), "erp_codigo": None, "erp_nome": None, "erp_papeis": None,
                "erp_contato_setor": None, "erp_contato_nome": None}
    a = achados[0]
    return {"erp_cadastros": 1, "erp_codigo": a["codigo"], "erp_nome": a["nome"], "erp_papeis": a["papeis"],
            "erp_contato_setor": a["contato_setor"], "erp_contato_nome": a["contato_nome"],
            "erp_finalidades": list(a["finalidades"] or [])}
