"""#1525: liga, desliga ou mostra a CONDUCAO DA CONVERSA DE VAGA pela OlivIA (a chave `olivia.conduz_vaga`,
que nasce desligada na 067). Liga e desliga SEM restart. So vale com `OLIVIA_FALA=true` no recepcionista.
Em producao, janela elevada:

    cd C:\\AxiaAtende
    $env:AXIAATENDE_AMBIENTE = 'producao'; $env:AXIAATENDE_PROCESSO = 'recepcionista'
    .\\.venv\\Scripts\\python.exe scripts\\olivia.py mostrar|ligar-vaga|desligar-vaga

#1589: `ligar-venda|desligar-venda`, a conversa de quem quer comprar (070). #1660: `ligar-qualifica|
desligar-qualifica`, o piloto da qualificacao do produtor rural (072); recusa ligar com a venda desligada.
#2052: `ligar-casa|desligar-casa`, a OlivIA conversa com quem e da casa, sem menu (o modo casa). So o DONO liga;
recusa ligar com `interno.ligado` desligada. A chave nao tem linha na migracao (ausente = desligada). Sem restart.
#1754: `ligar-carteira|desligar-carteira`, a OlivIA atende o cliente da carteira no boletim (077). So o DONO
liga, e `ligar-carteira` RECUSA enquanto docs/olivia/parceria-da-carteira.md nao disser APROVADO.
Emenda de 25/11 (D13): `linha` mostra a lista de culturas da linha (o que ela anota, 078); `linha "Aveia
preta;Centeio;..."` troca a lista inteira, separada por ponto e virgula. Sem restart.
#2129: `ligar-carteira-sempre|desligar-carteira-sempre`, o cliente do cadastro fala sempre com ela (082). So o
DONO liga; RECUSA com `olivia.atende_carteira` desligada ou o texto da parceria sem aprovacao. Sem restart.
#2147: `ligar-relatorio|desligar-relatorio`, ela oferece o relatorio de produtos e o sistema manda o PDF (083).
`ligar-relatorio` RECUSA se a porta do ERP (#2148) nao responder a uma chamada de conferencia, feita com a
configuracao das TELAS (o segredo do ERP mora no .env.secrets; rodar em janela elevada). Sem restart.
#2163: `ligar-grupo|desligar-grupo`, o numero em varias unidades do mesmo grupo e reconhecido pelo grupo e o
relatorio cobre so as unidades do numero (084). `ligar-grupo` RECUSA enquanto a agenda nao trouxer o grupo (o ERP
sem o #2170, ou a agenda ainda nao relida) ou a porta do relatorio nao responder. Sem restart.

#2128: `ligar-fretes|desligar-fretes`, a OlivIA confere os fretes que a Logistica liberou para carga no ERP (#2416)
quando um transportador fala de uma carga nossa (087). `ligar-fretes` RECUSA se a porta do ERP nao responder (com a
configuracao das TELAS: janela elevada). Desligar tira a ferramenta e para a copia, sem restart.
#2128 etapa 2: `ligar-proposta-frete|desligar-proposta-frete`, quem procura carga sai do filtro de fornecedor e ela
colhe a proposta (valor pedido, caminhao, quando carrega) e manda a ficha a quem cuida dos fretes (088). Ligar
RECUSA sem `olivia.ve_fretes` ligada. Sem restart.

#2169/#2264: `ligar-textos-do-envio|desligar-textos-do-envio`, a OlivIA le o texto do boletim e da parceria do
ENVIO (congelado na aprovacao da Agenda do Marketing; casos A, B e C), e nao de docs/olivia (085). So o DONO liga;
RECUSA enquanto nenhuma onda tiver parceria. `fatos <numero>` mostra, so lendo, o caso e o texto que ela teria com a
chave ligada. Sem restart.

`ligar-vaga` RECUSA ligar enquanto algum texto de cadastro da ficha ainda tiver a marca [TEXTO DO DONO]:
o texto provisorio da 067 nao sai para candidato nenhum.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend import config, erp, fretes_erp, interesse, olivia, proposta_frete, relatorio_erp, textos_do_envio  # noqa: E402
from backend.banco import conexao  # noqa: E402

MARCA = "[TEXTO DO DONO]"


def provisorios(con) -> list[str]:
    return [r["chave"] for r in con.execute("""SELECT chave FROM atendimento.respostas_da_vaga
                                                WHERE ativo AND position(%s in texto) > 0 ORDER BY ordem, chave""",
                                            (MARCA,)).fetchall()]


def linha(cfg, nova: str | None) -> int:
    """#1754 (D13): mostra ou troca a lista de culturas da linha, a lista fechada de anotar_interesse."""
    with conexao(cfg) as con:
        if nova is not None:
            itens = []
            for c in nova.split(";"):
                c = " ".join(c.split())
                if c and c.lower() not in [x.lower() for x in itens]:
                    itens.append(c[:60])
            if not itens:
                print("RECUSADO: a lista nova esta vazia")
                return 1
            n = con.execute("""UPDATE atendimento.ajustes SET valor = %s::jsonb, atualizado_em = now()
                                WHERE chave = %s""", (json.dumps(itens, ensure_ascii=False), interesse.LINHA)).rowcount
            if n != 1:
                print("RECUSADO: o ajuste %s nao existe neste banco (a migracao 078 nao foi aplicada?)" % interesse.LINHA)
                return 1
        atual = interesse.culturas_da_linha(con)
    print("culturas da linha (%s), %d:" % (interesse.LINHA, len(atual)))
    for i, c in enumerate(atual, 1):
        print("  %2d. %s" % (i, c))
    return 0


