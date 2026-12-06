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

from backend import chaves, config, envio  # noqa: E402
from backend.banco import conexao  # noqa: E402

CHAVE = "material.personalizado"


#: A pergunta a Meta mora em backend/chaves.py (#2436): e o pre-requisito de ligar, o mesmo da tela Chaves.
situacao_na_meta = chaves.situacao_na_meta


def trocar(cfg, ligar: bool, http=None) -> str:
    """#2436: pelo caminho unico da tela Chaves e dos scripts (backend/chaves.py), com o historico. Ligar confere
    antes o modelo APPROVED na Meta. Devolve "" ou o motivo da recusa."""
    with conexao(cfg) as con:
        return chaves.mudar(con, CHAVE, ligar, chaves.quem_no_servidor(), "script", cfg=cfg, http=http)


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
    if acao in ("ligar", "desligar"):
        motivo = trocar(cfg, acao == "ligar", http)
        if motivo:
            print("RECUSADO: %s" % motivo)
            return 1
    mostrar(cfg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
