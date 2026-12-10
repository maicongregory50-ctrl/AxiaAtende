"""A LISTA UNICA DAS CHAVES DO ATENDIMENTO (#2436, D2) e o CAMINHO UNICO de gravar uma chave (D6, D9).

Spec e plano: docs/specs/2026-12-06-painel-de-chaves*.md. As chaves moram em `atendimento.ajustes` e sao lidas
a cada uso (`motor._ajuste` e as copias locais dele): mudar vale na hora, sem restart.

TRES REGRAS:

1. **Toda chave que o codigo de `backend\\` le tem uma FICHA aqui** -- de liga/desliga, numero, texto, lista
   ou estado interno. O conferidor (`tests/test_chaves_conferidor.py`) reprova chave lida sem ficha, ficha que
   ninguem le e linha de liga/desliga num banco recem-migrado sem ficha. E a fonte da tela Chaves.
2. **Ligar e desligar passa por `mudar`**, da tela e dos scripts: a mesma conferencia do pre-requisito, a
   mesma gravacao (criando a linha quando a chave valia o padrao do codigo) e a mesma linha no historico
   (`atendimento.chaves_mudancas`, 089), na mesma transacao. Numero, texto e lista continuam gravados pelos
   scripts de cada assunto, por `gravar_valor`, que so acrescenta o historico.
3. **Estado interno nao e configuracao.** Cursor, marca de aviso, data do vigia e copias do ERP tem ficha
   (para o conferidor), mas nao aparecem na tela e continuam gravados pelos modulos donos deles, sem historico.

O padrao (`padrao`) e o que o codigo de leitura devolve quando a linha falta; `nasce_na` e a migracao que cria
a linha. Chave com `nasce_na` e sem linha e banco sem a migracao: `mudar` recusa, como os scripts recusavam.
"""
from __future__ import annotations

import getpass
import json
from dataclasses import dataclass
from typing import Callable

LIGA, NUMERO, TEXTO, LISTA, ESTADO = "liga", "numero", "texto", "lista", "estado"

OLIVIA, ENVIOS, CHAMADOS, RECEPCAO, CAMPO = ("OlivIA", "Envios e material", "Chamados no WhatsApp", "Recepção",
                                             "Campo e clientes")
GRUPOS = (OLIVIA, ENVIOS, CHAMADOS, RECEPCAO, CAMPO)


@dataclass(frozen=True)
class Ficha:
    chave: str
    nome: str                 # em portugues, como a tela mostra
    faz: str                  # uma frase: o que a chave faz quando ligada (ou o que o valor quer dizer)
    grupo: str
    tipo: str
    padrao: object            # o que vale sem linha no banco
    chamado: str
    ao_desligar: str = ""     # a frase da confirmacao ao desligar
    ao_ligar: str = ""        # a frase da confirmacao ao ligar
    requisito: str = ""       # o que precisa estar de pe para ligar (mostrado ao lado do "o que faz")
    nasce_na: str = ""        # a migracao que cria a linha ("" = nasce ausente e vale o padrao)
    liga_so_no_servidor: str = ""   # a conferencia que as telas nao conseguem fazer (o script liga)
    muda_em: str = ""         # a chave tem tela propria (o "Segurar tudo" dos Envios): so leitura aqui
    origem: str = ""          # de onde vieram as frases (manual, codigo)
    edita_na_tela: bool = False   # #2594 (D8): o numero ou a lista que a tela Chaves edita (`editar_na_tela`)


def _f(*a, **k) -> Ficha:
    return Ficha(*a, **k)


