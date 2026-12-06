"""#1952: liga, desliga ou mostra o recebimento de boleto pelo WhatsApp (a chave `boletos.receber`). Em
producao, janela elevada:

    cd C:\\AxiaAtende
    $env:AXIAATENDE_AMBIENTE = 'producao'; $env:AXIAATENDE_PROCESSO = 'recepcionista'
    .\\.venv\\Scripts\\python.exe scripts\\boletos.py ver|ligar|desligar

Sem restart: o recepcionista le a chave a cada mensagem. Desligada (ou ausente), o PDF de quem e de fora
segue o caminho de hoje, byte a byte; o que ja estava no transito termina (vai ao ERP, ou vence nos prazos
do #1528: 1 h sem antivirus, 24 h com o ERP fora).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend import chaves, config  # noqa: E402
from backend.banco import conexao  # noqa: E402


def main() -> int:
    acao = (sys.argv[1:] or ["ver"])[0]
    if acao not in ("ver", "ligar", "desligar"):
        print("uso: boletos.py ver|ligar|desligar")
        return 2
    cfg = config.carregar()
    with conexao(cfg) as con:
        if acao != "ver":
            # #2436: pelo caminho unico da tela Chaves e dos scripts (backend/chaves.py), com o historico
            motivo = chaves.mudar(con, "boletos.receber", acao == "ligar", chaves.quem_no_servidor(), "script")
            if motivo:
                print("RECUSADO: %s" % motivo)
                return 1
        ligado = con.execute("SELECT valor FROM atendimento.ajustes WHERE chave = 'boletos.receber'").fetchone()
        n = con.execute("""SELECT estado, count(*) AS n FROM atendimento.boletos_transito
                            WHERE criado_em > now() - interval '30 days' GROUP BY estado ORDER BY estado""").fetchall()
    print("boleto pelo WhatsApp: %s" % ("LIGADO" if ligado and ligado["valor"] is True else "desligado"))
    print("ultimos 30 dias: %s" % (", ".join("%s %d" % (r["estado"], r["n"]) for r in n) or "nenhum"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
