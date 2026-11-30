# A OlivIA conversa com quem é da casa, e o arquivo de interno é identificado por código
**Data:** 2026-11-30
**Chamado:** #2052
**Status:** APROVADO

## Contexto

Pedido do dono em 30/11/2026, lendo o #1952: *"equipe que recebe boleto via e-mail ou ainda recebe no
whats do setor, enviar o boleto pela OlivIA para ir ao sistema"*, e em seguida: *"OlivIA fica mais esperta
para atender público interno, penso que podemos eliminar os menus, somente conversa com a OlivIA para
definir o que se trata, PDF legível por máquina OlivIA pode identificar antes já vai saber o que se trata"*.

O que existe hoje (lido em `C:\AxiaAtende\backend` em 30/11/2026):

- **A OlivIA que conversa não atende quem é da casa.** `olivia.e_de_fora` (`olivia.py:443-450`) devolve
  falso para interno e para consultor; é decisão do #1520. O interno só encontra classificadores curtos
  (Haiku, sem ferramenta): `ia.rotear`, `ia.classificar`, `ia.escolher_pendencia`, `ia.ler_campo`,
  `ia.ler_visita`.
- **A entrada do interno são três peças:** o menu da casa (`raiz_interna`, migração 018, #1031: Foto do
  campo, Menu do cliente e, para o piloto, Meus clientes), aberto por "menu", "oi", "bom dia"
  (`internos.py:36-41`); o roteador (#1238), que escolhe entre os assuntos abertos da pessoa e, na dúvida,
  pergunta por botões (`roteador.py`); e o pega-tudo `campo.texto_de_interno`, que guarda o texto solto
  como a frase da próxima foto e responde *"Anotado. Se for para falar com alguém da empresa, me escreva
  menu."* (`campo.py:833-853`).
- **Todo documento de interno que não cita chamado é tratado como logo de cliente** (`logos.receber`,
  `logos.py:128-182`, #1036): *"Recebi a logo. De qual cliente ela é?"*. Inclui boleto.
- **O boleto recebido (#1952) recusa interno na primeira linha** (`boletos.py:99-101`), e a spec dele põe
  isso em "Fora" (`C:\AxiaGestao\docs\specs\2026-11-27-boleto-recebido-pelo-whatsapp.md:237-238`).
- **Os botões de dentro dos fluxos** (Ficou bom, É sobre o Chamado N?, Confere / Corrigir do Meus
  clientes, lista de bastidor da foto, lista de cliente da logo) são de cada fluxo e não mudam aqui.

Decisões anteriores que esta spec reabre: #1031 (menu próprio da casa), #1036 (documento de interno é
logo), #1238 (a dúvida do roteador vira botões), #1520 (a OlivIA não atende interno) e o "Fora" do #1952
(boleto encaminhado pela equipe). O que continua valendo de todas: nenhuma IA abre arquivo que chega pelo
WhatsApp (regra 6 do #1528), e ninguém abre chamado pelo WhatsApp.

## Os fios que encostam

**Quem mais escreve o que a mudança escreve**

- `atendimento.boletos_transito` (migração 079): escrita por `boletos.tratar` (recepcionista), `boletos.levar`
  (telas) e `boletos.mandar` (recepcionista). Passa a receber linhas de interno, com a marca de que é da
  casa. Quem lê para decidir: `boletos.tratar` (os tetos da D8 do #1952 contam linhas das últimas 24 h por
  número e no total) e `boletos.mandar`.
- `axia.boletos_recebidos` (ERP, fase 695): escrita por `boletos_recebidos_service` a partir de duas
  portas, `POST /boletos-recebidos/whatsapp` (agente `ATENDIMENTO`, `BREC.WPP`) e o botão da tela
  (`CPAG.W`). Quem lê para decidir: o casamento com o título (D4 do #1952, refeito a cada 30 minutos) e a
  régua da autonomia (D5), que conta sugestões confirmadas e corrigidas. `sinal_telefone` ganha um valor.
- `atendimento.roteador` (o registro de decisão do #1238): escrito só pelo roteador. O encaminhamento que
  a OlivIA fizer passa pela mesma função e grava a mesma linha; é por ela que `roteador.desfazer` desfaz.
- `atendimento.logos_de_cliente`: escrita por `logos.receber` e `logos.responder`; o AxiaMarketing a puxa
  (`puxada_em`). Deixa de receber o documento que não é logo.
- `atendimento.conversas` e `atendimento.enviadas`: toda fala dela é registrada com resumo `olivia:`,
  como hoje. Quem lê para decidir: o vigia das 23:40 (`olivia.fechar_dia`), que marca `bem` ou `sem_saida`.
- A frase da próxima foto (estado do canal de campo): escrita por `campo.texto_de_interno`. Passa a ser
  escrita pela mesma função, chamada pela ferramenta.

**Quem volta depois**

- `boletos.mandar`, a cada minuto: diz a confirmação, a recusa ou o vencimento, e devolve à corrente o que
  não é boleto, por evento sintético com o mesmo wamid (D7 do #1952).
- `boletos.levar`, nas telas: leva ao ERP, com os prazos do #1528 (1 h sem antivírus, 24 h com o ERP fora).
- O casamento do ERP, a cada 30 minutos.
- `roteador.desfazer` (correção escrita em até 10 minutos) e a carência de `roteador.carencia_minutos`
  antes de as telas levarem um texto ao chamado.
- O vigia das 23:40 e o resumo ao dono.
- O AxiaMarketing puxando as logos.

## O universo medido

Medição: `C:\SuporteAxia\docs\medicoes\2026-11-30-2052-olivia-para-quem-e-da-casa.py` (saída ao lado),
só leitura, papel `axiaatende_ro`, em 30/11/2026.

| Pressuposto | Medido |
|---|---|
| Quem é da casa | 8 números com papel equipe e 13 com papel representante na agenda, mais 6 destinos ativos (sem tirar repetidos) |
| Quem de fato escreve | 5 pessoas em novembro |
| Volume de texto | 94 textos em novembro: 20 são pedido de menu, 19 citam uma mensagem |
| O menu da casa é usado | 5 toques `menu:` em novembro, de 2 pessoas |
| Os botões do roteador são usados | 2 toques `rot:` em novembro |
| Os botões de dentro dos fluxos são usados | 117 toques (53 `cli:`, de uma pessoa; 27 `pend:`; 14 `reabrir:`; 11 `vaga:`; 10 `campo:`) |
| Documento de interno é logo | 14 documentos desde 09/10: 6 são logo pelo nome; os outros são uma rescisão, uma ficha de frete, um PDF de imagem, um `.docx`, três `.xlsx` e um `.jpeg`. 10 dos 14 citavam uma mensagem |
| A logo gravada é logo | 7 linhas em `logos_de_cliente`; 3 tiveram o cliente informado |
| Chega boleto pela equipe | nenhum dos 14 documentos é boleto pelo nome. O caminho não existe, então a demanda não está medida |
| Chaves em produção | `interno.ligado`, `campo.ligado`, `roteador.ligado`, `pendencias.ligado`, `pendencias.arquivo_volta`, `clientes.ligado`, `audio.transcrever` ligadas; `boletos.receber` ausente (desligada) |
| Quanto modelo isto acrescenta | em novembro a OlivIA fez 277 chamadas de conversa (Sonnet, 12.632 tokens de entrada e 117 de saída em média) e o roteador 116 (Haiku, 1.637 e 41). O teto do modo casa é uma chamada de conversa por texto de interno que hoje cai no menu, no "Anotado" ou na dúvida: no máximo os 94 textos do mês, menos os 19 citados. O preço por token não está no banco; a tela Custos soma depois de ligado |

Não medido: quantos boletos, guias e folhas chegam à equipe por e-mail ou no WhatsApp do setor.

## Conformidade com o Manual legal

não se aplica: a etapa não muda imposto, código fiscal, texto legal nem régua. O boleto que entra pela
equipe passa pela mesma leitura e pelas mesmas travas do #1952, e nada é pago pelo sistema.

## Conformidade com a casa

- **R7 (agentes de IA) — muda.** Trecho lido: *"Esta responsabilidade é sobre governança: quem existe, o
  que pode, quem desliga, quem é avisado"*, e *"cada uso de IA de `design\agentes.json` diz o provedor e a
  classe mais alta que manda"*. A `politica-uso-ia.md` lista uma a uma as conversas que a OlivIA pode ter
  (de fora, vaga, venda, produtor, carteira); **"conversar com quem é da casa" entra como linha nova**, e o
  uso entra em `design\agentes.json` com provedor Anthropic (API comercial) e classe 3 (dado de
  colaborador: o primeiro nome, o que ele escreve e os rótulos dos assuntos abertos dele). É passo do
  plano. O cartão de desligamento da OlivIA ganha a chave nova.
- **R7, a linha do #1528 — conforme.** Trecho lido: *"A OlivIA, o FIO, o PLANEJADOR e o EXECUTOR não o
  abrem, e nenhum deles tem ferramenta que o alcance"*. O modo casa não tem `ler_arquivo_recebido`; o
  arquivo é lido por código no ERP, e ao modelo vai só o nome do arquivo e "o código não reconheceu".
- **R7, a linha do #1952 — muda.** Ela diz *"o PDF de quem não é da casa"*; passa a dizer que o de quem é
  da casa também vai, com a chave do modo casa ligada. Passo do plano.
- **R3 (segredo) — conforme.** Nenhum segredo novo nem leitor novo: a mesma chave da API do
  `.env.recepcionista` e o mesmo agente `ATENDIMENTO`, com a `BREC.WPP` que já tem.
- **R4 e R1 (serviço, porta, rede) — conforme.** Nenhum serviço, porta ou tarefa nova; a rota do ERP é a
  que o #1952 criou.
- **R2 (dado novo) — conforme.** Nenhuma tabela nova. As colunas novas ficam em tabelas que o backup do
  AxiaAtende e o do ERP já cobrem.
- **`PROJETO.md` do AxiaAtende — muda:** a linha do *Exijo* do boleto recebido diz "o PDF de quem é de
  fora". **`PROJETO.md` do AxiaGestão:** conferir no plano se o *Ofereço* descreve a rota do boleto por
  quem manda.

## Decisão

Caminho B, o modo casa da OlivIA. As decisões do dono, em 30/11/2026:

- **D1. A OlivIA é a entrada única de quem é da casa**, para texto e para arquivo (resposta "C" à
  primeira pergunta).
- **D2. Sai só a entrada.** Somem o menu da casa, o "Anotado" e os botões da dúvida do roteador. Os
  botões de dentro dos fluxos ficam: é o toque que grava o ato sem interpretação.
- **D3. Ela só encaminha.** Não lê o ERP, não tira dúvida de uso do sistema e não abre chamado. Fora do
  que faz ali, diz o que consegue fazer e que o resto é no suporte dentro do ERP.
- **D4. A identificação do arquivo nasce prevendo outros tipos** (rescisão, folha, guia), no molde do
  boleto, **e só o boleto fica ligado nesta etapa.** Cada tipo seguinte entra em etapa própria.
- **D5. Liga para todos de uma vez**, por uma chave, sem piloto por pessoa.

O desenho que cumpre essas cinco:

- **D6. A chave.** `olivia.atende_casa` em `atendimento.ajustes`, lida a cada mensagem; ausente é
  desligada. Vira por `scripts\olivia.py ligar-casa` e `desligar-casa`. Só vale com `OLIVIA_FALA` ligada e
  `interno.ligado` ligada. Desligada, nenhuma linha muda de caminho.
- **D7. O que é certo continua decidido por código, antes dela, na ordem de hoje:** os toques; a resposta
  que cita mensagem de chamado e o arquivo que cita chamado (`pendencias.tratar`, `arquivo_volta`); o
  retorno da Fran e a conversa de vaga; a resposta à pergunta aberta da logo; o texto de quem tem cliente
  aberto no Meus clientes; a foto e o vídeo (`campo.receber`); a resposta à pergunta aberta da foto; a
  oferta do chamado (`pendencias.oferecer`); e o roteador quando escolhe com confiança alta.
- **D8. Onde ela entra**, com a chave ligada, sempre para quem `internos.e_interno`:
  1. no pedido de menu e na saudação, no lugar de `mostrar_menu_interno` (a saudação que encontra
     mensagem esperando continua só soltando as mensagens);
  2. na dúvida do roteador (confiança baixa, ou "nenhum" com dois ou mais assuntos), no lugar dos botões
     "É sobre X?": ela recebe o retrato e pergunta por escrito;
  3. no texto solto que nenhum fluxo tomou, no lugar de `campo.texto_de_interno` e da `propor` sobre a
     árvore do cliente;
  4. no documento que não cita chamado, depois da identificação por código (D10).
  O áudio de interno já volta à corrente como texto (`audio.py`) e entra pelos mesmos quatro pontos.
- **D9. As ferramentas dela só encaminham, pelo mesmo caminho do toque ou do roteador:**
  - `levar_ao_assunto` (um dos assuntos abertos do retrato): chama o encaminhamento do roteador, grava a
    mesma linha em `atendimento.roteador`, e a correção escrita em 10 minutos continua valendo;
  - `frase_da_proxima_foto`: guarda o texto pela função de hoje. A frase só é guardada quando a pessoa diz
    que é sobre a foto que vai mandar, ou quando há foto dela esperando texto (aí o código já decide antes);
  - `abrir_meus_clientes`: só oferecida a quem é do piloto; chama `clientes_do_dia.do_menu`;
  - `ver_menu_do_cliente`: abre a raiz do menu do cliente, como a opção "Menu do cliente" de hoje;
  - `destino_do_arquivo` (`logo` ou `nenhum`): só oferecida quando há um documento desta conversa
    esperando destino; `logo` entrega o documento a `logos.receber`, `nenhum` registra que não foi guardado;
  - `encerrar`.
  Não há `ler_arquivo_recebido`, nem ferramenta que leia dado de cliente, de chamado ou do ERP.
- **D10. O arquivo de interno é identificado por código antes de ela falar.**
  - PDF que não cita chamado: entra no trânsito do #1952 com a marca de que é da casa, a pessoa ouve do
    código "Recebi o arquivo, estou conferindo", e o ERP devolve o veredito.
  - **É boleto:** a confirmação com valor e vencimento sai do código (`frase_do_boleto`), nunca da fala
    dela, e só depois de o ERP guardar. Valor e vencimento não vão ao modelo.
  - **Não é boleto, não foi lido, ou 10 minutos sem veredito:** a mensagem volta à corrente (o evento
    sintético do #1952) e chega a ela como "chegou o arquivo `<nome>`; o código não reconheceu como
    boleto". Ela pergunta para que é. Logo: `destino_do_arquivo(logo)`. Para um chamado: ela diz para
    mandar de novo deslizando a mensagem do chamado. Outro: avisa que não guardou.
  - Documento que não é PDF (Word, planilha, imagem como arquivo): não vai ao ERP; chega a ela direto, só
    com o nome, e segue a mesma pergunta.
  - Os tetos da D8 do #1952 (5 por número por dia, 50 no total) valem só para quem é de fora. Para quem é
    da casa vale só o de 10 MB.
- **D11. O lugar para os outros tipos.** O trânsito ganha a coluna `tipo` (hoje sempre `boleto` ou vazio)
  e o módulo passa a ter uma lista de identificadores, cada um com: o que reconhece, a rota do ERP, a
  frase de confirmação e quem pode mandar. Nesta etapa a lista tem uma entrada, o boleto, e "quem pode
  mandar" é qualquer um da casa. Folha e rescisão, quando entrarem, trazem a própria regra de quem pode
  mandar: é dado pessoal de colega, e na tela só entra quem tem a permissão de Pessoal.
- **D12. No ERP, o boleto da equipe diz que veio da equipe.** O AxiaAtende manda na mesma rota um campo
  a mais, o nome de quem encaminhou (da agenda, que é do próprio ERP). `sinal_telefone` ganha o valor
  `equipe`, e a caixa mostra "encaminhado por <nome>, da equipe". **O boleto da equipe anexa sozinho pela
  mesma regra de qualquer outro** (dono, 30/11/2026: "ideia é anexar sozinho mesmo"), que desde a emenda
  do #1952 no mesmo dia (commit `a782a6e7` do AxiaGestão) é: o boleto manda e o telefone só soma, nunca
  impede. O casamento exato continua exigindo o CNPJ de um único fornecedor, o nosso CNPJ como pagador, a
  linha digitável que fecha e um único título com o mesmo valor e vencimento, e o sinal da conta do
  beneficiário (`sinal_conta`, fase 700) vale igual. `equipe` é só o que a caixa mostra: o número do
  colega não é comparado com o cadastro do fornecedor nem aparece como desconfiança. A autonomia continua
  atrás da chave da D5 do #1952, que só o dono vira. **O que se perde, dito ao dono e aceito:** quando a
  equipe encaminha, o sistema vê o número do colega e não o de quem mandou o boleto a ele; o aviso de
  número de fora do país não toca nesse caminho.
- **D13. O que vai ao modelo:** o primeiro nome, o papel (equipe ou representante), se é do piloto do
  Meus clientes, os rótulos dos assuntos abertos (o retrato do roteador, que já vai ao Haiku hoje), as
  últimas 24 h da pessoa com a empresa, o nome do arquivo que espera destino, e a lista do que dá para
  fazer por ali. Nunca conteúdo de arquivo, dado de cliente, valor de boleto ou texto de chamado além do
  que o retrato já leva.
- **D14. As travas por código**, nenhuma delas instrução:
  - a fala que diz ter guardado, recebido, anotado ou encaminhado sem a ferramenta ter feito isso nesta
    mensagem é recusada e trocada pela frase fixa do que de fato aconteceu (o molde de
    `promessa_sem_candidatura` e da trava da carteira);
  - o filtro de saída de hoje (`frase_permitida`: número, valor, link, e-mail, documento) vale igual;
  - API fora, erro antes da primeira fala ou teto de gasto: `False`, e a mensagem segue o caminho de hoje
    (menu, roteador com botões, "Anotado"). Por isso essas três peças ficam no código;
  - o vigia das 23:40 passa a contar as conversas da casa: termina bem a que encaminhou, guardou a frase,
    confirmou boleto ou disse que não faz aquilo ali; o resto é `sem_saida` e vai no resumo ao dono.

O que foi recusado: o caminho A (o roteador ampliado, sem conversa), porque a pessoa que escreve fora dos
assuntos receberia a mesma frase fixa toda vez; a leitura do ERP pela OlivIA (dono: "leitura não"); e
abrir chamado pelo WhatsApp, que fica para chamado próprio se o dono quiser.

**O limite que a etapa não fecha:** o número do WhatsApp diz que o aparelho é de alguém da casa, e não
prova quem está com ele na mão como o token do ERP prova. Por isso nada aqui lê dado nem escreve além de
encaminhar para fluxos que já existiam para o mesmo número, e o boleto que entra continua esperando o
clique do Financeiro.

## Lançar manual

A entrada automática nova é o boleto encaminhado pela equipe, e o caminho manual dele já existe: o botão
**Enviar boleto** da caixa Boletos recebidos, e o **Lançar manual** que a mensagem de erro oferece quando
a leitura falha, com os campos e as conferências descritos na spec do #1952. O que entra pelo WhatsApp e
o que entra pelo botão gravam na mesma tabela, pelo mesmo serviço. Esta etapa não cria tela.

## Escopo desta etapa

**Dentro**

- AxiaAtende: a chave `olivia.atende_casa` e os verbos do script; o modo casa (instrução, ferramentas,
  travas, o `extra` com o retrato); os quatro pontos de entrada no motor; o boleto de interno pelo
  trânsito, com a coluna `tipo` e a marca da casa (migração nova, com a volta); a lista de identificadores
  com uma entrada; o vigia; os testes (chave desligada não muda nada, byte a byte; cada ponto de entrada;
  cada ferramenta; a fala recusada; boleto, não boleto, não PDF, sem veredito; API fora cai no de hoje).
- AxiaGestão: o campo a mais na rota do agente, o valor `equipe` em `sinal_telefone` (fase nova, com a
  `_VOLTA` e a afirmação de saída) e a linha "encaminhado por" na caixa. A regra do "sozinho" não muda.
- AxiaSecurity: a linha nova na `politica-uso-ia.md`, a emenda da linha do #1952, `design\agentes.json` e o
  cartão de desligamento.
- Manuais: o do menu da casa passa a dizer que não há menu; o de Boletos recebidos ganha o encaminhado
  pela equipe; nota datada nas specs reabertas (#1031, #1036, #1238, #1520 e #1952).

**Fora**

- Guia federal, guia do FGTS, folha e rescisão pelo WhatsApp: cada uma em etapa própria (D4).
- Abrir chamado e tirar dúvida de uso do ERP pelo WhatsApp (D3).
- Os botões de dentro dos fluxos, inclusive "É sobre o Chamado N?" da oferta do chamado (D2).
- O consultor do Meus clientes fora do piloto e o cliente da carteira: nada muda para eles.
- Apagar do cadastro o menu da casa ou o código do roteador: ficam, desligados pela chave.
- **Achado, não tratado aqui:** os módulos não leem `interno.ligado` do mesmo jeito (`boletos.tratar` usa
  `quem_e` cru, `logos.receber` exige a chave, a OlivIA exclui por `e_interno`). Com `interno.ligado`
  desligada, o PDF de alguém da casa cairia na OlivIA de fora, que tem `ler_arquivo_recebido`. É leitura
  de código, sem teste. A chave está ligada desde 15/10; vai para chamado próprio.

## Impacto em produção

- **Depende do #1952**, que foi entregue e fechado em 30/11/2026 (fases 695 e 700 aplicadas, migração 079
  aplicada), e de `boletos.receber` ligada, que em 30/11 ainda estava desligada. Com `boletos.receber`
  desligada e o modo casa ligado, o PDF de interno não vai ao ERP: chega a ela direto, como o que não é
  PDF, e a conversa funciona sem o boleto.
- AxiaAtende: migração e restart do recepcionista e das telas, pelo dono (fora do catálogo do pos-entrega).
  Nasce desligado.
- AxiaGestão: uma fase de banco e restart do backend; build do frontend pela linha nova da caixa.
- Sem janela de manutenção: com a chave desligada, o caminho de hoje é o mesmo.
- Gasto: chamadas de conversa a mais na API paga, dentro do teto que o recepcionista já tem.

## ROLLBACK_PLAN

1. **Parar a conversa com a casa:** `scripts\olivia.py desligar-casa`. Sem restart. O interno volta ao
   menu, ao roteador com botões e ao "Anotado"; o PDF de interno volta a ser logo.
2. O que já estava no trânsito termina: `boletos.mandar` e `boletos.levar` rodam com a chave desligada,
   como no #1952. O documento que esperava destino na conversa dela e não foi respondido não é guardado.
3. **Boleto já guardado no ERP** fica na caixa; quem não o quer usa "Não é boleto" na tela. Nada foi pago
   nem anexado sem clique.
4. **Código:** reverter os commits do AxiaAtende e reiniciar os dois serviços; a volta da migração tira as
   colunas novas do trânsito.
5. **ERP:** a `_VOLTA` da fase tira o valor `equipe` (as linhas com esse valor passam a `numero_novo` antes
   de a restrição voltar) e a coluna do nome; reverter o commit e reiniciar o backend.
6. **Política:** reverter a linha nova e a emenda no AxiaSecurity.

## Manual de uso

**O que o manual do menu da casa passa a dizer errado:** que quem é da equipe escreve "menu" e escolhe
uma opção. Com a chave ligada não há menu de entrada.

1. **Para que serve.** Quem é da equipe ou representante escreve ao WhatsApp da empresa do jeito que
   escreveria a um colega, e a OlivIA entende o que é e leva ao lugar certo. O boleto que você recebeu de
   um fornecedor por e-mail ou no seu WhatsApp pode ser encaminhado para ela e entra na caixa Boletos
   recebidos do sistema.
2. **Quem usa e quando.** Qualquer pessoa da casa, a qualquer hora: ao receber um boleto, ao mandar foto
   de campo, ao responder um chamado, ao mandar a logo de um cliente.
3. **O caminho comum.**
   1. Escreva o que precisa, ou mande o arquivo. Não precisa escrever "menu".
   2. Se for uma resposta a um chamado, deslize a mensagem do chamado e responda nela: vai direto, sem
      pergunta.
   3. Foto e vídeo continuam indo direto para o catálogo. Para mandar uma frase junto, diga que é sobre a
      próxima foto.
   4. Ao mandar um PDF, você recebe "Recebi o arquivo, estou conferindo". Se for boleto, vem a
      confirmação com o valor e o vencimento. Se não for, ela pergunta para que é o arquivo.
   5. Os botões que aparecem dentro de cada assunto (Ficou bom, Confere, a lista de clientes) continuam
      iguais: toque neles.
4. **O que significa cada resposta.**
   - *"Recebi o boleto de R$ X, com vencimento em DD/MM/AAAA"*: o boleto está na caixa Boletos recebidos.
     Ainda não está ligado a nenhuma conta: quem confirma é o Financeiro, na tela.
   - *"Recebi o arquivo, estou conferindo"* sem nada depois por alguns minutos: o sistema ainda não
     respondeu. Em até 10 minutos ela volta a falar.
   - *"Não guardei esse arquivo"*: ele não foi a lugar nenhum. Não é o mesmo que ter sido recusado por
     vírus ou tamanho, que vem com o motivo escrito.
   - Ela dizer que não faz aquilo por ali: o pedido não ficou registrado em lugar nenhum. Use o suporte
     dentro do sistema.
5. **O que ela NÃO faz.** Não abre chamado. Não tira dúvida de como usar o sistema. Não consulta pedido,
   nota, estoque nem cadastro. Não lê o que está dentro do arquivo: quem lê o boleto é o sistema, e só
   boleto em PDF com texto. Guia, folha e rescisão ainda não entram por ali. Não paga nada e não liga o
   boleto à conta sozinha.

## Próximo passo

/writing-plans
