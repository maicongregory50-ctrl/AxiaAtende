"""#1620: mostra, liga ou desliga o MATERIAL PERSONALIZADO (a chave `material.personalizado`, que nasce
desligada na 080). Liga e desliga SEM restart: a decisao e na hora de mandar cada linha.

Desligada, o envio de material que pede o `material_personalizado` sai pelo convite de hoje
(`pecas_da_revenda`, "Quero receber" / "Nao quero receber"). Ligada, a revenda recebe a primeira arte inteira
na mensagem paga e as demais num toque, ou em qualquer resposta.

`ligar` RECUSA enquanto o `material_personalizado` nao estiver APROVADO na Meta: pergunta a Meta pelo mesmo
caminho de `python -m backend.modelos_meta --ver` (so leitura; este script NAO aplica migracao). Sem conseguir
perguntar (sem o token, rede fora), recusa e diz por que. Em producao, janela elevada:

    cd C:\\AxiaAtende
    $env:AXIAATENDE_AMBIENTE = 'producao'; $env:AXIAATENDE_PROCESSO = 'recepcionista'
    .\\.venv\\Scripts\\python.exe scripts\\material.py ver|ligar|desligar
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend import config, envio, modelos_meta  # noqa: E402
from backend.banco import conexao  # noqa: E402

CHAVE = "material.personalizado"


def situacao_na_meta(cfg, http=None) -> str:
    """A situacao do `material_personalizado` na Meta (APPROVED, PENDING, REJECTED...), ou "AUSENTE".
    Levanta RuntimeError quando nao da para perguntar."""
    try:
        modelos = modelos_meta.ver(cfg, http)
    except SystemExit as falta:   # _cliente sem o token: nao e producao elevada
        raise RuntimeError(str(falta)) from None
    except Exception as falha:  # noqa: BLE001 -- rede, resposta torta: nao se liga no escuro
        raise RuntimeError("a Meta nao respondeu: %s" % str(falha)[:200]) from None
    achados = [t for t in modelos if t.get("name") == envio.PERSONALIZADO]
    if not achados:
        return "AUSENTE"
    return str(achados[0].get("status") or "?").upper()


def trocar(cfg, ligar: bool) -> None:
    with conexao(cfg) as con:
        con.execute("""INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, %s::jsonb)
                       ON CONFLICT (chave) DO UPDATE SET valor = excluded.valor, atualizado_em = now()""",
                    (CHAVE, "true" if ligar else "false"))


def mostrar(cfg) -> None:
    with conexao(cfg) as con:
        ligada = envio.material_personalizado(con)
    print("%s: %s" % (CHAVE, "LIGADA (a revenda recebe a primeira arte e as demais num toque)" if ligada
                      else "desligada (o material sai pelo convite pecas_da_revenda, como antes)"))


def main(argv=None, cfg=None, http=None) -> int:
    acao = ((argv if argv is not None else sys.argv[1:]) or ["ver"])[0]
    if acao not in ("ver", "ligar", "desligar"):
        print("uso: material.py ver|ligar|desligar")
        return 2
    cfg = cfg or config.carregar()
    if acao == "ligar":
        try:
            st = situacao_na_meta(cfg, http)
        except RuntimeError as falha:
            print("RECUSADO: nao consegui perguntar a Meta se o %s esta aprovado (%s)." % (envio.PERSONALIZADO, falha))
            return 1
        if st != "APPROVED":
            print("RECUSADO: o %s esta %s na Meta; so liga com ele APPROVED." % (envio.PERSONALIZADO, st))
            return 1
        trocar(cfg, True)
    elif acao == "desligar":
        trocar(cfg, False)
    mostrar(cfg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