FICHAS_LISTA: tuple[Ficha, ...] = (
    # ── OlivIA ─────────────────────────────────────────────────────────────────────────────────────────────
    _f("olivia.atende_carteira", "Atende o cliente da carteira",
       "Quem volta de um boletim conversa com a OlivIA, e não com o menu.", OLIVIA, LIGA, False, "#1754",
       ao_desligar="Quem volta do boletim cai de novo no menu. As conversas em curso terminam no menu.",
       ao_ligar="Quem volta do boletim passa a conversar com a OlivIA, com o texto da parceria aprovado.",
       requisito="Precisa do texto da parceria aprovado.", nasce_na="077",
       origem="manual olivia.md §6; backend/interesse.py"),
    _f("olivia.carteira_sempre", "Cliente do cadastro fala sempre com ela",
       "Todo cliente do cadastro conversa com a OlivIA, mesmo sem ter vindo de um boletim.", OLIVIA, LIGA, False,
       "#2129",
       ao_desligar="Só quem volta de um boletim fala com a OlivIA; os outros clientes voltam ao menu.",
       ao_ligar="Todo cliente do cadastro passa a conversar com a OlivIA.",
       requisito="Precisa de Atende o cliente da carteira ligada e do texto da parceria aprovado.",
       nasce_na="082", origem="backend/interesse.py; scripts/olivia.py"),
    _f("olivia.envia_relatorio", "Envia o relatório de produtos",
       "Ela oferece o relatório das compras ao cliente da carteira e o sistema manda o PDF.", OLIVIA, LIGA, False,
       "#2147",
       ao_desligar="A OlivIA deixa de oferecer o relatório, e os pedidos ainda não enviados expiram.",
       ao_ligar="A OlivIA passa a oferecer o relatório de produtos ao cliente da carteira.",
       requisito="Precisa da porta do ERP no ar.", nasce_na="083",
       origem="backend/relatorio_erp.py; scripts/olivia.py"),
    _f("olivia.reconhece_grupo", "Reconhece o cliente pelo grupo",
       "O número de várias unidades do mesmo grupo é reconhecido pelo grupo, e o relatório cobre só as "
       "unidades dele.", OLIVIA, LIGA, False, "#2163",
       ao_desligar="O número volta a ser reconhecido por uma unidade só.",
       ao_ligar="O número de várias unidades passa a ser reconhecido pelo grupo.",
       requisito="Precisa do grupo na agenda e da porta do relatório no ar.", nasce_na="084",
       origem="backend/interesse.py; scripts/olivia.py"),
    _f("olivia.textos_do_envio", "Lê os textos do envio",
       "Ela lê o texto do boletim e da parceria de cada envio aprovado no Marketing, e não do arquivo fixo.",
       OLIVIA, LIGA, False, "#2169",
       ao_desligar="A OlivIA volta a ler o boletim e a parceria do arquivo fixo (docs/olivia).",
       ao_ligar="A OlivIA passa a ler o boletim e a parceria de cada envio.",
       requisito="Precisa de uma onda aprovada com o texto da parceria.", nasce_na="085",
       origem="backend/textos_do_envio.py; scripts/olivia.py"),
    _f("olivia.conduz_vaga", "Conduz a conversa de vaga",
       "Ela conversa com o candidato e monta a ficha de contato de quem não tem currículo.", OLIVIA, LIGA, False,
       "#1525",
       ao_desligar="A conversa de vaga volta ao fluxo fixo; a ficha que já tinha nome ainda vai à Fran.",
       ao_ligar="A OlivIA passa a conduzir a conversa de vaga.",
       requisito="Precisa dos textos da ficha sem a marca [TEXTO DO DONO].", nasce_na="067",
       origem="manual olivia.md §6"),
    _f("olivia.conduz_venda", "Conduz a conversa de venda",
       "Ela conversa com quem quer comprar: identifica, entende o que procura e encaminha.", OLIVIA, LIGA, False,
       "#1589",
       ao_desligar="Quem quer comprar volta ao menu de sempre. A qualificação, a região distante e a ficha de "
                   "empresa param junto, porque dependem desta.",
       ao_ligar="A OlivIA passa a conduzir a conversa de quem quer comprar.", nasce_na="070",
       origem="backend/olivia.py; scripts/olivia.py"),
    _f("olivia.qualifica_produtor", "Qualifica o produtor rural",
       "No piloto (SC e RS), ela qualifica o produtor e manda a ficha a quem atende a folha do estado.",
       OLIVIA, LIGA, False, "#1660",
       ao_desligar="Volta, na hora, o \"recebe e direciona\"; as fichas já guardadas ficam.",
       ao_ligar="A OlivIA passa a qualificar o produtor do piloto. Confira em Destinos quem recebe a ficha.",
       requisito="Precisa de Conduz a conversa de venda ligada.", nasce_na="072",
       origem="manual olivia.md §6"),
    _f("olivia.sonda_distante", "Região distante só atacado",
       "Norte, Nordeste e Centro-Oeste: pergunta o volume; abaixo de 12 t explica a logística e encerra.",
       OLIVIA, LIGA, True, "#1520",
       ao_desligar="Quem é do Norte, do Nordeste ou do Centro-Oeste recebe o contato como qualquer outro estado.",
       ao_ligar="Quem é de região distante volta a ouvir a pergunta do volume.",
       origem="manual olivia.md §6"),
    _f("olivia.ficha_de_empresa", "Ficha de empresa",
       "Quem fala por uma empresa: a ficha vai a quem atende antes do cartão.", OLIVIA, LIGA, True, "#1520",
       ao_desligar="Quem fala por uma empresa recebe só o cartão, como antes.",
       ao_ligar="A ficha da empresa volta a ir a quem atende antes do cartão.",
       origem="manual olivia.md §6"),
    _f("olivia.filtra_fornecedor", "Filtra quem quer vender",
       "Quem quer vender à Renascer ouve que não há demanda aberta, e a oferta não segue adiante.",
       OLIVIA, LIGA, True, "#1520",
       ao_desligar="Volta o botão de Fornecedores: a oferta segue para quem atende, como antes.",
       ao_ligar="A oferta de quem quer vender volta a não seguir adiante.",
       origem="scripts/olivia.py (filtro-fornecedor)"),
    _f("olivia.ve_fretes", "Vê os fretes liberados",
       "Quando um transportador fala de uma carga nossa, ela confere os fretes que a Logística liberou no ERP.",
       OLIVIA, LIGA, False, "#2128",
       ao_desligar="A OlivIA perde a consulta dos fretes e a cópia do ERP para. Colhe a proposta de frete "
                   "deixa de valer junto.",
       ao_ligar="A OlivIA passa a conferir os fretes liberados no ERP.",
       requisito="Precisa da porta dos fretes no ERP no ar.", nasce_na="087",
       origem="backend/fretes_erp.py; scripts/olivia.py"),
    _f("olivia.proposta_frete", "Colhe a proposta de frete",
       "O transportador manda a proposta pela conversa e ela anota e entrega a quem cuida dos fretes.",
       OLIVIA, LIGA, False, "#2128",
       ao_desligar="Quem procura carga volta ao filtro de fornecedor; as propostas já anotadas ficam.",
       ao_ligar="A OlivIA passa a colher a proposta do transportador (valor, caminhão, quando carrega).",
       requisito="Precisa de Vê os fretes liberados ligada.", nasce_na="088",
       origem="backend/proposta_frete.py; scripts/olivia.py"),
    _f("olivia.atende_logistica", "Atende o contato de logística",
       "O contato marcado como Logística no cadastro do ERP é reconhecido e conversa com a OlivIA pelo frete que há "
       "com ele.", OLIVIA, LIGA, False, "#2520",
       ao_desligar="O contato de logística volta a ser tratado como antes (de fora, ou cliente). As fichas já "
                   "entregues ficam.",
       ao_ligar="Quem o ERP marca como contato de Logística passa a conversar com a OlivIA, que vê os fretes "
                "contratados e em rota daquela transportadora e leva o que ele avisar a quem cuida dos fretes.",
       requisito="Precisa da porta dos fretes em andamento no ERP no ar (#2521).", nasce_na="092",
       origem="manual olivia.md; backend/logistica.py"),
    _f("olivia.logistica_passa_contato", "Passa o contato da outra ponta",
       "No frete contratado ou em rota, ela entrega à transportadora o cartão de quem trata da carga na outra ponta.",
       OLIVIA, LIGA, False, "#2520",
       ao_desligar="Ela deixa de passar o contato da outra ponta; o telefone sai da cópia na próxima volta.",
       ao_ligar="Na próxima volta da cópia o telefone da outra ponta é trazido do ERP, e ela passa o cartão a quem "
                "pedir, só do frete daquela transportadora.",
       requisito="Precisa de Atende o contato de logística ligada.", nasce_na="092",
       origem="manual olivia.md; backend/logistica.py"),
    _f("olivia.atende_cooperante", "Atende o produtor do anúncio de cooperantes",
       "Quem chega pelo anúncio de cooperantes (ou escreve que quer multiplicar semente) conversa com a OlivIA: três "
       "perguntas curtas e a ficha a quem cuida da cooperação.", OLIVIA, LIGA, False, "#2594",
       ao_desligar="Quem chega pelo anúncio volta ao caminho de antes (ouve que não há demanda de fornecedor). As "
                   "fichas já entregues ficam.",
       ao_ligar="Na próxima mensagem, quem vem pelo anúncio de cooperantes (ou fala em multiplicar semente) é atendido "
                "pela OlivIA, que só diz as quatro linhas do anúncio e manda a ficha a quem cuida da cooperação.",
       requisito="Precisa do destino da ficha de cooperante apontando um destino ativo.", nasce_na="098",
       origem="manual olivia.md; backend/multiplicador.py"),
    _f("olivia.cooperante_destino", "Quem recebe a ficha de cooperante",
       "O destino (tela Destinos) que recebe a ficha do produtor cooperante e cujo cartão vai ao produtor.", OLIVIA,
       NUMERO, None, "#2594", nasce_na="098", edita_na_tela=True, origem="backend/multiplicador.py"),
    _f("olivia.cooperante_anuncios", "Números do anúncio de cooperantes",
       "Os números dos anúncios de cooperante na Meta. Quem chega por um deles vai à conversa de cooperante.", OLIVIA,
       LISTA, [], "#2594", nasce_na="098", edita_na_tela=True, origem="backend/multiplicador.py"),
    _f("olivia.confronta_cadastro", "Confronta o cadastro no começo da conversa",
       "A OlivIA confere o número no cadastro antes de responder: trata pelo nome e pela empresa e começa pelo setor "
       "do contato (o financeiro do cliente parte do Financeiro, não da conversa de compra).", OLIVIA, LIGA, False,
       "#2543",
       ao_desligar="Tudo volta a ser como antes: o cliente do cadastro é atendido como comprador e quem está no "
                   "cadastro sem ser cliente é tratado como de fora. O que já foi gravado nas conversas fica.",
       ao_ligar="Na conversa seguinte, quem está no cadastro é tratado pelo nome e pela empresa e começa pelo setor "
                "dele; quem recebe o encaminhamento ganha a ficha de quem é, com a faixa (que nunca é dita à "
                "pessoa) e o \"Cadastro a conferir\" quando a pessoa diz ser outra.",
       origem="spec 2026-12-08-toda-conversa-comeca-confrontando-o-cadastro.md; backend/quem_e.py"),
    _f("olivia.atende_casa", "Atende quem é da casa",
       "A OlivIA conversa com quem é da equipe, sem menu.", OLIVIA, LIGA, False, "#2052",
       ao_desligar="Quem é da casa volta ao menu interno de sempre.",
       ao_ligar="Quem é da casa passa a conversar com a OlivIA, sem menu.",
       requisito="Precisa de Reconhece quem é da casa ligada.", origem="backend/casa.py; scripts/olivia.py"),
    _f("audio.transcrever", "Transcreve áudio",
       "O áudio é transcrito na própria máquina, para o atendimento ler o que foi dito.", OLIVIA, LIGA, False,
       "#1238",
       ao_desligar="Nenhum áudio é mais transcrito; o áudio de fora para junto, porque depende desta.",
       ao_ligar="Os áudios voltam a ser transcritos na máquina.", nasce_na="054",
       origem="manual roteador.md; scripts/audio.py"),
    _f("audio.de_fora", "Áudio de quem é de fora",
       "Quem a OlivIA atende pode mandar áudio: ele é transcrito e ela responde ao que foi dito.", OLIVIA, LIGA,
       False, "#1520",
       ao_desligar="O áudio de quem é de fora volta à linha fixa (\"não consigo ouvir áudio por aqui\").",
       ao_ligar="O áudio de quem é de fora passa a ser transcrito e respondido.",
       requisito="Só vale com Transcreve áudio ligada.", nasce_na="066", origem="manual olivia.md §6"),
    # ── Envios e material ─────────────────────────────────────────────────────────────────────────────────
    _f("material.personalizado", "Material personalizado",
       "O pacote da revenda sai com a primeira arte na mensagem e as demais num toque.", ENVIOS, LIGA, False,
       "#1620",
       ao_desligar="O material da revenda volta a sair pelo convite (Quero receber / Não quero receber).",
       ao_ligar="A revenda passa a receber a primeira arte inteira na mensagem paga.",
       requisito="Precisa do modelo material_personalizado aprovado na Meta.", nasce_na="080",
       liga_so_no_servidor="confere a aprovação do modelo na Meta, e só o recepcionista fala com a Meta: "
                           "scripts\\material.py ligar",
       origem="scripts/material.py"),
    _f("pedido.envio_ao_comprador", "Pedido ao comprador",
       "O pedido de venda que o ERP pede sai ao comprador pelo número da empresa, com o PDF.", ENVIOS, LIGA, False,
       "#1927",
       ao_desligar="Nenhum pedido sai; o que o ERP pediu e ainda não saiu fica parado e expira em 2 dias.",
       ao_ligar="Os pedidos que o ERP pedir passam a sair ao comprador, com o PDF.",
       requisito="Precisa do modelo pedido_de_venda aprovado na Meta e da chave PEDIDO_ENVIA_WHATSAPP no ERP.",
       nasce_na="096", origem="backend/pedido_erp.py"),
    _f("pedido.com_imagem", "Pedido em imagem",
       "O pedido ao comprador sai com a página em imagem, aberta na conversa, e o botão Receber o PDF.", ENVIOS, LIGA,
       False, "#1927",
       ao_desligar="O pedido volta a sair com o PDF no cabeçalho (o cartão do arquivo, modelo pedido_de_venda).",
       ao_ligar="O pedido sai com a imagem da página (modelo pedido_de_venda_imagem); o toque em Receber o PDF "
                "manda o arquivo na hora.",
       requisito="Precisa do modelo pedido_de_venda_imagem aprovado na Meta.",
       nasce_na="097", origem="backend/pedido_erp.py"),
    _f("boletos.receber", "Recebe boleto de fornecedor",
       "O boleto em PDF que chega na conversa vai ao ERP.", ENVIOS, LIGA, False, "#1952",
       ao_desligar="O PDF de quem é de fora volta ao caminho de antes; o que já estava indo ao ERP termina.",
       ao_ligar="O boleto em PDF que chegar passa a ir ao ERP.", origem="scripts/boletos.py"),
    _f("enviadas.guardar_texto", "Guarda o texto do que mandamos",
       "Grava o texto exato de cada mensagem que o atendimento manda.", ENVIOS, LIGA, True, "#1205",
       ao_desligar="A partir do próximo envio, o texto do que mandamos deixa de ser gravado.",
       ao_ligar="O texto de cada mensagem volta a ser gravado.", nasce_na="047",
       origem="backend/texto_enviado.py"),
    _f("resumo.espera_calado", "Resumo espera calado",
       "O resumo ao representante só sai com a janela de 24 h aberta; fora dela, espera na fila.", ENVIOS, LIGA,
       True, "#1271",
       ao_desligar="O resumo volta ao porteiro dos avisos (texto na janela, reabertura fora dela).",
       ao_ligar="O resumo volta a esperar calado a janela aberta.", nasce_na="059",
       origem="backend/envio.py; manual envios.md"),
    _f("envio.segurar", "Segurar tudo",
       "Nenhum convite sai e todo pedido novo de envio nasce suspenso.", ENVIOS, LIGA, False, "#1169",
       nasce_na="058", muda_em="a tela Envios", origem="backend/segurar.py"),
    _f("envio.responsavel_segue_erp", "O responsável do envio segue o ERP",
       "Todo dia, depois de ler o cadastro, o responsável gravado nas mensagens já enviadas passa a ser o de hoje.",
       ENVIOS, LIGA, False, "#1288",
       ao_desligar="As mensagens já enviadas continuam apontando quem era o responsável no dia do envio; a troca "
                   "volta a ser pelo script, no servidor.",
       ao_ligar="Na próxima leitura do cadastro (ao subir e de hora em hora), o botão Falar com meu atendimento e a frase "
                "Quem cuida de você das mensagens já enviadas passam a apontar o responsável de hoje. Você é avisado "
                "do que mudou; acima de 40 linhas num dia, nada muda e você é avisado.",
       origem="backend/responsavel_do_dia.py; manual envios.md §4c"),
    # ── Chamados no WhatsApp ──────────────────────────────────────────────────────────────────────────────
    _f("pendencias.ligado", "Chamado no WhatsApp",
       "A pergunta e a entrega do chamado chegam ao WhatsApp de quem pediu, e a resposta dele volta ao "
       "chamado.", CHAMADOS, LIGA, False, "#1222",
       ao_desligar="Nada mais sai e nenhuma resposta é tomada; o que já esperava fica e sai se religar.",
       ao_ligar="O chamado volta a chegar ao WhatsApp, sem despejar o histórico.", nasce_na="052",
       origem="scripts/chamado_no_whatsapp.py"),
    _f("pendencias.aprovacao.ligado", "Aviso de aprovação",
       "O pedido de aprovação do ERP chega ao WhatsApp de quem aprova.", CHAMADOS, LIGA, False, "#1276",
       ao_desligar="Para de trazer pedidos novos; o aviso que já esperava cai quando o pedido for decidido.",
       ao_ligar="Os pedidos de aprovação voltam a chegar ao WhatsApp.",
       requisito="Só sai com Chamado no WhatsApp ligada.", nasce_na="059",
       origem="scripts/aviso_de_aprovacao.py"),
    _f("pendencias.arquivo_volta", "Volta com arquivo",
       "Quem recebeu a pergunta do chamado pode devolver um arquivo, que vai ao chamado.", CHAMADOS, LIGA, False,
       "#1528",
       ao_desligar="O arquivo segue os caminhos de antes; o que já estava no caminho termina.",
       ao_ligar="O arquivo devolvido volta a ir ao chamado.", nasce_na="068",
       origem="scripts/chamado_no_whatsapp.py"),
    _f("pendencias.anexo_ligado", "Anexo na resposta",
       "O arquivo (PDF ou Word) da resposta do chamado vai junto ao WhatsApp do autor.", CHAMADOS, LIGA, True,
       "#1381",
       ao_desligar="A resposta do chamado sai só com o texto, sem o arquivo.",
       ao_ligar="O arquivo da resposta volta a ir junto.", nasce_na="061", origem="backend/pendencias.py"),
    # ── Recepção ──────────────────────────────────────────────────────────────────────────────────────────
    _f("portao.ligado", "Portão do cliente da carteira",
       "Quem recebeu um envio da carteira não cai no menu geral: vai direto a quem o atende.", RECEPCAO, LIGA,
       True, "#1189",
       ao_desligar="Todos voltam ao menu geral, inclusive o cliente da carteira.",
       ao_ligar="O cliente da carteira volta a ir direto a quem o atende.", nasce_na="040",
       origem="manual recepcao.md"),
    _f("roteador.ligado", "Roteador por contato",
       "Ela escolhe o assunto do texto de quem é da casa pelo contexto do contato.", RECEPCAO, LIGA, False,
       "#1238",
       ao_desligar="A escolha do assunto volta a ser a de antes, com os freios de 03/11; o registro fica.",
       ao_ligar="O roteador volta a escolher o assunto pelo contexto.", nasce_na="054",
       origem="scripts/roteador.py"),
    _f("interno.ligado", "Reconhece quem é da casa",
       "Quem é da equipe ou representante tem o menu próprio da casa.", RECEPCAO, LIGA, True, "#1031",
       ao_desligar="Ninguém mais é reconhecido como da casa: todos recebem o menu do cliente. O modo casa "
                   "da OlivIA para junto.",
       ao_ligar="Quem é da casa volta a ter o menu próprio.", nasce_na="018", origem="backend/internos.py"),
    _f("custos.conferir_meta", "Confere o custo na Meta",
       "Todo dia, o custo calculado das mensagens é conferido com o que a Meta cobrou.", RECEPCAO, LIGA, False,
       "#1223",
       ao_desligar="A tela Custos deixa de conferir com a Meta; o custo calculado continua.",
       ao_ligar="A conferência diária com a Meta volta.", nasce_na="050", origem="backend/custos_meta.py"),
    # ── Campo e clientes ──────────────────────────────────────────────────────────────────────────────────
    _f("campo.ligado", "Canal de campo",
       "A foto ou o vídeo da equipe é classificado na conversa e entra no catálogo do Marketing.", CAMPO, LIGA,
       False, "#970",
       ao_desligar="A foto da equipe volta a ser só gravada, como sempre foi; nada se apaga.",
       ao_ligar="As fotos da equipe voltam a ser classificadas e a entrar no catálogo.", nasce_na="010",
       origem="backend/rotas_telas.py (PUT /ajustes/campo)"),
    _f("campo.lote_pelo_envio", "Lote pelo envio",
       "As fotos do mesmo envio ficam no mesmo lote, pela ordem em que foram mandadas.", CAMPO, LIGA, False,
       "#1099",
       ao_desligar="O lote volta à regra de antes, pela hora de chegada.",
       ao_ligar="O lote volta a ser montado pelo envio.", nasce_na="028", origem="backend/campo.py"),
    _f("clientes.ligado", "Meus clientes",
       "O consultor recebe um cliente por vez no WhatsApp e conta como foi.", CAMPO, LIGA, False, "#1090",
       ao_desligar="Meus clientes sai do menu da casa; os registros já feitos ficam.",
       ao_ligar="Meus clientes volta ao menu da casa.", nasce_na="032", origem="backend/clientes_do_dia.py"),
    _f("cooperante.resposta_padrao", "Resposta ao cooperante",
       "O cooperante que responde a um aviso automático do contrato recebe a resposta padrão.", CAMPO, LIGA,
       False, "#1664",
       ao_desligar="O cooperante que responder a um aviso cai no atendimento de sempre.",
       ao_ligar="O cooperante passa a receber a resposta padrão.",
       requisito="Precisa do contato apontando um destino da tela Destinos.", nasce_na="073",
       origem="scripts/cooperante.py"),

    # ── números (só leitura nesta tela) ───────────────────────────────────────────────────────────────────
    _f("olivia.espera_rajada_s", "Espera da rajada", "Segundos que o texto digitado espera antes da resposta.",
       OLIVIA, NUMERO, 5, "#1929"),
    _f("olivia.vaga_toque_h", "Toque ao candidato", "Horas depois da última mensagem para o toque único.",
       OLIVIA, NUMERO, 2, "#1525", nasce_na="067"),
    _f("olivia.ficha_parcial_h", "Ficha parcial", "Horas depois do toque para mandar a ficha parcial.",
       OLIVIA, NUMERO, 4, "#1525", nasce_na="067"),
    _f("olivia.toque_hora_de", "Toque: a partir de", "Hora mais cedo do toque ao candidato.", OLIVIA, NUMERO, 18,
       "#1525"),
    _f("olivia.toque_hora_ideal", "Toque: hora ideal", "Hora ideal do toque ao candidato.", OLIVIA, NUMERO, 20,
       "#1525"),
    _f("olivia.toque_hora_ate", "Toque: até", "Hora mais tarde do toque ao candidato.", OLIVIA, NUMERO, 21,
       "#1525"),
    _f("audio.de_fora_por_dia", "Áudios de fora por dia", "Teto de áudios transcritos por número em 24 h.",
       OLIVIA, NUMERO, 6, "#1520", nasce_na="066"),
    _f("audio.maximo_s", "Áudio: duração máxima", "Segundos acima dos quais o áudio não é transcrito.", OLIVIA,
       NUMERO, 180, "#1238", nasce_na="054"),
    _f("cooperante.dias", "Prazo do cooperante", "Dias depois do aviso em que a resposta padrão vale.", CAMPO,
       NUMERO, 7, "#1664", nasce_na="073"),
    _f("pendencias.juntar_minutos", "Junção do chamado", "Minutos sem mensagem nova antes de mandar o que está "
       "na fila.", CHAMADOS, NUMERO, 10, "#1222", nasce_na="052"),
    _f("pendencias.rajada_minutos", "Rajada de arquivos", "Minutos em que os arquivos devolvidos são juntados.",
       CHAMADOS, NUMERO, 5, "#1528", nasce_na="068"),
    _f("pendencias.rajada_teto", "Teto da rajada", "Arquivos por rajada antes de fechar o lote.", CHAMADOS,
       NUMERO, 10, "#1528", nasce_na="068"),
    _f("pendencias.arquivo_dia_teto", "Arquivos por dia", "Teto de arquivos devolvidos por número no dia.",
       CHAMADOS, NUMERO, 20, "#1528", nasce_na="068"),
    _f("roteador.carencia_minutos", "Carência do roteador", "Minutos antes de o chamado do roteador valer.",
       RECEPCAO, NUMERO, 3, "#1238", nasce_na="054"),
    _f("pergunta_horas", "Pergunta do atendimento", "Horas depois do link para perguntar se foi atendido.",
       RECEPCAO, NUMERO, 4.5, "#950", nasce_na="002"),
    _f("avisado_no_nao", "Avisado no \"não\"", "Destino avisado quando o cliente diz que não foi atendido.",
       RECEPCAO, NUMERO, None, "#950", nasce_na="002"),
    _f("status_do_dia_para", "Status do dia vai a", "Destino que recebe o status do dia.", RECEPCAO, NUMERO, None,
       "#1207", nasce_na="048"),
    _f("cooperante.destino", "Contato do cooperante", "Destino que atende o cooperante.", CAMPO, NUMERO, None,
       "#1664", nasce_na="073"),
    _f("logistica.envia_banner", "Manda o banner do frete liberado",
       "Quando a Logística libera um frete no ERP, a arte da carga chega ao WhatsApp do destino Logística.",
       RECEPCAO, LIGA, False, "#2445",
       ao_desligar="Nenhum banner sai mais; os pedidos que estavam esperando ficam. O botão Banner do ERP continua.",
       ao_ligar="A arte de cada carga liberada passa a ir ao WhatsApp da Logística (só com a janela de 24 h aberta).",
       requisito="Precisa da porta do banner no ERP no ar (BANNER_FRETE_ENVIO_LIGADO).", nasce_na="090",
       origem="backend/logistica_erp.py (volta_dos_banners, mandar_banners)"),
    _f("logistica.destino", "Destino da logística", "Destino que recebe o pedido de CT-e.", RECEPCAO, NUMERO, None,
       "#1128"),
    # ── listas e objetos ──────────────────────────────────────────────────────────────────────────────────
    _f("olivia.qualifica_estados", "Estados do piloto", "Estados em que ela qualifica o produtor.", OLIVIA, LISTA,
       ["SC", "RS"], "#1660", nasce_na="072"),
    _f("olivia.culturas_da_linha", "Culturas da linha", "As culturas que ela anota como interesse.", OLIVIA, LISTA,
       [], "#1754", nasce_na="078"),
    _f("auditoria_estoque_para", "Auditoria de estoque vai a", "Destinos do aviso da auditoria de estoque.",
       RECEPCAO, LISTA, [], "#350", nasce_na="049"),
    _f("integracoes_para", "Integração recusada vai a", "Destinos do aviso de integração recusada.", RECEPCAO,
       LISTA, [], "#1337", nasce_na="060"),
    _f("painel_para", "Painel vai a", "Destinos do aviso do painel.", RECEPCAO, LISTA, [], "#1434", nasce_na="063"),
    _f("horario", "Horário de atendimento", "Dias e faixas de horário do atendimento (tela Destinos).", RECEPCAO,
       LISTA, {}, "#950", nasce_na="002"),
    _f("pergunta_janela", "Janela da pergunta", "Dias e faixas em que a pergunta do atendimento sai.", RECEPCAO,
       LISTA, {}, "#950", nasce_na="007"),
    # ── textos ────────────────────────────────────────────────────────────────────────────────────────────
    _f("boas_vindas", "Boas-vindas", "A frase de boas-vindas do menu.", RECEPCAO, TEXTO, "", "#950", nasce_na="002"),
    _f("encerrar", "Encerramento", "A frase de quando a conversa se encerra.", RECEPCAO, TEXTO, "Obrigado.",
       "#950", nasce_na="002"),
    _f("fora_do_horario", "Fora do horário", "A frase de fora do horário de atendimento.", RECEPCAO, TEXTO, "",
       "#950", nasce_na="002"),
    _f("link", "Link de quem atende", "A frase que leva o link do WhatsApp de quem atende.", RECEPCAO, TEXTO,
       "{nome}: {link}", "#950", nasce_na="002"),
    _f("link_cartao", "Cartão de quem atende", "A frase que vai antes do cartão de contato.", RECEPCAO, TEXTO,
       "Para falar com {nome}, toque em Conversar no contato abaixo.", "#950"),
    _f("link_formato", "Formato do link", "\"cartao\" manda o cartão de contato; outro valor, o link.", RECEPCAO,
       TEXTO, "cartao", "#950"),
    _f("nao_recebeu", "Não recebeu", "A frase a quem diz que não foi atendido.", RECEPCAO, TEXTO, "", "#950", nasce_na="002"),
    _f("pergunta_recebeu", "Pergunta do atendimento", "A pergunta \"recebeu o atendimento?\".", RECEPCAO, TEXTO,
       "Recebeu o atendimento?", "#950", nasce_na="002"),
    _f("agradecimento", "Agradecimento", "A frase a quem agradece.", RECEPCAO, TEXTO, "", "#950"),
    _f("retomada", "Retomada", "A frase que confirma o assunto entendido da conversa.", RECEPCAO, TEXTO, "",
       "#989", nasce_na="016"),
    _f("cooperante.texto", "Texto ao cooperante", "A resposta padrão ao cooperante.", CAMPO, TEXTO, "", "#1664",
       nasce_na="073"),
    _f("olivia.texto_logistica", "Texto da logística", "A explicação da logística à região distante.", OLIVIA,
       TEXTO, "", "#1520"),
    # ── estado interno (fora da tela) ─────────────────────────────────────────────────────────────────────
    _f("olivia.vigia_dia", "Vigia da OlivIA", "O último dia em que o vigia rodou.", OLIVIA, ESTADO, None, "#1520"),
    _f("fretes.copiado_em", "Cópia dos fretes", "Quando a cópia dos fretes do ERP rodou.", OLIVIA, ESTADO, None,
       "#2128"),
    _f("pendencias.cursor", "Cursor do chamado", "Até onde o diário do ERP já foi lido.", CHAMADOS, ESTADO, None,
       "#1222"),
    _f("pendencias.antivirus_fora_desde", "Antivírus fora desde", "Marca do aviso de antivírus fora.", CHAMADOS,
       ESTADO, None, "#1528"),
    _f("pendencias.antivirus_aviso_em", "Aviso do antivírus", "Marca do último aviso de antivírus fora.",
       CHAMADOS, ESTADO, None, "#1528"),
    _f("pendencias.arquivo_desligada_aviso_em", "Aviso da volta desligada", "Marca do aviso diário.", CHAMADOS,
       ESTADO, None, "#1528"),
    _f("campo.produtos", "Produtos do campo", "A lista de produtos que o canal de campo usa (vem do ERP).", CAMPO,
       ESTADO, [], "#970"),
    _f("campo.bastidores", "Bastidores do campo", "A lista de bastidores que o canal de campo usa.", CAMPO, ESTADO,
       [], "#970"),
)