def main() -> int:
    acao = (sys.argv[1:] or ["mostrar"])[0]
    if acao not in ("mostrar", "ligar-vaga", "desligar-vaga", "ligar-venda", "desligar-venda",
                    "ligar-qualifica", "desligar-qualifica", "ligar-carteira", "desligar-carteira", "linha",
                    "espera-rajada", "filtro-fornecedor", "ligar-casa", "desligar-casa", "ligar-carteira-sempre",
                    "desligar-carteira-sempre", "ligar-relatorio", "desligar-relatorio", "ligar-grupo",
                    "desligar-grupo", "ligar-textos-do-envio", "desligar-textos-do-envio", "fatos",
                    "ligar-fretes", "desligar-fretes", "sonda-distante", "ligar-proposta-frete",
                    "desligar-proposta-frete", "ficha-empresa"):
        print("       sonda-distante [ligar|desligar]")
        print("       ficha-empresa [ligar|desligar]")
        print("uso: olivia.py mostrar|ligar-vaga|desligar-vaga|ligar-venda|desligar-venda|"
              "ligar-qualifica|desligar-qualifica|ligar-carteira|desligar-carteira|linha [\"A;B;C\"]|"
              "espera-rajada [segundos]|filtro-fornecedor [ligar|desligar]|ligar-casa|desligar-casa|"
              "ligar-carteira-sempre|desligar-carteira-sempre|ligar-relatorio|desligar-relatorio|"
              "ligar-grupo|desligar-grupo|ligar-textos-do-envio|desligar-textos-do-envio|fatos <numero>|"
              "ligar-fretes|desligar-fretes|ligar-proposta-frete|desligar-proposta-frete")
        return 2
    cfg = config.carregar()
    if acao == "fatos":
        return fatos(cfg, sys.argv[2] if len(sys.argv) > 2 else "")
    if acao == "sonda-distante":
        # dono, 04/12/2026: Norte, Nordeste e Centro-Oeste so atacado (12 t). O ajuste nao tem migracao: ausente =
        # ligado. Desligado, quem e de la recebe o contato como qualquer outro estado. Sem restart.
        with conexao(cfg) as con:
            if len(sys.argv) > 2:
                if sys.argv[2] not in ("ligar", "desligar"):
                    print("RECUSADO: ligar ou desligar")
                    return 1
                con.execute("""INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, %s::jsonb)
                               ON CONFLICT (chave) DO UPDATE SET valor = excluded.valor, atualizado_em = now()""",
                            (olivia.AJUSTE_SONDA, "true" if sys.argv[2] == "ligar" else "false"))
            print("%s: %s" % (olivia.AJUSTE_SONDA,
                              "ligada (regiao distante: sonda o volume; abaixo de 12 t explica a logistica e encerra)"
                              if olivia.sonda_distante(con) else "desligada (ou a venda esta desligada): o contato sai como antes"))
        return 0
    if acao == "ficha-empresa":
        # dono, 06/12/2026 (o Rodrigo, da BAT Brasil): quem fala por uma empresa tem a ficha mandada a quem atende
        # antes do cartao. O ajuste nao tem migracao: ausente = ligado. Sem restart.
        with conexao(cfg) as con:
            if len(sys.argv) > 2:
                if sys.argv[2] not in ("ligar", "desligar"):
                    print("RECUSADO: ligar ou desligar")
                    return 1
                con.execute("""INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, %s::jsonb)
                               ON CONFLICT (chave) DO UPDATE SET valor = excluded.valor, atualizado_em = now()""",
                            (olivia.AJUSTE_FICHA_EMPRESA, "true" if sys.argv[2] == "ligar" else "false"))
            print("%s: %s" % (olivia.AJUSTE_FICHA_EMPRESA,
                              "ligada (quem fala por empresa: a ficha vai a quem atende antes do cartao)"
                              if olivia.ficha_de_empresa(con) else "desligada (ou a venda esta desligada): so o cartao, como antes"))
        return 0
    if acao == "filtro-fornecedor":
        # dono, 30/11/2026: quem quer VENDER a Renascer ouve que nao ha demanda aberta e a oferta nao segue
        # adiante. O ajuste nao tem migracao: ausente = ligado. Desligado, volta o botao de Fornecedores. Sem restart.
        with conexao(cfg) as con:
            if len(sys.argv) > 2:
                if sys.argv[2] not in ("ligar", "desligar"):
                    print("RECUSADO: ligar ou desligar")
                    return 1
                con.execute("""INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, %s::jsonb)
                               ON CONFLICT (chave) DO UPDATE SET valor = excluded.valor, atualizado_em = now()""",
                            (olivia.AJUSTE_FILTRA_FORNECEDOR, "true" if sys.argv[2] == "ligar" else "false"))
            print("%s: %s" % (olivia.AJUSTE_FILTRA_FORNECEDOR,
                              "ligado (a oferta de fornecedor nao segue adiante)" if olivia.filtra_fornecedor(con)
                              else "desligado (o botao de Fornecedores, como antes)"))
        return 0
    if acao in ("ligar-casa", "desligar-casa"):
        # #2052 (D6): o modo casa. Vale so com OLIVIA_FALA=true no recepcionista e interno.ligado ligada.
        from backend import casa, internos
        with conexao(cfg) as con:
            if acao == "ligar-casa" and not internos.ligado(con):
                print("RECUSADO: interno.ligado esta desligada; sem ela ninguem e reconhecido como da casa")
                return 1
            con.execute("""INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, %s::jsonb)
                           ON CONFLICT (chave) DO UPDATE SET valor = excluded.valor, atualizado_em = now()""",
                        (casa.AJUSTE, "true" if acao == "ligar-casa" else "false"))
            print("%s: %s (vale so com OLIVIA_FALA=true; desliga com desligar-casa, sem restart)"
                  % (casa.AJUSTE, "LIGADA" if casa.ligado(con) else "desligada"))
        return 0
    if acao == "linha":
        return linha(cfg, sys.argv[2] if len(sys.argv) > 2 else None)
    if acao == "espera-rajada":
        # #1929: quantos segundos o texto digitado espera antes da resposta da OlivIA (a rajada). 0 desliga.
        # O ajuste nao tem migracao: ausente vale o padrao do codigo. Sem restart.
        with conexao(cfg) as con:
            if len(sys.argv) > 2:
                if not sys.argv[2].isdigit() or int(sys.argv[2]) > 30:
                    print("RECUSADO: segundos inteiros, de 0 a 30")
                    return 1
                con.execute("""INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, %s::jsonb)
                               ON CONFLICT (chave) DO UPDATE SET valor = excluded.valor, atualizado_em = now()""",
                            (olivia.AJUSTE_ESPERA, sys.argv[2]))
            print("%s = %g s (0 = sem espera)" % (olivia.AJUSTE_ESPERA, olivia.espera_da_rajada(con)))
        return 0
    with conexao(cfg) as con:
        if acao == "ligar-vaga":
            falta = provisorios(con)
            if falta:
                print("RECUSADO: ainda ha texto provisorio %s em: %s" % (MARCA, ", ".join(falta)))
                print("Troque esses textos (respostas_da_vaga) pelos do dono e rode de novo.")
                return 1
        if acao in ("ligar-vaga", "desligar-vaga"):
            con.execute("""UPDATE atendimento.ajustes SET valor = %s::jsonb, atualizado_em = now()
                            WHERE chave = %s""", ("true" if acao == "ligar-vaga" else "false", olivia.AJUSTE_CONDUZ))
        if acao in ("ligar-venda", "desligar-venda"):
            # #1589: a conversa de quem quer comprar. A chave nasce na migracao 070; sem a linha, nada muda.
            n = con.execute("""UPDATE atendimento.ajustes SET valor = %s::jsonb, atualizado_em = now()
                                WHERE chave = %s""", ("true" if acao == "ligar-venda" else "false",
                                                      olivia.AJUSTE_VENDA)).rowcount
            if n != 1:
                print("RECUSADO: o ajuste %s nao existe neste banco (a migracao 070 nao foi aplicada?)"
                      % olivia.AJUSTE_VENDA)
                return 1
        if acao in ("ligar-qualifica", "desligar-qualifica"):
            # #1660: o piloto da qualificacao do produtor rural. A chave nasce na migracao 072 e so vale com a
            # venda ligada: ligar com a venda desligada nao faria nada, e por isso e recusado.
            if acao == "ligar-qualifica" and not olivia.conduz_venda(con):
                print("RECUSADO: a conversa de quem quer comprar (%s) esta desligada; ligue-a antes (ligar-venda)"
                      % olivia.AJUSTE_VENDA)
                return 1
            n = con.execute("""UPDATE atendimento.ajustes SET valor = %s::jsonb, atualizado_em = now()
                                WHERE chave = %s""", ("true" if acao == "ligar-qualifica" else "false",
                                                      olivia.AJUSTE_QUALIFICA)).rowcount
            if n != 1:
                print("RECUSADO: o ajuste %s nao existe neste banco (a migracao 072 nao foi aplicada?)"
                      % olivia.AJUSTE_QUALIFICA)
                return 1
        if acao in ("ligar-carteira", "desligar-carteira"):
            # #1754 (D11): a chave nasce na 077. Ligar exige o texto da parceria aprovado pelo dono.
            if acao == "ligar-carteira" and not _parceria_ok(con):
                print("RECUSADO: o texto da parceria (%s) ainda nao esta APROVADO" % _de_onde(con))
                return 1
            n = con.execute("""UPDATE atendimento.ajustes SET valor = %s::jsonb, atualizado_em = now()
                                WHERE chave = %s""", ("true" if acao == "ligar-carteira" else "false",
                                                      interesse.AJUSTE)).rowcount
            if n != 1:
                print("RECUSADO: o ajuste %s nao existe neste banco (a migracao 077 nao foi aplicada?)"
                      % interesse.AJUSTE)
                return 1
        if acao in ("ligar-fretes", "desligar-fretes"):
            # #2128: a chave nasce na 087. Ligar confere antes a porta do ERP (#2416), com o segredo das telas.
            if acao == "ligar-fretes":
                motivo = erp.conferir_fretes(_cfg_das_telas())
                if motivo:
                    print("RECUSADO: a porta dos fretes liberados no ERP nao respondeu: %s" % motivo)
                    return 1
            n = con.execute("""UPDATE atendimento.ajustes SET valor = %s::jsonb, atualizado_em = now()
                                WHERE chave = %s""", ("true" if acao == "ligar-fretes" else "false",
                                                      fretes_erp.AJUSTE)).rowcount
            if n != 1:
                print("RECUSADO: o ajuste %s nao existe neste banco (a migracao 087 nao foi aplicada?)"
                      % fretes_erp.AJUSTE)
                return 1
        if acao in ("ligar-proposta-frete", "desligar-proposta-frete"):
            # #2128 etapa 2: a chave nasce na 088. Ligar exige a etapa 1 (olivia.ve_fretes) ligada.
            if acao == "ligar-proposta-frete" and not fretes_erp.ligado(con):
                print("RECUSADO: ligue antes os fretes liberados (ligar-fretes)")
                return 1
            n = con.execute("""UPDATE atendimento.ajustes SET valor = %s::jsonb, atualizado_em = now()
                                WHERE chave = %s""", ("true" if acao == "ligar-proposta-frete" else "false",
                                                      proposta_frete.AJUSTE)).rowcount
            if n != 1:
                print("RECUSADO: o ajuste %s nao existe neste banco (a migracao 088 nao foi aplicada?)"
                      % proposta_frete.AJUSTE)
                return 1
        if acao in ("ligar-relatorio", "desligar-relatorio"):
            # #2147 (D11): a chave nasce na 083. Ligar confere antes a porta do ERP (#2148), com o segredo das telas.
            if acao == "ligar-relatorio":
                motivo = erp.conferir_relatorio(_cfg_das_telas())
                if motivo:
                    print("RECUSADO: a porta do relatorio no ERP nao respondeu: %s" % motivo)
                    return 1
            n = con.execute("""UPDATE atendimento.ajustes SET valor = %s::jsonb, atualizado_em = now()
                                WHERE chave = %s""", ("true" if acao == "ligar-relatorio" else "false",
                                                      relatorio_erp.AJUSTE)).rowcount
            if n != 1:
                print("RECUSADO: o ajuste %s nao existe neste banco (a migracao 083 nao foi aplicada?)"
                      % relatorio_erp.AJUSTE)
                return 1
        if acao in ("ligar-grupo", "desligar-grupo"):
            # #2163 (D9): a chave nasce na 084. Ligar so com o grupo na agenda e a porta do relatorio no ar (#2170).
            if acao == "ligar-grupo":
                n = con.execute("SELECT count(*) AS n FROM atendimento.agenda WHERE grupo <> ''").fetchone()["n"]
                if not n:
                    print("RECUSADO: a agenda ainda nao traz o grupo (o ERP sem o #2170, ou a agenda nao foi relida "
                          "depois dele)")
                    return 1
                motivo = erp.conferir_relatorio(_cfg_das_telas())
                if motivo:
                    print("RECUSADO: a porta do relatorio no ERP nao respondeu: %s" % motivo)
                    return 1
            n = con.execute("""UPDATE atendimento.ajustes SET valor = %s::jsonb, atualizado_em = now()
                                WHERE chave = %s""", ("true" if acao == "ligar-grupo" else "false",
                                                      interesse.AJUSTE_GRUPO)).rowcount
            if n != 1:
                print("RECUSADO: o ajuste %s nao existe neste banco (a migracao 084 nao foi aplicada?)"
                      % interesse.AJUSTE_GRUPO)
                return 1
        if acao in ("ligar-carteira-sempre", "desligar-carteira-sempre"):
            # #2129 (D10): a chave nasce na 082 e so vale com a carteira ligada e a parceria aprovada
            if acao == "ligar-carteira-sempre" and not interesse.ligado(con):
                print("RECUSADO: a carteira no boletim (%s) esta desligada; ligue-a antes (ligar-carteira)"
                      % interesse.AJUSTE)
                return 1
            if acao == "ligar-carteira-sempre" and not _parceria_ok(con):
                print("RECUSADO: o texto da parceria (%s) ainda nao esta APROVADO" % _de_onde(con))
                return 1
            n = con.execute("""UPDATE atendimento.ajustes SET valor = %s::jsonb, atualizado_em = now()
                                WHERE chave = %s""", ("true" if acao == "ligar-carteira-sempre" else "false",
                                                      interesse.AJUSTE_SEMPRE)).rowcount
            if n != 1:
                print("RECUSADO: o ajuste %s nao existe neste banco (a migracao 082 nao foi aplicada?)"
                      % interesse.AJUSTE_SEMPRE)
                return 1
        if acao in ("ligar-textos-do-envio", "desligar-textos-do-envio"):
            # #2169 (passo 19): a chave nasce na 085. Ligar so com parceria em alguma onda (senao ela nao saberia nada).
            if acao == "ligar-textos-do-envio" and not textos_do_envio.alguma_parceria(con):
                print("RECUSADO: nenhuma onda aprovada tem o texto da parceria ainda (aprove uma onda na Agenda, ou "
                      "rode o congelar_textos_olivia do Marketing)")
                return 1
            n = con.execute("""UPDATE atendimento.ajustes SET valor = %s::jsonb, atualizado_em = now()
                                WHERE chave = %s""", ("true" if acao == "ligar-textos-do-envio" else "false",
                                                      textos_do_envio.CHAVE)).rowcount
            if n != 1:
                print("RECUSADO: o ajuste %s nao existe neste banco (a migracao 085 nao foi aplicada?)"
                      % textos_do_envio.CHAVE)
                return 1
        textos_ligada = textos_do_envio.ligada(con)
        ondas = con.execute("""SELECT count(*) FILTER (WHERE envio_id IS NULL AND retirada_em IS NULL) AS previstas,
                                      count(*) AS todas FROM atendimento.ondas_previstas""").fetchone()
        parceria_ok = _parceria_ok(con)
        ligada = olivia.conduz_vaga(con)
        sempre = interesse.sempre_ligado(con)
        relatorio = relatorio_erp.ligado(con)
        grupo = interesse.reconhece_grupo(con)
        com_grupo = con.execute("SELECT count(*) AS n FROM atendimento.agenda WHERE grupo <> ''").fetchone()["n"]
        venda = olivia.conduz_venda(con)
        carteira = interesse.ligado(con)
        from backend import casa as casa_mod
        casa_ligada = casa_mod.ligado(con)
        qualifica = olivia.qualifica(con)
        estados = olivia._estados_do_piloto(con)
        destinos = {r["chave"]: r["nome"] for r in con.execute(
            """SELECT m.chave, d.nome FROM atendimento.menu m LEFT JOIN atendimento.destinos d ON d.id = m.destino_id
                WHERE m.chave = ANY(%s)""", ([olivia.FOLHA_DO_PRODUTOR + uf.lower() for uf in estados],)).fetchall()}
        toque = olivia._horas(con, "olivia.vaga_toque_h", 2)
        parcial = olivia._horas(con, "olivia.ficha_parcial_h", 4)
        falta = provisorios(con)
    print("conducao da vaga pela OlivIA (#1525): %s (ambiente %s; vale so com OLIVIA_FALA=true)"
          % ("LIGADA" if ligada else "desligada", cfg.ambiente))
    print("toque unico: %.0f h depois da ultima mensagem da pessoa; ficha parcial: %.0f h depois do toque"
          % (toque.total_seconds() / 3600, parcial.total_seconds() / 3600))
    print("textos provisorios %s: %s" % (MARCA, ", ".join(falta) or "nenhum"))
    print("conversa de quem quer comprar pela OlivIA (#1589): %s (vale so com OLIVIA_FALA=true)"
          % ("LIGADA" if venda else "desligada"))
    print("qualificacao do produtor rural (#1660): %s; estados do piloto: %s" % (
        "LIGADA" if qualifica else "desligada", ", ".join(estados) or "nenhum"))
    for chave, nome in sorted(destinos.items()):
        print("  %s -> ficha e cartao para: %s" % (chave, nome or "SEM DESTINO"))
    print("a carteira no boletim (#1754): %s; texto da parceria: %s" % (
        "LIGADA" if carteira else "desligada", "APROVADO" if parceria_ok else "rascunho"))
    print("os textos do envio (#2169): %s; ondas previstas no ar: %d (de %d recebidas)%s" % (
        "LIGADA (o boletim e a parceria vem de cada envio)" if textos_ligada
        else "desligada (o boletim e a parceria vem de docs/olivia)", ondas["previstas"], ondas["todas"], ""))
    print("o cliente do cadastro fala sempre com ela (#2129): %s (vale so com a carteira ligada e a parceria "
          "aprovada)" % ("LIGADA" if sempre else "desligada"))
    print("a conversa com quem e da casa (#2052): %s" % ("LIGADA" if casa_ligada else "desligada"))
    print("o relatorio de produtos ao cliente da carteira (#2147): %s (vale so com a porta do ERP no ar)"
          % ("LIGADO" if relatorio else "desligado"))
    print("o cliente de varias unidades pelo grupo (#2163): %s; linhas da agenda com grupo: %d (vale so com o #2170 "
          "no ar)" % ("LIGADO" if grupo else "desligado", com_grupo))
    return 0


