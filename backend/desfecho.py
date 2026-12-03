"""Quando uma conversa da OlivIA terminou bem (#2284, D9).

A regra morava dentro de `olivia.fechar_dia` (o vigia das 23:40, que grava `conversas.saida` e manda o resumo
ao dono). A tela da Recepcao precisa da MESMA conta para mostrar "OlivIA sem saida" na hora, sem esperar as
23:40: uma funcao so, chamada pelos dois, e os dois nao divergem.

Le da conversa: `curriculo` (ha candidatura), `ficha_da_carteira` (None sem ficha da carteira; True/False se a
ficha foi ou nao a quem atende), `situacao`, `ia_confirmou`, `link_em`, `trabalhe`, `conduzida_por`.
"""
from datetime import timedelta

#: parada ha tanto tempo sem desfecho, a conversa da OlivIA conta como sem saida (a mesma folga do vigia)
PARADA = timedelta(minutes=30)


def terminou_bem(c) -> bool:
    ok = (bool(c["curriculo"]) or c["situacao"] in ("com_link", "encerrada", "curriculo_recebido")
          or c["ia_confirmou"] is True or c["link_em"] is not None)
    if c["trabalhe"] and c["conduzida_por"] == "olivia":
        ok = bool(c["curriculo"])   # #1525: a conversa de vaga dela so termina bem com ficha ou curriculo
    if c["ficha_da_carteira"] is not None:
        ok = ok or bool(c["ficha_da_carteira"])   # #1754: a da carteira termina bem tambem com a ficha a quem atende
    return ok