FICHAS: dict[str, Ficha] = {f.chave: f for f in FICHAS_LISTA}


#: As chaves de ambiente dos servicos (D7): so mudam no servidor, com arquivo e restart. A tela le o estado do
#: `/saude` do recepcionista, pelo campo indicado; nunca o arquivo.
AMBIENTE = (
    {"chave": "OLIVIA_FALA", "nome": "A voz da OlivIA", "saude": "olivia", "chamado": "#1520",
     "faz": "Desligada, tudo volta ao menu, na hora. É a chave de emergência: só no servidor."},
    {"chave": "AXIAATENDE_PORTEIRO", "nome": "O porteiro dos avisos", "saude": "porteiro", "chamado": "#1188",
     "faz": "O aviso interno sai como texto a quem falou nas últimas 24 h; os outros esperam o toque em Ver."},
    {"chave": "TERMO_REPROVACAO_ATIVO", "nome": "O termo de reprovação", "saude": "termo_reprovacao",
     "chamado": "#1542", "faz": "O termo de reprovação do lote vai pelo WhatsApp aos pedidos que vêm do ERP."},
)


# ── os pre-requisitos para LIGAR: a mesma conferencia que os scripts faziam, com a mesma frase ──────────────
# Cada um recebe (con, cfg, http) e devolve "" (pode ligar) ou o motivo da recusa. `cfg` e a configuracao que
# fala com o ERP (o processo das telas); pode vir como funcao, chamada so quando a conferencia precisa dela.