def _parceria_ok(con) -> bool:
    """#2169: com os textos do envio ligados, a parceria e a das ondas; desligados, o arquivo aprovado."""
    return textos_do_envio.alguma_parceria(con) if textos_do_envio.ligada(con) else interesse.parceria()[0]


def _de_onde(con) -> str:
    return "das ondas aprovadas no Marketing" if textos_do_envio.ligada(con) else str(interesse.PARCERIA)


def fatos(cfg, numero: str) -> int:
    """#2169: SO LEITURA. O caso (A/B/C) e o texto que a OlivIA teria para este numero com a chave ligada."""
    from datetime import datetime
    from backend.envio import com_nove
    if not numero.strip():
        print("uso: olivia.py fatos <numero com DDI e DDD>")
        return 2
    agora = datetime.now().astimezone()
    with conexao(cfg) as con:
        d = interesse.do_boletim(con, numero, agora) or interesse.do_cadastro(con, numero, agora)
        t = textos_do_envio.caso(con, com_nove("".join(c for c in numero if c.isdigit())), d)
        chave = textos_do_envio.ligada(con)
    print("numero %s: %s" % (numero, "veio pelo boletim (linha de envio)" if d and d.get("id") is not None
                             else "cliente do cadastro" if d else "fora da carteira (ela nao o atende no modo carteira)"))
    print("caso %s (%s); chave %s" % (t["caso"], {"A": "recebeu", "B": "onda prevista, sem prometer o envio",
                                                  "C": "sem boletim e sem parceria"}[t["caso"]],
                                      "LIGADA" if chave else "desligada: hoje ela le docs/olivia"))
    print("--- parceria ---\n%s" % (t["parceria"] or "(nenhuma)"))
    print("--- boletim ---\n%s" % (t["boletim"] or "(nenhum)"))
    return 0


def _cfg_das_telas():
    """A configuracao do processo das TELAS, que e quem tem o segredo do ERP (o script roda como recepcionista)."""
    antes = os.environ.get("AXIAATENDE_PROCESSO")
    os.environ["AXIAATENDE_PROCESSO"] = "telas"
    try:
        return config.carregar()
    finally:
        if antes is None:
            os.environ.pop("AXIAATENDE_PROCESSO", None)
        else:
            os.environ["AXIAATENDE_PROCESSO"] = antes


if __name__ == "__main__":
    raise SystemExit(main())
