# Envios — manual de uso

> O acompanhamento de cada envio pelo WhatsApp aos clientes: quem recebeu, quem leu, quem voltou, quem
> recusou e quanto custou. No AxiaAtende: **http://127.0.0.1:8009**, aba **Envios** (#950, 09/10/2026).
> **Desde 02/12/2026 (#2279) é uma fila só**, com filtros de pesquisa, em três guias: **Clientes**,
> **Equipes** e **Chamados**.
> O envio nasce e é aprovado no AxiaMarketing, tela **Publicações** (manual
> `C:\AxiaMarketing\docs\manuais\publicacoes.md`).

## 1. Para que serve

Ver, numa lista só, o que aconteceu com cada mensagem que o Marketing mandou a cada cliente, e achar
rápido quem falta receber e onde cada um parou. Uma linha é **um envio a um cliente**: o cliente que
recebeu três rajadas da mesma campanha aparece em três linhas. Todas as rajadas da mesma campanha são
**uma campanha** no filtro. Há três tipos de envio (o terceiro, a
abertura do canal, usa o mesmo convite do material, mas vai a outra lista):

- **Material para cliente** — a peça da esteira, com a versão de cada revenda. Vai um **convite** com
  a capa e os botões "Quero receber" / "Não quero receber"; quem toca "Quero receber" recebe as
  imagens na conversa, sem custo, e o aceite fica gravado. **Na janela aberta** (desde 05/11/2026,
  #1267): quem já aceitou e mandou qualquer mensagem nas últimas 24 h recebe o material seguinte
  **sem o convite pago** — a linha "Mais material da Renascer com a marca da sua loja:" e as imagens,
  mensagens que a Meta não cobra dentro da janela. A janela conta da última mensagem dele; quem não
  escreveu nas últimas 24 h recebe o convite de sempre. Vale só para o material, não para a
  comunicação direta.
  **À revenda autorizada, o material personalizado** (desde 30/11/2026, #1620, com a chave ligada):
  em vez do convite, a **primeira arte já inteira** na mensagem e o botão **"Receber as demais"**. Ver a
  seção 4d.
- **Comunicação direta** — uma arte com o texto e o botão "Falar com meu atendimento": um toque e
  o cliente já está no WhatsApp do responsável dele, e o toque fica anotado. **Só vai a quem já
  aceitou.**
- **A abertura do canal** (desde 28/10/2026, #1182) — a primeira mensagem ao comprador da carteira,
  pelo modelo **abertura_do_canal**: o aviso de que a Renascer passou a falar com ele por aqui, com os
  botões "Quero receber" / "Não quero receber", e o **pacote** (a leitura de safra e uma arte útil)
  depois do toque. Aparece aqui como **material**, mas vai à **lista do comprador** da campanha (e
  não às revendas com a versão da logo), **só a quem disse sim** ao marketing no cadastro do ERP ou
  já tocou "Quero receber". Conta no teto do mês como **um** envio.

## 2. Quem usa e quando

Você, no computador, depois de aprovar um envio no Marketing e nos dias seguintes, para acompanhar a
campanha. Quem cuida do atendimento abre as guias **Equipes** (os avisos à equipe) e **Chamados**.

## 3. O caminho comum

1. Abra **Envios**. A guia **Clientes** mostra a fila inteira dos últimos 180 dias, a rajada mais recente
   primeiro. A tela lembra a última guia que você abriu.
2. Escolha a **campanha** no primeiro filtro (por exemplo, **CAM-0008**). A lista mostra o código com o nome
   ("CAM-0009 · Bom te ver de novo / Relacionamento permanente."): não precisa ir ao Marketing.
3. Escolha a **faixa** e a **situação** (por exemplo: CAM-0008, A−, na fila) para ver quem falta receber.
   Cada opção mostra entre parênteses quantas linhas há com os outros filtros que você já escolheu.
4. Troque a situação para **entregue** ou **lido** para ver quem já recebeu, ou **voltou** para ver quem
   respondeu.
5. Para achar um cliente, escreva na busca o nome, o código ou o nome do comprador.
6. Clique no título de uma coluna para ordenar por ela; um segundo clique inverte, e o terceiro volta à
   ordem da fila.
7. **Para parar uma campanha:** com ela no filtro, clique **Suspender a CAM-0008**. Todas as rajadas
   dela que estavam enviando ou paradas pela nota param; quem ainda não recebeu fica na fila, sem perder a
   posição. Para voltar, **Religar a CAM-0008**. O sistema grava quem suspendeu ou religou, e quando.
8. **Para segurar tudo:** clique **Segurar tudo**, à direita das guias. Nenhum convite sai, de envio
   nenhum, e todo pedido novo que o marketing mandar entra **suspenso**. Para soltar, **Soltar o envio**:
   volta a andar o que estava enviando. O que chegou durante a trava, ou foi suspenso pela campanha,
   continua suspenso: escolha a campanha e clique **Religar**. Enquanto a trava estiver ligada, ninguém
   religa campanha nenhuma (o botão Religar some).

## 4. O que significa cada sinal

**As colunas:** Campanha, Cliente (código · nome), Faixa, Comprador, Cidade, Responsável, Situação e
Quando.

| Sinal | Quer dizer |
|---|---|
| **Campanha** | o código da campanha ("CAM-0008"); "PROVA · CAM-0009" é a prova, que é outra campanha; **avulsa** são os envios avulsos, todos juntos. Passe o mouse para ver o nome inteiro, o tipo (material ou comunicação direta) e a peça |
| **Faixa** (A+, A, A−, Recuperar) | a faixa **de hoje** do cliente no ERP, relida de hora em hora. Vale para todas as linhas do cliente, inclusive as antigas. **Em branco:** o cliente não tem faixa no ERP, ou a leitura do dia ainda não a trouxe |
| **Comprador** | o nome do contato daquele número no cadastro do cliente. **Em branco:** o contato não tem nome no cadastro |
| **Situação** | **a última coisa que aconteceu** com a mensagem daquele cliente, no caminho **na fila → enviado → entregue → lido → voltou** |
| **na fila** | ainda não saiu; sai num dos próximos lotes |
| **na fila · suspensa** / **na fila · parada pela nota** | não vai sair até a campanha ser religada. "Parada pela nota": a nota do número caiu para amarela ou vermelha e o envio parou sozinho para proteger o número; religue só com a nota de volta ao verde |
| **enviado / entregue / lido** | a última coisa que o WhatsApp informou daquela mensagem |
| **voltou** | o cliente tocou em Quero receber, em Quero saber mais, em falar, ou escreveu. Passe o mouse para ver qual. **O que ele disse está na Recepção** |
| **não quer receber** | tocou em Não quero: saiu da lista para sempre, e o responsável dele recebeu um aviso no WhatsApp para um contato direto |
| **não entregue** | a Meta recusou a mensagem (passe o mouse para ver o código); **número não é WhatsApp**: o cadastro do cliente precisa de correção no ERP |
| **sem responsável** | o canal comercial do cadastro do cliente no ERP está vazio: ele **não recebe** até alguém preencher |
| **responsável sem WhatsApp** (#1197) | o cliente tem representante no ERP, mas o representante não tem o contato de **Relacionamento** com celular. Ele **não recebe** até alguém informar. Para achar todos: no ERP, Stakeholders → **Sem responsável** |
| **sem aceite** (só na comunicação direta) | o cliente nunca aceitou: precisa tocar "Quero receber" num material antes |
| **sem WhatsApp** | o cadastro não tem celular válido |
| **recusou antes / já recebeu esta peça** | não recebe de novo |
| **teto do mês** (#1163) | o **comprador** já recebeu duas mensagens nossas neste mês. Conta **um por envio recebido**; as imagens depois do "Quero receber" não contam de novo. Volta a receber no mês seguinte. O técnico e o contato sem papel não entram no teto |
| **Quando** | a data e a hora do **último acontecimento** da linha, não a do envio. Na fila, e nos que não saíram, é a hora em que a rajada foi aprovada |
| **Enviados** | quantas mensagens pagas saíram (o convite, ou a comunicação direta), no que está filtrado |
| **Entregues** e **Lidos** | a confirmação que a Meta devolve. Quem leu também conta como entregue |
| **Voltaram** / **Não querem receber** / **Não entregues** / **Na fila** | quantas linhas do filtro estão nessa situação |
| **Custo US$** | a PREVISÃO das mensagens pagas do que está filtrado (cerca de US$ 0,07 cada). O custo de fato está na aba **Custos** (#1223) |
| **O mesmo número não aparece duas vezes na mesma rajada** | uma pessoa recebe **uma vez por envio**, mesmo sendo contato de vários cadastros |
| **Nota do número: verde / amarela / vermelha** | a nota de qualidade que a Meta dá ao número da empresa. Só sai lote com verde |
| **Faixa vermelha "Envio à carteira SEGURADO"** (#1169) | o **Segurar tudo** está ligado, com quem ligou e quando. Enquanto ela estiver lá, nenhum convite sai e todo pedido novo entra suspenso |

**Os lotes:** saem até **50 clientes por dia** por envio (desde 10/12/2026, #2600; antes eram 20), na ordem
do ranking de faturamento (Top 50, depois o 51º ao 100º…), e só com a nota verde.

**A janela** (desde 29/10/2026, #1192): o envio ao cliente só sai **de segunda a sexta, das 9h30 às
17h**, horário de Brasília. Envio aprovado fora da janela (à noite, no sábado) espera e começa no
próximo dia útil, às 9h30; o lote do dia seguinte também começa às 9h30, nunca à meia-noite. Um envio
"ativo" que não andou à noite ou no fim de semana **não está parado**: está esperando a janela. As
imagens depois do "Quero receber" e as respostas do atendimento não esperam: saem na hora, porque são
resposta a quem acabou de tocar.

**O teto do comprador** (desde 27/10/2026, #1163): nenhum comprador recebe mais de **duas**
mensagens nossas no mês. Quem já recebeu duas fica **"fora: teto do mês"** naquele envio — com o
motivo escrito na linha — e o lote segue com os próximos da fila. A aprovação da peça, no Marketing,
mostra antes de agendar quantos ficariam fora; quem decide de verdade é este envio, na hora de sair.

**A peça a mais** (desde 27/10/2026, #1175): quando o dono marca, ao aprovar a peça no Marketing,
**"Peça a mais (passa do teto do mês)"**, o envio chega com essa marca e **o teto não segura
ninguém nele** — o comprador que já recebeu duas no mês recebe esta também. Só o gesto do dono passa
do teto; os outros envios do mês continuam segurando.

**O resumo ao representante** (desde 26/10/2026, #1142). Depois de cada lote, o **representante**
recebe **uma** mensagem no WhatsApp: quantos clientes dele receberam, o que receberam, e
o lembrete de que o que cada um respondeu aparece no **Relacionamento**, no ERP — que é a tela dele.

- **Uma por lote, não uma por cliente.** Cinco clientes num lote são uma mensagem, não cinco.
- **Nunca vai ao dono nem ao flutuante.** Até 23/10/2026 saía uma **cópia de cada convite** ao
  responsável — foi assim que as artes da Agro Real e da Agro Símil chegaram ao WhatsApp do dono. A
  cópia acabou.
- **A revenda tem o responsável do ERP** (desde 06/11/2026, #1271). No material às revendas, quem
  aparece no "Quem cuida de você…", no aviso de recusa e no resumo é **quem o cadastro da revenda no
  ERP diz que atende**. Antes era sempre o dono, e a Campos Gerais, da DJ AGRO, leu "é Maicon". Quando
  o representante no ERP é o próprio dono, a revenda fica com ele e **não sai resumo**. Revenda sem
  canal no ERP, ou com representante sem WhatsApp, aparece como **sem responsável** e não recebe, como
  o comprador. Vale para os envios criados daí em diante: o que já saiu guarda o nome do dia.
- **O resumo espera o representante escrever** (desde 06/11/2026, #1271). Se ele **falou com o número
  da empresa no último dia**, recebe o resumo na hora, como texto, de graça. Se não falou, o resumo
  fica **Guardado**, sem mensagem paga e sem o "Você tem N aviso(s)", até ele escrever qualquer coisa
  ao número da empresa. Aí saem **todos os resumos guardados juntos, numa mensagem só**, uma linha por
  envio. Não vira "Não visto": se o representante não escrever, o resumo não chega, e a tabela de
  avisos mostra há quanto tempo está guardado.

## 4.1 Os avisos à equipe (desde 28/10/2026, #1188)

Os avisos que o sistema manda **à equipe** pelo WhatsApp: o resumo do lote ao representante, o
cliente que pediu para parar, o cliente que disse que não recebeu atendimento, a avaliação ruim, o
endereço público fora do ar, o plano de marketing sem registro, a auditoria de estoque vencida e a
API externa recusando (ver abaixo). Ficam na guia **Equipes** desta tela
(até 02/12/2026, uma tabela no pé da página), os dos últimos 30 dias, com o nome de quem recebe, o
número mascarado e o estado. **Cliente não entra aqui:** o convite dele já tem botão.

**Para que serve.** A Meta só deixa mandar mensagem **de graça** a quem falou com o número da empresa
nas últimas 24 horas; fora disso, cada mensagem é um modelo pago. Então o aviso:

- **sai de graça, como texto**, quando a pessoa falou com o número da empresa no último dia (qualquer
  mensagem: texto, foto ao canal de campo, um toque num botão). A frase é a mesma do modelo daquele
  aviso;
- **espera um toque**, quando ela não falou: chega **uma** mensagem só — *"Você tem 3 aviso(s) da
  Sementes Renascer. Toque em Ver para receber."* —, e o toque em **Ver** traz os três na hora, na
  ordem em que nasceram. Enquanto ela não toca, aviso novo **só se soma** aos guardados: não sai outra
  mensagem dessas. Se ela escrever para o número da empresa em vez de tocar Ver, os guardados saem
  igual, logo depois.
- **O resumo do lote é a exceção** (desde 06/11/2026, #1271): fora da janela ele **não pede o toque**.
  Fica guardado calado até o representante escrever, e os resumos guardados saem juntos numa mensagem.
  A chave dele é `resumo.espera_calado`, nos ajustes do atendimento (ligada). Desligada, o resumo volta
  a pedir o toque como os outros avisos.

**O que significa cada sinal:**

| Sinal | Quer dizer |
|---|---|
| **Enviado (texto)** | saiu de graça: a pessoa tinha falado com o número da empresa no último dia |
| **Enviado (modelo)** | saiu como modelo pago (o caminho de antes, com o porteiro desligado) |
| **Guardado** | esperando o toque em **Ver** da mensagem "Você tem N aviso(s)". No **resumo do lote** (#1271), esperando o representante escrever ao número da empresa: não houve mensagem de "Ver" |
| **Não visto** | **7 dias sem o toque.** O aviso não sai mais e **não some**: a pessoa não está lendo, e vale um telefonema. O resumo do lote nunca fica assim (#1271) |
| **Erro** | a Meta recusou (o motivo está escrito ao lado). Em geral é modelo que ainda não foi aprovado |
| **na fila** | ainda vai sair, na próxima volta (a cada minuto) |
| **"—" em Quando** | ainda não aconteceu (não é zero) |

**A chave.** Isso tudo depende de uma chave no serviço do recepcionista, `AXIAATENDE_PORTEIRO`, que
**nasceu desligada** e só liga depois de o modelo `reabrir_avisos` estar aprovado na Meta. Desligada,
todo aviso sai como antes, **um modelo pago por aviso**; o que estava guardado sai assim também, e o
"não visto" continua parado.

**O que NÃO faz:** não vale para cliente; não reenvia o que ficou **não visto**; não muda o texto de
nenhum aviso; não deixa o toque em Ver de um número soltar o aviso de outro.

### Status do dia (desde 30/10/2026, #1207)

As artes do Stories que o Marketing manda ao dono para ele postar no status do WhatsApp da empresa
chegam por aqui, como um aviso **Status do dia**, na mesma tabela. Na hora marcada na tela
Publicações do Marketing:

- **dentro das 24 h** (o dono falou com o número da empresa no último dia): chegam **as artes, na
  ordem, sem texto nenhum**, e só a última com a legenda, como ela é (com as quebras de linha). Legenda
  maior que 1.024 caracteres (o limite da legenda de uma imagem) vem inteira numa mensagem logo depois
  da última arte. Sai de graça: aparece **Enviado (texto)**;
- **fora das 24 h**: o mesmo "Você tem N aviso(s)… Ver"; o toque em **Ver** traz as artes.

Quem recebe é o destino do ajuste `status_do_dia_para`, que nasceu igual ao do aviso do plano (o dono).
O Status do dia **não tem modelo**: com a chave do porteiro desligada, ele só sai dentro das 24 h, e
fora delas fica com **Erro** ("janela de 24 h fechada e porteiro desligado").

### API externa recusando (desde 09/11/2026, #1337)

**Para que serve.** Quando um serviço de fora (Receita, SEFAZ, bancos, Focus, Clicksign…) para de
aceitar o que o AxiaGestão manda, você fica sabendo no WhatsApp em até 1h30, com o motivo e o número do
chamado que já nasceu. A mensagem começa com *"Aviso do AxiaGestão:"*, e o resto é o texto que o ERP
escreveu.

**Quem usa e quando.** O dono, ao receber. Quem cuida do sistema, para conferir nesta tabela se o aviso
saiu: ele aparece como **API externa recusando**.

**O caminho comum.**
1. O aviso chega como texto, se você falou com o número da empresa nas últimas 24 h. Se não falou,
   chega *"Você tem N aviso(s)"*, e o texto vem quando você toca **Ver**.
2. O chamado citado na mensagem já está na fila.
3. O detalhe fica no AxiaGestão, em Contabilidade → Manual legal → Mudanças de lei a tratar.

**O que significa cada sinal.**
- **Enviado**: saiu para o seu número.
- **Guardado**: espera o toque em Ver.
- **Não visto**: passaram 7 dias sem toque. O aviso não sai mais, e o ERP fica sabendo que não chegou.
- **Erro "Ninguém configurado para receber o aviso (ajuste integracoes_para)"**: a lista de quem recebe
  está vazia, nos ajustes do atendimento.

Quem recebe é o destino do ajuste `integracoes_para`, que nasceu só com o dono. O modelo
`aviso_integracao` está cadastrado, mas **não foi à Meta**: com a chave do porteiro ligada, ele não
precisa. Se um dia o porteiro for desligado, ele precisa ser aprovado antes. O comando é
`python -m backend.modelos_meta --propor --so aviso_integracao`.

**O que NÃO faz.**
- Não manda a mais ninguém além dos destinos do ajuste.
- Não repete: sai um aviso por episódio, e quem controla isso é o ERP.

**O aviso do painel da casa (#1434, 12/11/2026).** Mesmo caminho, outra origem: quando algo parou no
servidor e sobrou para o dono, a revisão do painel (AxiaSecurity) deixa o pedido numa pasta, e as
telas o mandam como *"Aviso do painel da casa: [CRÍTICO] …"*. Na aba de avisos aparece com o tipo
`painel_classe1`. Quem recebe é o ajuste `painel_para` (nasceu igual ao `integracoes_para`: só o
dono). O estado volta para a revisão em `C:\Dados\AxiaAtende\painel\`. Não depende do ERP: com a
ligação do ERP desligada, este canal continua. O modelo `aviso_painel` está só cadastrado, como o
`aviso_integracao`.
- Não avisa quando o serviço volta; isso fica no chamado, não no celular.
- Não conserta nada.

## 4.2 Chamados no WhatsApp (desde novembro de 2026, #1222)

A guia **Chamados** (até 02/12/2026, uma tabela no pé da página) mostra, dos últimos 30 dias, o que o chamado mandou à equipe e o que a
equipe respondeu: → saiu, ← voltou. "esperando" ainda não saiu (a pessoa não escreveu, ou a junção de
minutos); "esperando o Ver" espera o toque na reabertura; "no chamado" já entrou no ERP; "erro" diz o
motivo. O passo a passo de quem recebe está em [chamado-no-whatsapp.md](chamado-no-whatsapp.md).

## 4d. O material personalizado da revenda (desde 30/11/2026, #1620)

**Para que serve.** A revenda autorizada recebe o material com a marca dela **sem precisar aceitar
convite**: a primeira arte chega pronta na mensagem, e as outras num toque. Decisão do dono: o material
com a marca da revenda é apoio que ela espera, não marketing que fazemos com ela.

**Quem usa e quando.** O dono, quando aprova no AxiaMarketing uma peça ou um pacote com versão da
revenda. A revenda, quando a mensagem chega. O representante, que é citado na mensagem e recebe o
resumo do lote, como sempre.

**O caminho comum.**
1. O dono aprova o material no AxiaMarketing, como hoje.
2. Na janela do envio (dias úteis, 9h30 às 17h), a revenda recebe **uma** mensagem paga com a
   **primeira arte inteira** e o texto: *"Olá, Fulano! O seu material personalizado chegou, preparado
   com o apoio de Djeison. Veja como ficou a primeira arte. Toque em "Receber as demais" e mandamos as
   outras aqui na conversa."* — o nome é o do representante da revenda no ERP.
3. Ela toca **Receber as demais**, ou escreve qualquer coisa, e as outras artes chegam em seguida, de
   graça. Se não reagir, as demais saem na próxima vez que ela escrever ao número da empresa, **até 30
   dias** depois do envio.
4. Material de **uma arte só**: vai o mesmo texto, sem o convite ao toque e sem botão
   (`material_personalizado_arte_unica`). Nada fica pendente.
5. Nesta tela, a linha mostra **enviado**, **entregue** ou **lido**, e **voltou** quando a revenda tocar
   ou escrever. Quantas artes saíram não aparece mais aqui (#2279).

**A janela aberta continua** (#1267): a revenda que já aceitou e escreveu nas últimas 24 h recebe tudo
de graça, sem a mensagem paga, como antes.

**O que significa cada sinal.**
- **lido**, sem voltar: a primeira arte chegou e a revenda ainda não reagiu. Não é falha.
- **voltou**: a revenda tocou em Receber as demais ou escreveu, e as outras artes saíram.
- **não entregue**, com o erro 131049: a Meta barrou a mensagem pelo limite de marketing daquela
  pessoa. Nada foi cobrado e nada sai de novo sozinho.
- **enviado** com a resposta "Quero receber": a chave estava **desligada** na hora do envio, e foi o
  convite antigo (`pecas_da_revenda`).

**A chave.** `material.personalizado`, nos ajustes do atendimento, **nasceu desligada**. Desligada, o
material da revenda sai pelo convite de sempre. Liga e desliga **sem reiniciar** (janela elevada):

```powershell
cd C:\AxiaAtende
$env:AXIAATENDE_AMBIENTE = 'producao'; $env:AXIAATENDE_PROCESSO = 'recepcionista'
C:\AxiaAtende\.venv\Scripts\python.exe C:\AxiaAtende\scripts\material.py ver
C:\AxiaAtende\.venv\Scripts\python.exe C:\AxiaAtende\scripts\material.py ligar
C:\AxiaAtende\.venv\Scripts\python.exe C:\AxiaAtende\scripts\material.py desligar
```

`ligar` **recusa** enquanto o modelo `material_personalizado` não estiver **aprovado na Meta**, e
recusa também quando não consegue perguntar à Meta (diz por quê). A decisão é na hora de mandar: o
envio que já estava na fila quando a chave ligou sai pelo modelo novo.

**Pré-requisito.** Os dois modelos (`material_personalizado` e `material_personalizado_arte_unica`)
propostos à Meta pelo dono, como Marketing, e aprovados. O AxiaMarketing precisa pedir o modelo novo
para a revenda (#1621).

**O que NÃO faz.**
- Não manda todas as artes de uma vez sem a revenda reagir: só a primeira.
- Não tem botão para a revenda parar de receber: isso é a tela **Parceiras** (tirar a autorização) ou a
  marca "não enviar", com o dono.
- Não reenvia sozinho o que a Meta barrou.
- Não vale para o envio em massa a clientes e compradores, que continua em **arte única**.

## 4b. Quando o cliente que recebeu um envio escreve (#1189)

O cliente que recebeu um envio da carteira nos últimos 30 dias e escreve ao número da empresa **não
cai no menu geral**. Ele recebe:

> Obrigado pela mensagem!
>
> Quem cuida de você na Sementes Renascer é **Maicon**. Fale direto por aqui: https://wa.me/55…
>
> Se for outro assunto, escolha abaixo. **[Ver opções]**

As opções levam aos contatos de sempre: **Boleto e nota** (financeiro), **Carga e entrega**
(fretes), **Qualidade** e **Falar c/ a empresa** (o dono: assunto comercial de quem não quer o
representante, e reclamação).

- **Se ele escreve o assunto em vez de tocar**, a OlivIA lê o texto e propõe uma dessas quatro
  ("Entendi que você quer: … É isso?"). Reclamação ou cliente irritado vai a **Falar c/ a empresa**,
  qualquer que seja o assunto. Se a OlivIA não tiver certeza, ele vê as quatro opções.
- **A linha do representante sai uma vez por dia.** O texto sem assunto que chega depois dela, no
  mesmo dia, fica anotado na linha dele aqui na tela e não recebe resposta: do outro lado pode
  estar a resposta automática do WhatsApp Business do cliente.
- **A linha dele, aqui, passa a "voltou".** O que ele escreveu está na tela **Recepção** (desde
  02/12/2026, #2279, esta tela não mostra mais o texto).
- **Para desligar** (voltar ao menu geral para todos): ajuste `portao.ligado` = `false`, sem
  reiniciar.
- **Com a chave `olivia.carteira_sempre` ligada (#2129), o portão passa a ser a rede.** Quem é
  cliente no cadastro do ERP (sem ser equipe nem representante) e escreve texto fala com a OlivIA
  primeiro; esta linha e o menu só saem quando ela não consegue responder (a IA fora, um erro), e
  para quem recebeu envio mas **não** está no cadastro como cliente. Manual `olivia.md`, item 8a.

## 4c. Quando o responsável muda no ERP (desde 09/11/2026, #1285)

**Para que serve.** Quando um representante sai, ou um cliente muda de mão no ERP, os envios já
criados continuam apontando para quem atendia antes: o botão "Falar com meu atendimento", o aviso de
recusa, o resumo do lote e a frase "Quem cuida de você é…" que o cliente recebe ao escrever (§4b).
Cada envio guarda o responsável do dia em que nasceu. Este procedimento faz o atendimento seguir o
cadastro de hoje.

**Sozinho, com a chave ligada (desde 08/12/2026, #1288).** Na tela **Chaves**, grupo Envios e material, a
chave **"O responsável do envio segue o ERP"** nasce desligada. Ligada, o atendimento faz esta troca
sozinho todo dia, logo depois de ler o cadastro do ERP (ao subir o serviço e de hora em hora):

- muda só a linha em que o **WhatsApp** do responsável é diferente do de hoje; diferença só na grafia do
  nome não é troca;
- **não religa** a linha "sem responsável": pôr um cliente de volta na fila faz sair um convite, e isso
  continua sendo pelo procedimento abaixo, com alguém olhando;
- se a troca do dia passar de **40 linhas**, nada é gravado e você recebe um aviso no WhatsApp: troca desse
  tamanho se faz pelo procedimento abaixo;
- quando troca, você recebe um aviso dizendo quantas linhas e de quem para quem, e o nome do arquivo com os
  valores antigos (na pasta de logs do serviço das telas), que serve ao `--desfazer` de sempre;
- os resumos de lote guardados para o número antigo deixam de sair, como no procedimento manual.

O cadastro sem responsável na leitura do dia fica como está. Com a chave desligada, vale só o procedimento
manual, abaixo.

**Quem usa e quando.** Quem cuida do sistema, no dia em que o cadastro do ERP foi trocado, numa
janela elevada da máquina dos serviços. **Antes, o cadastro:** no ERP, Stakeholders → **Sem
responsável** não pode listar os clientes trocados — quem aparecer ali fica como está aqui. De
preferência fora das 9h30–17h de dia útil, para não cruzar com o lote do dia.

**O caminho comum.**

1. No AxiaMarketing, gerar a lista de hoje (a regra de quem é o responsável mora lá):

   ```powershell
   $env:AXIAMKT_AMBIENTE = 'producao'
   C:\AxiaMarketing\.venv\Scripts\python.exe C:\AxiaMarketing\scripts\responsaveis_de_hoje.py C:\Temp\responsaveis.csv
   ```

2. No AxiaAtende, ver o que mudaria (não grava nada):

   ```powershell
   $env:AXIAATENDE_AMBIENTE = 'producao'; $env:AXIAATENDE_PROCESSO = 'recepcionista'
   C:\AxiaAtende\.venv\Scripts\python.exe C:\AxiaAtende\scripts\reatribuir_responsavel.py C:\Temp\responsaveis.csv
   ```

3. Conferir a lista na tela: envio, cliente, de quem para quem.
4. Gravar: o mesmo comando com `--antes` (um arquivo **novo**, que é o que permite desfazer) e
   `--gravar`:

   ```powershell
   C:\AxiaAtende\.venv\Scripts\python.exe C:\AxiaAtende\scripts\reatribuir_responsavel.py C:\Temp\responsaveis.csv --antes C:\AxiaAtende\docs\medicoes\AAAA-MM-DD-antes.csv --gravar
   ```

5. Na tela Envios, guia Clientes, filtrar pelo responsável novo: as linhas aparecem com ele. Vale a partir do minuto
   seguinte, sem reiniciar nada.

**Para desfazer:** `... reatribuir_responsavel.py --desfazer C:\AxiaAtende\docs\medicoes\AAAA-MM-DD-antes.csv --gravar`
(sem `--gravar`, só conta o que devolveria).

**O que significa cada sinal.**

| Sinal | Quer dizer |
|---|---|
| `[muda]` | a linha será regravada com o responsável de hoje |
| `[volta à fila]` | estava **sem responsável** e agora tem: sai no próximo lote do envio, com as travas de sempre |
| `[fica fora: recusou antes / já recebeu esta peça / o número não é WhatsApp]` | ganhou responsável, mas não recebe, pelas travas de sempre |
| linha que não aparece | já bate com o ERP, ou é de envio concluído com convite há mais de 30 dias (histórico de quem mandou), ou o cliente não tem responsável no ERP hoje |
| `N resumo(s) guardado(s) do número antigo não saem mais` | os resumos do lote que esperavam o representante que saiu foram marcados como **não vistos**: não saem e não somem |
| `"antes" não se sobrescreve` | o arquivo de `--antes` já existe: use outro nome |

**Quais linhas entram.** A de envio que não está concluído (qualquer situação); a convidada nos
últimos 30 dias (é a janela da frase "Quem cuida de você"); e a de **comunicação direta** convidada
em qualquer data (o botão vive na mensagem).

**O que NÃO faz.** Não muda o cadastro do ERP (é lá que se corrige). Não reenvia nada a ninguém e não
cria envio. Não avisa o cliente de que trocou de atendente: a frase nova sai quando ele escrever de
novo. Não tira o número antigo da tela **Destinos** nem da agenda da casa: a agenda relê o ERP de
hora em hora, e a tela Destinos é à mão.

## 5. O que a tela NÃO faz

- **Não mostra o que o cliente escreveu nem a conversa:** isso é a **Recepção**.
- **Não mostra mais as horas de cada etapa** (enviado, entregue, lido, resposta), só a do último
  acontecimento, nem quantas imagens saíram (#2279). As horas continuam gravadas.
- **Não suspende um cliente só, nem uma rajada só:** é a campanha inteira, ou tudo (Segurar tudo).
- **A faixa é a de hoje,** não a do dia do envio.
- **Não mostra envios com mais de 180 dias.**

- **Suspender a campanha e Segurar tudo não seguram as imagens** de quem já tocou "Quero receber": quem pediu recebe.
  Também não seguram os avisos à equipe, os chamados no WhatsApp nem o Status do dia (#1169).
- **Não recusa nem apaga pedido do marketing:** com o Segurar tudo ligado, o pedido entra e fica suspenso.
- **Não desliga o envio do lado do marketing:** lá existe outra chave, e as duas valem juntas.

- **Não cria nem aprova envio:** o envio nasce e é aprovado em Publicações, no AxiaMarketing.
- **Não reenvia imagem depois de 24 horas** do "Quero receber": a Meta só deixa mensagem grátis
  dentro dessa janela.
- **Não avisa o responsável de quem quis receber:** só de quem recusou — e o **resumo do lote**, que
  diz quantos receberam, sem dizer quem respondeu o quê. *(Até 26/10/2026 o código mandava uma cópia
  de cada convite ao responsável, contra o que esta linha já dizia; o #1142 fez o código cumprir o
  manual.)*
- **Não manda nada ao dono nem ao corretor:** o resumo é só do representante (o corretor deixou de receber em 29/10/2026, #1197), e não vai ao dono nem quando ele é o representante da revenda no ERP (#1271).
- **Não paga mensagem para entregar o resumo do lote:** se o representante nunca escrever ao número da empresa, o resumo fica guardado (#1271). O **cliente de corretor** tem o dono como responsável desde 29/10/2026: o "fale direto" e o portão levam a ele, não ao corretor (vale para os envios criados daí em diante).
- **Não manda comunicação direta a quem nunca aceitou.**
- **Não avisa a volta de uma API externa** que tinha recusado, nem repete o aviso dela: um aviso por episódio, só ao dono (#1337).
- **Não preenche o responsável:** isso é no cadastro do cliente, no ERP (o mutirão). O que já está gravado nos envios segue o cadastro novo pelo procedimento da §4c (#1285), ou sozinho, todo dia, com a chave "O responsável do envio segue o ERP" ligada (#1288); sem um dos dois, cada envio continua com o responsável do dia em que nasceu.
- **Não tira ninguém do teto do mês por aqui:** o comprador no teto volta a receber no mês seguinte.
  A única passagem é a **peça a mais**, marcada pelo dono no Marketing, ao aprovar a peça.