def _cfg(cfg):
    return cfg() if callable(cfg) else cfg


def parceria_ok(con) -> bool:
    from . import interesse, textos_do_envio
    return textos_do_envio.alguma_parceria(con) if textos_do_envio.ligada(con) else interesse.parceria()[0]


def de_onde(con) -> str:
    from . import interesse, textos_do_envio
    return "das ondas aprovadas no Marketing" if textos_do_envio.ligada(con) else str(interesse.PARCERIA)


def _req_vaga(con, cfg, http) -> str:
    falta = [r["chave"] for r in con.execute("""SELECT chave FROM atendimento.respostas_da_vaga
                                                 WHERE ativo AND position(%s in texto) > 0 ORDER BY ordem, chave""",
                                             (MARCA_DO_DONO,)).fetchall()]
    return "ainda ha texto provisorio %s em: %s" % (MARCA_DO_DONO, ", ".join(falta)) if falta else ""


def _req_qualifica(con, cfg, http) -> str:
    from . import olivia
    if not olivia.conduz_venda(con):
        return ("a conversa de quem quer comprar (%s) esta desligada; ligue-a antes (ligar-venda)"
                % olivia.AJUSTE_VENDA)
    return ""


def _req_carteira(con, cfg, http) -> str:
    return "" if parceria_ok(con) else "o texto da parceria (%s) ainda nao esta APROVADO" % de_onde(con)


