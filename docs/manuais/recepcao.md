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
(cliente, fornecedor, produtor, transportadora, representante, equipe; **logística** quando o número é o
contato de Logística de um produtor ou fornecedor, e **transportadora** quando é o de uma transportadora, #2520) e por qual contato do cadastro o número foi
achado. Quem não está no cadastro e conversou como produtor cooperante aparece com o tipo **cooperante** (#2594).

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

Você, durante o dia, para acompanhar o atendimento e a OlivIA; e depois de um envio do Marketing, para
ver o que aconteceu com quem voltou (#2284, 03/12/2026).

## 3. O caminho comum

1. Abra **Recepção**: os últimos 7 dias, a conversa mais recente em cima, todos os filtros em "Todo".
2. Olhe a coluna **Atenção**, ou toque no cartão **Pedem atenção** (ele liga o filtro; tocar de novo
   desliga).
3. Clique na linha para **ler** a conversa inteira (em qualquer lugar **menos** a coluna **Quem**).
   Feche no **✕** ou com **Esc**.
4. Para falar com a pessoa, clique em **Conversar no WhatsApp** (quem está no cadastro) ou no **próprio
   número** (quem não está), na coluna **Quem**. Abre uma aba com a conversa dela no seu WhatsApp Web —
   **a primeira mensagem é você que escreve**, o sistema não manda nada.
5. Para achar alguém, digite o nome da pessoa, da empresa ou o código na busca.
6. Os filtros (tipo de pessoa, assunto, quem atendeu, como terminou, atenção, faixa) somam: cada opção
   mostra entre parênteses quantas linhas ficam com ela, já contando os outros filtros.

## 4. O que significa cada sinal

**Uma linha por pessoa** (por número): o **último** atendimento dela no período; "3 atendimentos" embaixo
da hora diz quantos ela teve. Duas pessoas da mesma empresa são duas linhas.

| Sinal | Quer dizer |
|---|---|
| Cartão **Pessoas atendidas** | quantas linhas (com o filtro de agora) tiveram atendimento, pelo menu ou pela OlivIA |
| Cartão **Atendidas pela OlivIA** | dessas, em quantas a OlivIA conversou |
| Cartão **Terminaram bem** | receberam o contato de alguém, ficha ou relatório, currículo, imagem, ou encerraram, e não têm nenhum sinal de atenção. **Não** quer dizer que a pessoa ficou satisfeita |
| Cartão **Pedem atenção** | quantas têm pelo menos um sinal vermelho ou laranja (o "parou no meio" cinza não conta) |
| Linha vermelha **"N pessoas chegaram por um anúncio que o atendimento não conhece"** | no período, alguém tocou num anúncio da Meta que não é de nenhuma vaga nem foi avisado pelo Marketing como de cooperante. Quem tocou foi atendido pelo caminho comum, não pelo do anúncio. Confira no Marketing se o anúncio leva ao atendimento de cooperante (#2594) |
| **Assunto** | vaga, carteira, compra, fornecedor, frete, **logística** (a conversa do contato de logística com a OlivIA, #2520), **cooperante** (quem chegou pelo anúncio de cooperantes ou falou em multiplicar semente, #2594; a ficha vai a quem cuida da cooperação), campo (a foto ou a logo da equipe) ou outro. **"carteira · CAM-0008"**: a pessoa voltou desse envio. Passe o mouse para ver o caminho que ela tocou no menu |
| **Quem atendeu** | **Menu** ou **OlivIA**; **"OlivIA → Benedito"** quando ela passou o contato ou a ficha a alguém. **"—"**: não houve atendimento (a equipe que mandou foto, ou quem escreveu e não virou conversa) |
| **Como terminou** | recebeu o contato de <pessoa>; ficha enviada a <pessoa>; relatório enviado; currículo recebido; sem currículo; imagem ou logo recebida; encerrou; parou no meio; **em andamento** (a última mensagem tem menos de 30 minutos: ainda não há desfecho). Ao lado, a resposta da pesquisa quando houver: Sim, Não, Bom, Normal, Ruim |
| Atenção: **OlivIA sem saída** (vermelho) | ela conversou e a pessoa ficou sem contato, sem ficha e sem resposta final. Aparece **na hora**, depois de 30 minutos parada, sem esperar o resumo das 23:40 — a conta é a mesma do resumo. Vale ler a conversa |
| Atenção: **fala recusada** | a OlivIA ia dizer algo que não pode, e o sistema trocou a frase |
| Atenção: **algo não saiu** | uma mensagem, uma ficha ou um relatório nosso não chegou |
| Atenção: **não foi atendido** | a pessoa respondeu Não à pesquisa, ou avaliou Ruim (você já recebeu o aviso no WhatsApp) |
| Atenção: **voltou e parou** (laranja) | cliente da carteira que respondeu a um envio e não continuou, sem ficha e sem relatório. É a hora de ligar |
| Atenção: **cadastro a conferir** (laranja) | a pessoa disse ser outra que não o contato do cadastro do ERP, e a conversa terminou sem ir a um setor (#2543, com a chave `olivia.confronta_cadastro`). Passe o mouse no selo para ver quem o ERP diz e quem a pessoa disse ser. **Corrija o contato no ERP**: vale na conversa seguinte |
| Atenção: **parou no meio** (cinza) | entrou no menu e não escolheu até o fim. A maioria é desistência |
| **Sem selo** na Atenção | terminou bem ou ainda está em andamento: nenhum dos sete sinais apareceu |
| **"faixa A"** em Quem | a faixa de hoje do cliente no ERP (A+, A, A−, Recuperar), lida de hora em hora. **Faixa em branco:** não é cliente, não tem faixa, ou a leitura do dia ainda não trouxe |
| **"grupo …"** em Quem | o número é de uma unidade de um grupo com mais de um cadastro de cliente |
| **"candidato · fora do cadastro"** | fora do cadastro e conversou de vaga |
| **Quem: "Agro Real Insumos · 5475"** e as etiquetas | o número está no cadastro: o nome e o código dele. As etiquetas verdes (Cliente, Fornecedor, Produtor) e azuis (Equipe, Representante) dizem o papel; "contato comercial: João" diz de qual contato do cadastro o número veio |
| O botão **Conversar no WhatsApp** (contorno violeta), ao lado do nome | abre a conversa com essa pessoa no seu WhatsApp Web, pelo número por onde ela chamou. É um atalho: nada é mandado, e nada é registrado |
| **"fora do cadastro"** | o número não está em nenhum cadastro. Pode ser um contato novo, ou alguém da casa cujo celular não foi cadastrado; aparece o número com o meio escondido e o nome do perfil do WhatsApp |
| O **número sublinhado** (`+55 46 9…·4421`) | o número é o link: clique e a conversa abre no seu WhatsApp Web. O meio continua escondido de propósito — você **clica**, não lê o número inteiro |
| O nome **sem** o botão, ou o número **sem** sublinhado | não temos telefone dessa conversa (ela chegou só pelo identificador do WhatsApp). Não é erro, e por aqui não há como chamar essa pessoa |
| **"sem número"** no lugar do número | o mesmo caso acima, dito por extenso |
| O clique abre o WhatsApp pedindo o código QR | o seu WhatsApp Web não está conectado neste navegador. Conecte e clique de novo |
| **"número em 2 cadastros"** | o mesmo celular está em mais de um cadastro; o sistema não escolhe. Vale conferir o cadastro no ERP |
| **Quem só com o número, sem etiqueta** | a conversa chegou antes de o cadastro ser lido pela primeira vez |
| **"Cadastro lido em 09/10 06:00 (884 números)"** | o cadastro é lido de hora em hora (desde 08/12/2026; antes, às 06:00): quem foi cadastrado agora é reconhecido na próxima hora cheia. Se a leitura falhar, a frase diz o motivo e fica valendo a do dia anterior |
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

## 5. O que a tela NÃO faz

- **Não mostra quem só recebeu mensagem nossa** (#2284): o envio que não teve volta está na tela
  **Envios**. Aqui, "mandou mensagem, sem atendimento" é quem escreveu ou tocou e não chegou a virar
  atendimento.
- **Não sabe se quem cuida do cliente falou com ele depois** da ficha ou do contato: o atendimento não
  enxerga o WhatsApp de ninguém.
- **Não junta as pessoas de uma empresa numa linha só:** cada número é uma linha.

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
