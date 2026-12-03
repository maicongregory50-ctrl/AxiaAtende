# Recepção — manual de uso

> A tela que mostra quem chamou a Renascer no WhatsApp (49 3664 0121), o que a pessoa procurava e para
> quem ela foi mandada. No AxiaAtende: **http://127.0.0.1:8009**, aba **Recepção** (#950, 09/10/2026).
> Spec: `C:\AxiaMarketing\docs\specs\2026-10-09-axiaatende-recepcionista-e-envio.md`; quem é, pelo
> cadastro: `C:\AxiaAtende\docs\specs\2026-10-09-reconhecer-o-cadastro-no-atendimento.md` (#969).

## 1. Para que serve

A OlivIA atende quem chama no WhatsApp da empresa: mostra o menu (tudo por botão), descobre o
assunto e manda o cartão de contato de quem resolve. Esta tela mostra o que aconteceu com cada
pessoa: se chegou ao link, se parou no meio e, quatro horas e meia depois, se disse que foi atendida.
É onde você vê se alguém ficou sem resposta e em que ponto as pessoas desistem.

**Quem aparece (#2284, 03/12/2026): só quem falou com a gente** — chamou por conta própria, respondeu
um envio (um "bom dia", um toque em "Quero saber mais") ou tocou num botão. Quem só **recebeu** uma
mensagem nossa e não fez nada não aparece aqui: o lugar dele é a tela **Envios**. A linha começa na
volta da pessoa.

Quando quem chamou já está no **cadastro do ERP**, a tela mostra quem é: o nome, o código, o papel
(cliente, fornecedor, produtor, representante, equipe) e por qual contato do cadastro o número foi
achado.

**Desde 15/10/2026 (#1031) esse reconhecimento muda o atendimento, e não só o registro.** Quem é
**equipe** ou **representante** recebe o **menu da casa** em vez do menu de cliente — ver a seção *O
menu da casa* no fim deste manual. Com a chave `olivia.atende_casa` ligada (#2052), no lugar do menu
quem atende é a OlivIA, por conversa: ver *A conversa com a OlivIA, sem menu*. Para todos os outros, o que a pessoa recebe no WhatsApp continua
sendo o mesmo.

E quando você precisa falar com a pessoa, a coluna **Quem** é o caminho: um clique abre a conversa
com ela no **seu** WhatsApp Web, já no lugar certo (#1025). Antes era preciso sair da tela e procurar
o número em outro sistema.

E para **ler** o que aconteceu, clique na linha: abre uma janela com tudo o que essa pessoa trocou com
a OlivIA, na ordem — ver *Ler a conversa* no fim deste manual (#1205, 30/10/2026).

## 2. Quem usa e quando

Você, no computador, quando quiser acompanhar o atendimento — por exemplo, uma vez por dia.

## 3. O caminho comum

1. Abra **Recepção**.
2. Escolha o período (hoje e ontem, 7 ou 30 dias) e, se quiser, o motivo (Comercial, Fretes…) e a
   situação.
3. Para ver só quem já é da casa, escolha **"Só quem está no cadastro"** no último filtro; para ver
   os contatos novos (os leads), **"Só quem não está"**.
4. Leia os cartões.
5. Na lista, olhe primeiro as linhas **"parou no meio"** e **"Não · você foi avisado"**.
6. Para chamar alguém de volta, clique na coluna **Quem**: no botão **Conversar no WhatsApp** (quando
   a pessoa está no nosso cadastro) ou no **próprio número** (quando não está). Abre uma aba nova com
   a conversa dela no seu WhatsApp Web — **a primeira mensagem é você que escreve**, o sistema não
   manda nada. Depois volte para a aba da Recepção, que continua como estava.
7. Para **ler** a conversa de alguém, clique em qualquer lugar da linha **menos** a coluna **Quem**.
   Abre a janela com a conversa; feche no **✕** ou com **Esc**.

## 4. O que significa cada sinal

| Sinal | Quer dizer |
|---|---|
| **Chegaram** | quantas conversas começaram no período |
| **Receberam o link** | chegaram ao fim do menu e receberam o WhatsApp de quem atende |
| **Pararam no meio** | começaram a escolher e ficaram 30 minutos sem tocar em nada, sem chegar ao link. A conversa do **Trabalhe conosco** não entra aqui: ela termina como *currículo recebido* ou *sem currículo* (#1098). A da equipe que tocou **📸 Foto do campo** e mandou a foto ou a logo também não: termina como *imagem recebida* ou *logo recebida* (#1097) |
| **Disseram que foram atendidos / que não** | a resposta à pergunta "recebeu o atendimento?". Ela vai **uma vez por dia** para cada pessoa, 4h30 depois da **última** mensagem dela, e só em horário comercial (segunda a sábado, das 8h às 11h e das 14h às 17h: fora disso, espera a próxima faixa). Logo depois do "Sim" vem a nota, em três botões na própria mensagem (Bom, Normal, Ruim); se no mesmo dia ela foi mandada a mais de um atendente, a resposta vale para todas as conversas do dia (e cada uma conta no cartão) |
| **IA acertou / errou** | quem escreveu em vez de tocar recebeu a proposta da IA ("Entendi que você quer… É isso?"): **Sim** é acerto, **Ver todas as opções** é erro. Com a OlivIA ligada (#1520), quem é de fora **conversa** com ela em vez de receber só essa proposta; o "Sim" dos botões que ela oferece conta igual |
| **OlivIA falou** (cartão, etiqueta e filtro) | a OlivIA conversou com texto próprio com essa pessoa de fora (#1520, manual `olivia.md`) |
| **OlivIA · sem saída** (cartão, etiqueta vermelha e filtro) | o vigia das 23:40 viu que a conversa dela não terminou em currículo, opção do menu escolhida ou despedida. É a lista para ler e ajustar a base ou as instruções |
| **Do nosso cadastro** | quantos dos que chegaram no período estão no cadastro do ERP |
| **Quem: "Agro Real Insumos · 5475"** e as etiquetas | o número está no cadastro: o nome e o código dele. As etiquetas verdes (Cliente, Fornecedor, Produtor) e azuis (Equipe, Representante) dizem o papel; "contato comercial: João" diz de qual contato do cadastro o número veio |
| O botão **Conversar no WhatsApp** (contorno violeta), ao lado do nome | abre a conversa com essa pessoa no seu WhatsApp Web, pelo número por onde ela chamou. É um atalho: nada é mandado, e nada é registrado |
| **"fora do cadastro"** | o número não está em nenhum cadastro. Pode ser um contato novo, ou alguém da casa cujo celular não foi cadastrado; aparece o número com o meio escondido e o nome do perfil do WhatsApp |
| O **número sublinhado** (`+55 46 9…·4421`) | o número é o link: clique e a conversa abre no seu WhatsApp Web. O meio continua escondido de propósito — você **clica**, não lê o número inteiro |
| O nome **sem** o botão, ou o número **sem** sublinhado | não temos telefone dessa conversa (ela chegou só pelo identificador do WhatsApp). Não é erro, e por aqui não há como chamar essa pessoa |
| **"sem número"** no lugar do número | o mesmo caso acima, dito por extenso |
| O clique abre o WhatsApp pedindo o código QR | o seu WhatsApp Web não está conectado neste navegador. Conecte e clique de novo |
| **"número em 2 cadastros"** | o mesmo celular está em mais de um cadastro; o sistema não escolhe. Vale conferir o cadastro no ERP |
| **Quem só com o número, sem etiqueta** | a conversa chegou antes de o cadastro ser lido pela primeira vez |
| **"Cadastro lido em 09/10 06:00 (884 números)"** | o cadastro é lido uma vez por dia, às 06:00: quem foi cadastrado hoje é reconhecido amanhã. Se a leitura falhar, a frase diz o motivo e fica valendo a do dia anterior |
| No menu principal, **"Comercial"** diz *comprar* e **"Fornecedores"** diz *vender para a Renascer* | mudou em 15/10/2026 (#1027). Antes "Comercial" dizia só "Cotar sementes", e quem escrevia *"posso te fazer uma cotação"* querendo **vender** caía no Comercial — foi o caso de uma empresa de embalagens naquela manhã |
| *"Recebi o arquivo, mas não consigo abrir arquivo por aqui…"* | alguém mandou **PDF, áudio ou vídeo** fora da conversa da vaga. A frase diz por que não serve e abre caminho (escrever em uma linha, ou *menu*). Dentro da conversa do Trabalhe conosco, o PDF (ou a foto, #1520) é o currículo e vai à Fran. **Com a OlivIA ligada, quem é de fora não recebe mais essa frase para PDF ou foto:** ela lê o que é e leva ao lugar certo; o vídeo de fora continua com ela, e o áudio também, a não ser que a chave `audio.de_fora` esteja ligada: aí ele é transcrito na máquina e a OlivIA responde ao que a pessoa falou (#1520, etapa B; manual `olivia.md`) |
| *"Recebi o arquivo, estou conferindo"* e depois *"Recebi o boleto de R$ …"* | com a chave `boletos.receber` ligada (#1952), quem é de fora mandou um **PDF**: ele foi ao ERP, conferido contra vírus e lido por conta, sem IA, e o boleto está na caixa **Boletos recebidos** do ERP. Não sendo boleto, ou sem resposta do ERP em 10 min, a conversa segue com a OlivIA (manual `olivia.md`) |
| **"currículo recebido"** | conversa do Trabalhe conosco: o candidato mandou o PDF, e ele vai à Fran com a pré-triagem (manual `trabalhe-conosco.md`) |
| Canal de campo: **o lote** | as fotos da equipe são agrupadas pela **hora em que foram mandadas** (até um minuto entre uma e outra), não pela hora em que chegaram; "Recebi." duas vezes seguidas são dois lotes (#1099) |
| **"imagem recebida"** | alguém da equipe tocou **📸 Foto do campo** e a foto (ou o vídeo) chegou; ela segue para o catálogo do marketing |
| **"logo recebida"** | alguém da equipe tocou **📸 Foto do campo** e mandou a logo de um cliente |
| **"parou no meio"** de alguém da equipe, depois de **Foto do campo** | tocou e não mandou nada em 30 minutos. A OlivIA não tenta retomar essa conversa |
| **"sem currículo"** | conversa do Trabalhe conosco em que a pessoa conversou, ou tocou **Encerrar**, e não mandou o PDF |
| *"Recebi, mas por aqui eu entendo texto e os botões"* | continua valendo para **figurinha, localização e contato** — o que não é arquivo |
| **Caminho** | o que a pessoa tocou, na ordem ("Comercial › Produtor rural › PR › Cascavel") |
| **"— só chegou"** | mandou mensagem e ainda não escolheu nada |
| **Mandado para** | quem recebeu a pessoa pelo link (a tela Destinos diz quem é quem) |
| **"pergunta às 14:30"** | a pergunta "recebeu o atendimento?" ainda vai sair, nesse horário (se for de manhã cedo, é do dia seguinte) |
| **"perguntado, sem resposta"** | a pergunta saiu e a pessoa não respondeu |
| **"já perguntado hoje, em outra conversa"** | a pessoa já tinha recebido a pergunta do dia por outra conversa; nesta não se perguntou de novo |
| **"não perguntado (mais de 24h sem mensagem)"** | a próxima faixa de horário chegou quase um dia depois da última mensagem da pessoa, e o WhatsApp não deixa mais mandar a pergunta (acontece com quem chama sábado à tarde ou domingo cedo) |
| **"Não · você foi avisado 15:41"** | a pessoa disse que não foi atendida; você recebeu um aviso no WhatsApp nesse horário |
| **"Sim" seguido de "Bom" ou "Normal"** | a pessoa foi atendida e deu essa nota. Só "Sim", sem nota: ela confirmou o atendimento e não tocou na nota |
| **"Sim" seguido de "Ruim · você foi avisado"** | a pessoa foi atendida e saiu insatisfeita; você recebeu um aviso no WhatsApp, como no "Não" |
| **"—"** | ainda não aconteceu (não é zero) |
| **Fotos do campo (equipe)** | quantas fotos e vídeos colaboradores e representantes do cadastro mandaram pelo **canal de campo** no período, e quantas já estão no catálogo do marketing (#970). Não são conversas: a OlivIA responde "Recebi", lê a frase e pergunta só o que faltou para classificar (o que mostra, o produto, a fase, a data; no máximo três perguntas), e o marketing busca para a Caixa. O cartão só aparece quando houve alguma; o canal se liga na tela **Destinos** |

## 5. O que a tela NÃO faz

- **Não mostra quem só recebeu mensagem nossa** (#2284): o envio que não teve volta está na tela
  **Envios**. Aqui, "mandou mensagem, sem atendimento" é quem escreveu ou tocou e não chegou a virar
  atendimento.

- **Não mostra a conversa** da pessoa com o atendente: ela acontece no WhatsApp de quem recebeu o link.
  A conversa dela com a **OlivIA** aparece na janela (*Ler a conversa*, abaixo).
- **Não responde ninguém** pela tela — nem pela janela da conversa.
- **Não manda mensagem no clique da coluna Quem:** ele só abre a conversa. Quem escreve é você.
- **Não fala pelo número da empresa:** a conversa sai do **seu** WhatsApp, não do 49 3664 0121 — a
  pessoa vai ver que é você.
- **Não mostra o número inteiro**, nem depois do clique: o que você lê continua mascarado.
- **Não registra** que você clicou na coluna **Quem**, nem avisa a pessoa. (Abrir a **janela da
  conversa** fica registrado — ver abaixo.)
- **Não muda o menu nem para quem cada motivo vai:** isso é a tela **Destinos**.
- **Não corrige o cadastro:** número faltando ou repetido se corrige no ERP.
- **Não reconhece de novo conversas antigas:** cada conversa guarda quem era no momento em que chegou.
- **Não mostra valor, crédito nem documento** de ninguém.
- **Não mostra a foto do campo:** ela vai para a Caixa do marketing (manual `caixa.md` do AxiaMarketing); aqui só a contagem. O que a equipe deve mandar está no `campo-equipe.md`.

## A retomada pela OlivIA (#989, 13/10/2026)

Quem **parou no meio** (não achou a opção, escreveu o que o menu não entendeu) não fica sem nada:
trinta minutos depois de parar, a OlivIA relê tudo o que a pessoa escreveu e tocou naquela conversa,
acha a opção do menu que resolve e manda *"Pelo que entendi da nossa conversa, você quer: SC
(Comercial › Revendedor). É isso?"*, com **Sim** e **Ver opções**. O **Sim** manda o contato, como
se ela tivesse tocado certo; **Ver opções** repete a pergunta do ponto onde ela parou, com as opções
daquele ponto (o menu principal só se parou no começo). É automático, uma vez por conversa, só nas
24 horas da última mensagem da pessoa, e nunca escreve texto livre: só o que o menu já daria.

Na Recepção, a conversa retomada volta a "escolhendo agora"; com o Sim vira "recebeu o link" e conta
em "IA acertou"; sem resposta volta a "parou no meio" em 30 minutos, e não há segunda retomada. Nada
é mandado quando a pessoa escreveu há mais de 24 horas, quando a IA não achou opção que servisse, ou
quando a IA estava fora; nos três casos a conversa fica "parou no meio" como antes. A frase da
retomada é o ajuste `retomada` (a sessão troca pela porta, se um dia for preciso).

## Quando a OlivIA fica calada de propósito (#1028, 15/10/2026)

Em dois casos ela **para de responder**, e isso é decisão, não falha. Se você vir uma conversa sem
resposta nossa, veja se é um destes antes de procurar defeito:

| O que você vê | O que quer dizer |
|---|---|
| A conversa **recebeu o menu uma vez e nunca mais** | o WhatsApp daquele número **recusou** o menu — a Meta respondeu "não entregável". Em vez de insistir, paramos de mandar o menu para ele. Quase sempre é um robô do outro lado; pode ser alguém com WhatsApp muito antigo |
| **Duas** respostas *"Recebi, mas por aqui eu entendo texto e os botões"* e nada depois | mandaram um terceiro conteúdo que não dá para ler — figurinha, enquete, áudio, documento. Depois de avisar duas vezes, ela para: avisar uma terceira não ajudaria ninguém |

**Por que existe.** Em 15/10/2026 um robô do outro lado ficou 100 minutos trocando mensagens com a
OlivIA: ele mandava algo ilegível, ela respondia, ele respondia, e o menu dela voltava como "não
entregável" — sete vezes. Insistir com quem não recebe é o que estraga a reputação do nosso número
na Meta, e é essa reputação que nos deixa mandar material à carteira.

**Quem recusa o menu continua recebendo texto.** Não é bloqueio do contato: só o menu com lista de
opções deixa de ser tentado.

**Onde conferir se alguma das duas agiu:** no `/saude` do recepcionista, o bloco `calados`. Número
maior que zero quer dizer que agiu desde que o serviço subiu. **Zero não quer dizer desligada** —
quer dizer que ninguém esbarrou nelas, ou que o serviço acabou de subir.

**O que isto NÃO faz:** não avisa ninguém, não aparece na lista da Recepção (mensagem que não foi
enviada não deixa registro) e não se desfaz sozinho — o número que recusou a lista não volta a
recebê-la sem mudança de código.

## A conversa com a OlivIA, sem menu (#2052, 30/11/2026)

**Vale quando o dono ligar a chave `olivia.atende_casa`** (nasce desligada). Desligada, tudo o que está
acima continua como está: o menu da casa, os botões "É sobre …?" e o "Anotado".

1. **Para que serve.** Quem é da equipe ou representante escreve ao WhatsApp da empresa do jeito que
   escreveria a um colega, e a OlivIA entende o que é e leva ao lugar certo. O boleto que você recebeu de
   um fornecedor por e-mail ou no seu WhatsApp pode ser encaminhado para ela e entra na caixa Boletos
   recebidos do sistema.
2. **Quem usa e quando.** Qualquer pessoa da casa, a qualquer hora: ao receber um boleto, ao mandar foto
   de campo, ao responder um chamado, ao mandar a logo de um cliente.
3. **O caminho comum.**
   1. Escreva o que precisa, ou mande o arquivo. Não precisa escrever "menu": "oi" e "menu" vão a ela.
   2. Se for uma resposta a um chamado, deslize a mensagem do chamado e responda nela: vai direto, sem
      pergunta.
   3. Foto e vídeo continuam indo direto para o catálogo. Para mandar uma frase junto, diga que é sobre a
      próxima foto.
   4. Ao mandar um PDF, você recebe "Recebi o arquivo, estou conferindo". Se for boleto, vem a
      confirmação com o valor e o vencimento. Se não for, ela pergunta para que é o arquivo.
   5. Os botões que aparecem dentro de cada assunto (Ficou bom, Confere, a lista de clientes) continuam
      iguais: toque neles.
4. **O que significa cada resposta.**
   - *"Recebi o boleto de R$ X, com vencimento em DD/MM/AAAA. Está na caixa Boletos recebidos do sistema,
     para o Financeiro confirmar."*: o boleto está na caixa. Ainda não está ligado a nenhuma conta: quem
     confirma é o Financeiro, na tela.
   - *"Recebi o arquivo, estou conferindo"* sem nada depois por alguns minutos: o sistema ainda não
     respondeu. Em até 10 minutos ela volta a falar.
   - *"Não guardei esse arquivo."*: ele não foi a lugar nenhum. Não é o mesmo que ter sido recusado por
     vírus ou tamanho, que vem com o motivo escrito.
   - *"Ainda não guardei nem encaminhei nada…"*: ela ia dizer que fez algo que não fez, e o sistema
     trocou a frase. Diga de novo para onde é.
   - Ela dizer que não faz aquilo por ali: o pedido não ficou registrado em lugar nenhum. Use o suporte
     dentro do sistema.
5. **O que ela NÃO faz.** Não abre chamado. Não tira dúvida de como usar o sistema. Não consulta pedido,
   nota, estoque nem cadastro. Não lê o que está dentro do arquivo: quem lê o boleto é o sistema, e só
   boleto em PDF com texto. Guia, folha e rescisão ainda não entram por ali. Não paga nada e não liga o
   boleto à conta sozinha.
6. **Como desligar.** `scripts\olivia.py desligar-casa` (sem restart): volta o menu da casa. Se a OlivIA
   estiver fora do ar, o caminho de antes responde sozinho.

## O menu da casa (#1031, 15/10/2026)

**Quem é da equipe ou representante da Renascer não é mais atendido como cliente.** Ao escrever no
número da empresa, recebe um menu curto da casa, com duas opções:

- **📸 Foto do campo** — explica em uma linha o que fazer: é só mandar a foto ou o vídeo ali mesmo, e
  a OlivIA pergunta o que faltar para catalogar;
- **👤 Menu do cliente** — mostra exatamente o que um cliente vê, inclusive o caminho para falar com
  um colega (Fretes, Qualidade, Comercial).

**Por que existe.** Em 15/10 o Benedito escreveu "Boa Tarde" e recebeu o menu de cliente, embora o
sistema soubesse que ele é equipe. E havia um caso pior, medido: ele percorreu o menu de cliente até
Fretes e **recebeu o cartão de contato dele mesmo, três vezes** — porque ele é o destino de Fretes.

| O que você vê | O que quer dizer |
|---|---|
| O **menu da casa** depois de um "oi" | a pessoa foi reconhecida como equipe ou representante — pelo cadastro do ERP, ou por ser um dos contatos da tela **Destinos** |
| O **menu do cliente** depois de um "oi", de alguém da casa | ela **não** foi reconhecida: o número não está no cadastro do ERP nem é um destino ativo. Não é erro dela |
| *"Esse atendimento é você mesmo"* no lugar de um cartão | a pessoa chegou a um caminho que leva ao próprio WhatsApp dela. Antes o sistema mandava o próprio cartão |
| Na Recepção, a etiqueta azul **Equipe** ou **Representante** | é o mesmo reconhecimento que troca o menu |

**Quem é reconhecido, e por onde.** Primeiro o **cadastro do ERP** (papel equipe ou representante);
depois, como complemento, os **destinos ativos** da tela Destinos — porque o celular de trabalho de
quem atende não sempre está no cadastro. Hoje três dos seis destinos estão no ERP e três entram só
pelo complemento: **desativar alguém na tela Destinos devolve essa pessoa ao menu de cliente**, se o
número dela não estiver no ERP.

**O que isto NÃO faz:** não troca o atendimento de quem também é cliente (o menu do cliente está na
segunda opção); não manda a foto por você; não abre chamado no suporte; e **não é editável pela tela
Destinos** — o menu da casa tem duas opções fixas, e a tela continua administrando o do cliente.

**Pelo nome (#1036, 15/10/2026).** O menu da casa chama você pelo primeiro nome, lido do cadastro —
se ele estiver em caixa alta no ERP, sai como gente escreve ("Benedito", não "BENEDITO").

## A logo de um cliente, mandada pelo WhatsApp (#1036, 15/10/2026)

Quando um cliente te manda a logo dele para a arte personalizada, **mande o arquivo para o WhatsApp
da Renascer e ela não se perde mais**. A OlivIA confirma que recebeu, pergunta **de qual cliente é**
(o **código no ERP** — é por ele que o marketing liga a parceira; o nome não serve) e **o nome da
marca**, como deve aparecer na arte. Depois diz que guardou.

**O limite, e ele é o ponto:** a OlivIA **não autoriza nada**. Arte com a marca de um cliente só sai
com a **autorização de uso** registrada na tela **Parceiras** do marketing, com documento — e isso
não se faz por WhatsApp.

| O que você vê | O que quer dizer |
|---|---|
| Ela confirma a logo e **pergunta o código** | o arquivo chegou e está guardado. A pergunta é só para ligar ao cliente certo |
| *"a autorização de uso é na tela Parceiras"* | o limite acima. Guardar não é autorizar |
| *"Não achei um código aí"* | o que você respondeu não tinha números. Ela pergunta **uma vez** mais e depois guarda sem o cliente |
| *"Deixei a logo guardada sem o cliente"* | ninguém disse de quem era. **Está guardada, não perdida** — alguém completa depois |
| Nada acontece ao mandar um `.docx`, `.zip` ou similar | só **PDF, SVG, PNG e JPG** viram logo, porque são os quatro que a tela Parceiras aceita |

**O que este caminho NÃO faz:** não autoriza e não gera arte; não manda a logo a ninguém; **não lê o
PDF** nem gera a versão em branco da logo (isso é do gerador do marketing); e **ainda não faz a logo
aparecer na tela Parceiras** — puxá-la para lá é a etapa seguinte, em chamado próprio. Até ela
existir, a logo fica guardada aqui, esperando.

## Ler a conversa (#1205, 30/10/2026)

**Para que serve.** Ler o atendimento de uma pessoa sem sair da Recepção e sem pedir à sessão: o que
ela escreveu e tocou, e o que a OlivIA mandou, na ordem em que aconteceu.

**Quem usa e quando.** Quem confere o atendimento, quando uma linha chama atenção: "parou no meio",
"Não · você foi avisado", nota Ruim, ou um nome conhecido.

**O caminho comum.**
1. Na Recepção, clique na linha — em qualquer lugar **menos** a coluna **Quem**, que continua abrindo
   o seu WhatsApp Web.
2. Abre a janela com **tudo o que essa pessoa trocou com a Renascer**, do mais antigo ao mais novo, já
   rolada até o atendimento que você clicou, que aparece em destaque (contorno violeta).
3. Leia. Feche no **✕**, com **Esc** ou clicando fora da janela. Nada é mandado a ninguém.

**O que significa cada sinal.**

| O que você vê | O que quer dizer |
|---|---|
| **Balão à esquerda** | o que a pessoa mandou. Texto inteiro; toque em botão aparece com o nome do botão; foto, documento e áudio aparecem como **[foto]**, **[documento]**, **[áudio]** com a legenda, sem a imagem |
| **Balão à direita** | o que nós mandamos, com o texto exato e os botões ou a lista que a pessoa viu (as etiquetas embaixo do texto) |
| **Balão à direita em itálico, com "resumo"** | envio de **antes de 30/10/2026**, quando o texto não era guardado. Mostra só o que era ("menu principal", "material criacao-6"), não as palavras |
| **entregue · lida · falhou** no pé do balão nosso | o último estado que o WhatsApp contou daquele envio. **falhou** em vermelho: não chegou |
| **Linha "atendimento"** entre os balões | onde cada atendimento começou, com o caminho que a pessoa tocou nele. O que você clicou fica em violeta |
| **"atendimento aberto por nós (portão retroativo)"** | esse atendimento foi aberto por nós, não por mensagem da pessoa (#1204); por isso ele não aparece na lista |
| Convite ou material da carteira antes da primeira mensagem dela | o envio que provocou a resposta — muitas vezes a primeira "mensagem" dela é a resposta automática do WhatsApp Business dela a esse envio |

**O que NÃO faz.** Não responde nem manda nada: para falar com a pessoa, use a coluna **Quem** (o seu
WhatsApp Web). Não mostra a foto nem abre o PDF. Não recupera o texto dos envios antigos — ele não
existe em lugar nenhum. E **toda abertura fica registrada**: quem abriu, quando e qual conversa, no
servidor, como as leituras feitas pela sessão.