def _req_carteira_sempre(con, cfg, http) -> str:
    from . import interesse
    if not interesse.ligado(con):
        return ("a carteira no boletim (%s) esta desligada; ligue-a antes (ligar-carteira)" % interesse.AJUSTE)
    return _req_carteira(con, cfg, http)


def _req_fretes(con, cfg, http) -> str:
    from . import erp
    motivo = erp.conferir_fretes(_cfg(cfg))
    return "a porta dos fretes liberados no ERP nao respondeu: %s" % motivo if motivo else ""


def _req_proposta(con, cfg, http) -> str:
    from . import fretes_erp
    return "" if fretes_erp.ligado(con) else "ligue antes os fretes liberados (ligar-fretes)"


def _req_logistica(con, cfg, http) -> str:
    from . import erp
    motivo = erp.conferir_andamento(_cfg(cfg))
    return "a porta dos fretes em andamento no ERP nao respondeu: %s" % motivo if motivo else ""


def _req_passa_contato(con, cfg, http) -> str:
    from . import logistica
    return "" if logistica.ligado(con) else "ligue antes Atende o contato de logística"


def _req_atende_cooperante(con, cfg, http) -> str:
    from . import multiplicador
    if multiplicador.destino(con) is None:
        return ("o destino da ficha de cooperante (%s) nao aponta um destino ativo com WhatsApp; escolha-o na tela "
                "Chaves" % multiplicador.AJUSTE_DESTINO)
    return ""


def _req_banner(con, cfg, http) -> str:
    from . import erp
    motivo = erp.conferir_banner(_cfg(cfg))
    return "a porta do banner do frete no ERP nao respondeu: %s" % motivo if motivo else ""


def _req_relatorio(con, cfg, http) -> str:
    from . import erp
    motivo = erp.conferir_relatorio(_cfg(cfg))
    return "a porta do relatorio no ERP nao respondeu: %s" % motivo if motivo else ""


def _req_grupo(con, cfg, http) -> str:
    if not con.execute("SELECT count(*) AS n FROM atendimento.agenda WHERE grupo <> ''").fetchone()["n"]:
        return ("a agenda ainda nao traz o grupo (o ERP sem o #2170, ou a agenda nao foi relida "
                "depois dele)")
    return _req_relatorio(con, cfg, http)


def _req_textos(con, cfg, http) -> str:
    from . import textos_do_envio
    if not textos_do_envio.alguma_parceria(con):
        return ("nenhuma onda aprovada tem o texto da parceria ainda (aprove uma onda na Agenda, ou "
                "rode o congelar_textos_olivia do Marketing)")
    return ""


def _req_casa(con, cfg, http) -> str:
    from . import internos
    return "" if internos.ligado(con) else "interno.ligado esta desligada; sem ela ninguem e reconhecido como da casa"


def _req_cooperante(con, cfg, http) -> str:
    from . import cooperante
    if cooperante.destino(con) is None:
        return "o ajuste %s nao aponta um destino da tela Destinos." % cooperante.AJUSTE_DESTINO
    return ""


def situacao_na_meta(cfg, http=None) -> str:
    """A situacao do `material_personalizado` na Meta (APPROVED, PENDING, REJECTED...), ou "AUSENTE".
    Levanta RuntimeError quando nao da para perguntar (so o recepcionista tem o token da Meta)."""
    from . import envio, modelos_meta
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


def _req_material(con, cfg, http) -> str:
    from . import envio
    try:
        st = situacao_na_meta(_cfg(cfg), http)
    except RuntimeError as falha:
        return "nao consegui perguntar a Meta se o %s esta aprovado (%s)." % (envio.PERSONALIZADO, falha)
    if st != "APPROVED":
        return "o %s esta %s na Meta; so liga com ele APPROVED." % (envio.PERSONALIZADO, st)
    return ""


MARCA_DO_DONO = "[TEXTO DO DONO]"

REQUISITOS: dict[str, Callable] = {
    "olivia.conduz_vaga": _req_vaga,
    "olivia.qualifica_produtor": _req_qualifica,
    "olivia.atende_carteira": _req_carteira,
    "olivia.carteira_sempre": _req_carteira_sempre,
    "olivia.ve_fretes": _req_fretes,
    "olivia.proposta_frete": _req_proposta,
    "olivia.envia_relatorio": _req_relatorio,
    "logistica.envia_banner": _req_banner,
    "olivia.reconhece_grupo": _req_grupo,
    "olivia.textos_do_envio": _req_textos,
    "olivia.atende_casa": _req_casa,
    "olivia.atende_logistica": _req_logistica,
    "olivia.logistica_passa_contato": _req_passa_contato,
    "olivia.atende_cooperante": _req_atende_cooperante,
    "cooperante.resposta_padrao": _req_cooperante,
    "material.personalizado": _req_material,
}


# ── leitura ───────────────────────────────────────────────────────────────────────────────────────────────

def ficha(chave: str) -> Ficha | None:
    return FICHAS.get(chave)


def ligada(f: Ficha, valor) -> bool:
    """O valor em vigor de uma chave de liga/desliga, como o codigo de leitura dela o entende."""
    if f.chave == "envio.segurar":
        v = valor if isinstance(valor, dict) else {"ligado": bool(valor)}
        return bool(v.get("ligado"))
    if valor is None:
        return bool(f.padrao)
    return (valor is not False) if f.padrao else (valor is True)


def estado(con) -> list[dict]:
    """Cada ficha com o valor em vigor: `valor` (o do banco, ou o padrao), `padrao` (True quando nao ha linha),
    `atualizado_em` e a ultima mudanca registrada (quem, por, em), quando ha."""
    linhas = {r["chave"]: r for r in con.execute("SELECT chave, valor, atualizado_em FROM atendimento.ajustes")}
    ultimas = {r["chave"]: r for r in con.execute(
        """SELECT DISTINCT ON (chave) chave, quem, por, em FROM atendimento.chaves_mudancas
            ORDER BY chave, em DESC, id DESC""")}
    saida = []
    for f in FICHAS_LISTA:
        r = linhas.get(f.chave)
        u = ultimas.get(f.chave)
        item = {"ficha": f, "padrao": r is None, "valor": f.padrao if r is None else r["valor"],
                "atualizado_em": r["atualizado_em"] if r else None,
                "ultima": dict(u) if u else None}
        if f.tipo == LIGA:
            item["ligada"] = ligada(f, None if r is None else r["valor"])
        saida.append(item)
    return saida


# ── o caminho unico de gravar ─────────────────────────────────────────────────────────────────────────────

POR = ("tela", "script")


def quem_no_servidor() -> str:
    """Quem roda o script, para o historico (a conta do Windows; o script nao tem login)."""
    try:
        return getpass.getuser()
    except Exception:  # noqa: BLE001
        return ""


def _historico(con, chave: str, antes, depois, quem: str, por: str) -> None:
    con.execute("""INSERT INTO atendimento.chaves_mudancas (chave, antes, depois, quem, por)
                   VALUES (%s, %s::jsonb, %s::jsonb, %s, %s)""",
                (chave, None if antes is None else json.dumps(antes), json.dumps(depois), quem or "", por))


def mudar(con, chave: str, ligar: bool, quem: str, por: str, cfg=None, http=None) -> str:
    """Liga ou desliga uma chave de liga/desliga da lista. Devolve "" (gravou) ou o motivo da recusa, e
    numa recusa NADA e gravado. Grava o valor e a linha do historico na transacao de `con`.

    `cfg` (a configuracao que fala com o ERP, ou uma funcao que a devolve) e `http` so sao usados pelos
    pre-requisitos que precisam deles."""
    if por not in POR:
        raise ValueError("por: tela ou script")
    f = FICHAS.get(chave)
    if f is None:
        return "a chave %s nao esta na lista das chaves do atendimento" % chave
    if f.tipo != LIGA:
        return "a chave %s nao e de liga/desliga; nao muda por aqui" % chave
    if f.muda_em:
        return "a chave %s muda em %s" % (chave, f.muda_em)
    if por == "tela" and ligar and f.liga_so_no_servidor:
        return "ligar no servidor: %s" % f.liga_so_no_servidor
    r = con.execute("SELECT valor FROM atendimento.ajustes WHERE chave = %s FOR UPDATE", (chave,)).fetchone()
    if r is None and f.nasce_na:
        return "o ajuste %s nao existe neste banco (a migracao %s nao foi aplicada?)" % (chave, f.nasce_na)
    if ligar and chave in REQUISITOS:
        motivo = REQUISITOS[chave](con, cfg, http)
        if motivo:
            return motivo
    antes = None if r is None else r["valor"]
    con.execute("""INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, %s::jsonb)
                   ON CONFLICT (chave) DO UPDATE SET valor = excluded.valor, atualizado_em = now()""",
                (chave, "true" if ligar else "false"))
    if antes is not bool(ligar):
        _historico(con, chave, antes, bool(ligar), quem, por)
    return ""


def editar_na_tela(con, chave: str, valor, quem: str) -> str:
    """#2594 (D8): o numero ou a lista que a tela Chaves edita -- so as fichas com `edita_na_tela`. Devolve "" (gravou,
    com historico) ou o motivo da recusa, e numa recusa NADA e gravado.

    - `olivia.cooperante_anuncios`: lista de numeros de anuncio da Meta (so digitos, sem repetir); o numero que ja e de
      uma vaga aberta e recusado com o nome dela (a vaga venceria, e o anuncio nao chegaria ao cooperante).
    - `olivia.cooperante_destino`: o id de um destino ativo com WhatsApp."""
    f = FICHAS.get(chave)
    if f is None or not f.edita_na_tela:
        return "a chave %s nao se edita pela tela" % chave
    if f.tipo == LISTA:
        if not isinstance(valor, list):
            return "mande a lista de números"
        limpos = []
        for v in valor:
            n = "".join(str(v).split())
            if not n.isdigit():
                return "o número do anúncio tem só dígitos: %r não serve" % str(v)[:40]
            if n not in limpos:
                limpos.append(n)
        for n in limpos:
            vg = con.execute("""SELECT titulo FROM atendimento.vagas WHERE aberta AND %s = ANY(anuncio_ids)
                                 LIMIT 1""", (n,)).fetchone()
            if vg is not None:
                return "o anúncio %s é da vaga aberta \"%s\"" % (n, vg["titulo"])
        valor = limpos
    elif f.tipo == NUMERO:
        if not isinstance(valor, int) or isinstance(valor, bool):
            return "escolha um destino"
        if not con.execute("SELECT 1 FROM atendimento.destinos WHERE id = %s AND ativo AND whatsapp <> ''",
                           (valor,)).fetchone():
            return "o destino %s não existe, não está ativo ou não tem WhatsApp" % valor
    else:
        return "a chave %s nao se edita pela tela" % chave
    gravar_valor(con, chave, valor, quem, por="tela")
    return ""


def gravar_valor(con, chave: str, valor, quem: str, por: str = "script", criar: bool = True) -> bool:
    """Grava um numero, texto ou lista (os scripts de cada assunto; a tela nao edita estes) e acrescenta a
    linha do historico. `criar=False` so troca linha que existe. Devolve False quando nao gravou."""
    f = FICHAS.get(chave)
    if f is None or f.tipo in (LIGA, ESTADO):
        raise ValueError("gravar_valor e para numero, texto ou lista da lista; %s nao e" % chave)
    r = con.execute("SELECT valor FROM atendimento.ajustes WHERE chave = %s FOR UPDATE", (chave,)).fetchone()
    if r is None and not criar:
        return False
    con.execute("""INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, %s::jsonb)
                   ON CONFLICT (chave) DO UPDATE SET valor = excluded.valor, atualizado_em = now()""",
                (chave, json.dumps(valor, ensure_ascii=False)))
    antes = None if r is None else r["valor"]
    if antes != valor:
        _historico(con, chave, antes, valor, quem, por)
    return True
