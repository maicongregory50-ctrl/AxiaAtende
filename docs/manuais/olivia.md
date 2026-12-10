# A OlivIA que conversa com quem é de fora — manual de uso

**Chamado:** #1520 · **Spec:** `C:\AxiaAtende\docs\specs\2026-11-14-a-olivia-anonima-fala.md`
· **O cliente da carteira no boletim:** #1754, `C:\AxiaAtende\docs\specs\2026-11-24-olivia-atende-a-carteira-no-boletim.md`
· **O cliente do cadastro fala sempre com ela:** #2129, `C:\AxiaAtende\docs\specs\2026-12-01-o-cliente-do-cadastro-fala-sempre-com-a-olivia.md`
· **Os fretes liberados:** #2128, `C:\AxiaAtende\docs\specs\2026-12-04-olivia-le-os-fretes-liberados.md`
· **A proposta de frete:** #2128 etapa 2, `C:\AxiaAtende\docs\specs\2026-12-04-olivia-colhe-a-proposta-de-frete.md`
· **O contato de logística:** #2520, `C:\AxiaAtende\docs\specs\2026-12-08-logistica-pela-olivia-degrau-1-a-transportadora.md`
· **Quem ela reconhece pelo cadastro:** #2543, `C:\AxiaAtende\docs\specs\2026-12-08-toda-conversa-comeca-confrontando-o-cadastro.md`
· **O pedido de venda ao comprador:** #1927, `C:\AxiaGestao\docs\specs\2026-12-09-enviar-pedido-ao-cliente-pelo-atende.md`
· **O produtor do anúncio de cooperantes:** #2594, `C:\AxiaAtende\docs\specs\2026-12-10-olivia-atende-o-produtor-do-anuncio-de-cooperantes.md`
· **Código:** `C:\AxiaAtende\backend\olivia.py`

## 1. Para que serve

Quem escreve ao WhatsApp da Renascer (49 3664 0121) e **não é da casa nem cliente da carteira** fala com
a OlivIA. O cliente da carteira fala com ela na conversa do boletim (#1754, item 8 do caminho comum):
quando toca *Quero saber mais* ou responde em até 7 dias. **Com a chave `olivia.carteira_sempre` ligada
(#2129), o cliente do cadastro fala sempre com ela**, com boletim ou sem (item 8a); com a chave
`olivia.confronta_cadastro` ligada (#2543), isso vale para o **comprador**: o financeiro, a entrega e o legal
do cliente começam pelo setor deles (item 8d). Ela entende o que a pessoa quer, responde **na língua dela** (português ou espanhol), reconhece
o que ela mandou (um currículo em PDF ou em **foto**, um comprovante) e a leva ao lugar certo: o botão do
setor, a vaga, a Fran. Ela fala da empresa **só o que está na base da empresa**
(`C:\AxiaAtende\docs\olivia\base-da-empresa.md`); o que não estiver lá, ela encaminha.

**O contato de logística** (#2520, item 8c) é o quarto modo dela: a transportadora marcada como Logística no
cadastro do ERP é reconhecida e atendida pelo frete que há com ela, e o que ela avisa vai a quem cuida de fretes.

**O produtor do anúncio de cooperantes** (#2594, item 8f): quem chega pelo anúncio de cooperantes, ou escreve que
quer multiplicar semente, faz três perguntas curtas com ela e a ficha vai a quem cuida da cooperação (a DJ).

**Quem ela reconhece pelo cadastro** (#2543, item 8d): com a chave `olivia.confronta_cadastro` ligada, toda
conversa começa conferindo o número na cópia do cadastro do ERP. Quem está lá é tratado pelo nome e pela empresa
e começa pelo setor do contato; quem recebe o encaminhamento ganha a ficha de quem é.

É o primeiro degrau da atendente que o dono descreveu. O cliente reconhecido pelo número e o cliente
autenticado são os próximos degraus, em chamados próprios.

## 2. Quem usa e quando

- **Qualquer pessoa de fora**, a qualquer hora: candidato a vaga, quem quer comprar, fornecedor, curioso.
- **O dono** escreve e corrige a base da empresa, e recebe o resumo do vigia nos dias em que há o que ver.
- **A Fran** recebe os currículos, agora também em foto (manual `trabalhe-conosco.md`).
- **Quem olha a Recepção** vê onde ela falou e quais conversas ficaram sem saída.
- **O cliente da carteira** (o contato comprador ou o técnico), nos 7 dias seguintes a um boletim com o
  botão *Quero saber mais* (#1754); e, com `olivia.carteira_sempre` ligada, **o contato de qualquer cliente
  do cadastro**, a qualquer hora em que escrever (#2129). Com `olivia.confronta_cadastro` ligada (#2543),
  só o contato de **relacionamento** (o comprador) ou sem finalidade cadastrada; os outros, item 8d.
- **O contato do cliente ou do fornecedor que não compra** (o financeiro, quem assina e recebe, o legal), com
  `olivia.confronta_cadastro` ligada: é reconhecido e levado ao setor dele (#2543).
- **O representante** que cuida do cliente, que recebe no WhatsApp a ficha de interesse.
- **O contato de logística** de uma transportadora (ou de um produtor ou fornecedor), quando quer cotar uma
  carga, saber onde coletar ou entregar, ou avisar o que aconteceu no caminho (#2520).
- **Quem cuida de fretes**, que recebe a ficha do que o contato de logística avisou; e **quem mantém o
  cadastro** no ERP: é marcar o contato como Logística que faz a pessoa ser reconhecida.

## 3. O caminho comum

1. A pessoa escreve (*"estão precisando pra trabalhar?"*, *"¡Hola! quiero más información"*) ou manda
   uma foto do currículo.
2. A OlivIA responde em uma a três frases, pergunta o que falta, ou oferece os **botões** do menu quando
   o assunto é de um setor (financeiro, frete, comprar, fornecedor). O contato de quem atende sai **sempre
   pelo botão**, da tela Destinos — nunca escrito por ela.
3. Currículo (PDF ou foto): ela confere o que é, encaminha à Fran (para a vaga que a pessoa disse, ou ao
   banco de currículos) e diz que a equipe vai analisar, sem prometer retorno nem prazo. A foto vai **sem
   pré-triagem**: a Fran olha.
   **Boleto em PDF** (#1952), com a chave `boletos.receber` ligada: o PDF de quem é de fora **não passa
   por ela**. O sistema responde *"Recebi o arquivo, estou conferindo"*, leva o arquivo ao ERP (antivírus
   e leitura por conta, sem IA) e, sendo boleto, confirma com o valor e o vencimento; o boleto vai à caixa
   **Boletos recebidos** do ERP (manual `C:\AxiaGestao\docs\manuais\boletos-recebidos.md`). Não sendo
   boleto (uma nota, um currículo fora da conversa da vaga), ou se o ERP não responder em 10 minutos, a
   mensagem volta para ela como antes. Com a chave ligada ela também diz, a quem quer mandar boleto, que
   pode mandar o PDF ali. Até 5 PDFs por número por dia e 10 MB cada.
   **Chave desligada** (é como está desde 08/12/2026, #2528): **documento de fornecedor não é recebido por
   ali**. A quem manda ou quer mandar nota fiscal, boleto, ordem de serviço ou comprovante (arquivo, foto
   ou link), ela diz uma vez que o número não recebe documentos, que o que foi enviado não é considerado
   recebido nem dá ciência à empresa, que notas e boletos chegam pelos sistemas oficiais, e que para tratar
   do documento ou regularizar o cadastro é preciso falar com o Financeiro, já com o botão do Financeiro.
   Se a pessoa insistir, ela repete em uma frase, sem botões.
4. **Áudio** (etapa B, D10, 16/11/2026), com a chave `audio.de_fora` ligada: a pessoa fala, e nada chega
   na hora; o áudio é transcrito **aqui no servidor** (o som não sai da máquina, em português ou espanhol)
   e a OlivIA responde ao que a pessoa falou, alguns segundos depois. Se não deu para ouvir (áudio ruim,
   longo demais, mudo), ela diz que não conseguiu ouvir e pede para escrever ou mandar de novo. O áudio
   da equipe passa na frente na fila, e cada número tem um teto de 6 áudios em 24 h; acima disso, ou com
   a chave desligada, vale a linha fixa de quem não lê áudio.
5. Se a conversa **travar**, ela muda de abordagem. Se a pessoa **repetir a mensagem ou disser *"não é
   isso"*** de novo depois disso, ela manda o **menu** e para de falar naquela conversa: dali em diante, é o
   menu de sempre. Cinco respostas dela sem a conversa andar (sem toque, currículo ou opção escolhida) só a
   fazem mudar de abordagem, **nunca** mandam o menu (dono, 16/11/2026: o candidato que ia mandar o
   currículo à noite recebeu o menu no meio de uma conversa boa). **Na conversa de vaga** (#1543,
   17/11/2026) a contagem de respostas não vale, e um segundo "Sim" ou "Ok" não conta como mensagem
   repetida: ali perguntar e ouvir resposta é a conversa andando. Só *"não é isso"* e a repetição de uma
   mensagem de mais de três palavras a fazem mudar de abordagem. **Na conversa de quem quer comprar**
   (#1784, 24/11/2026), com a chave da venda ligada, vale o mesmo: responder por texto é a conversa
   andando, e um segundo "Sim" não manda o menu.
   **Ela espera a pessoa terminar de escrever** (#1929, 26/11/2026): a resposta a um texto digitado sai uns
   5 segundos depois da mensagem, e quem manda várias em seguida ("Olá!", "Boa tarde", "queria saber…")
   recebe **uma** resposta, à última, que leu todas. Toque em botão, foto, PDF e áudio não esperam.
   **Ela não repete o botão**: a opção que já está na tela, sem toque, não sai de novo; ela diz que é só
   tocar em Sim, ou responde ao que a pessoa disse.
   **Mensagem com link**: ela não abre links. No meio de uma conversa, diz que links não são tratados neste
   canal e pergunta se a pessoa quer falar com alguém. A mensagem que é **só um link**, de quem não está em
   conversa, recebe uma linha fixa uma vez em 24 horas e, nas seguintes, nada.
   Ela escreve **curto**: no máximo duas frases por mensagem, uma pergunta por vez. Quando a pessoa manda
   o currículo sem dizer a vaga, ela pergunta qual antes de encaminhar, e encaminha o arquivo que já veio.
6. **A conversa da vaga** (#1525), com a chave `olivia.conduz_vaga` ligada: quem chega pelo anúncio ou
   toca *Trabalhe conosco* fala com ela desde a primeira mensagem (o fluxo fixo vira reserva). Ela diz a
   vaga, pergunta se a pessoa tem currículo e, na vaga que aceita ficha, faz as cinco perguntas da **ficha
   de contato** depois do aviso de cadastro. Na vaga de currículo obrigatório, diz que o currículo é
   indispensável (pode ser foto) e oferece a vaga de ficha, se houver. Recebida a ficha ou o currículo,
   oferece uma vez a visita à empresa. Quem para no meio, ou nem começa, recebe **um** toque só, dentro das
   24 horas, **e só à noite, às 20h** (#1543; dono, 17/11/2026: de dia a pessoa está no trabalho). Às 20h
   sai o toque de quem está há duas horas ou mais sem escrever. Entre 18h e 20h só sai o de quem a janela
   de 24 horas fecharia antes das 20h (quem escreveu entre 18h e 20h da véspera). Depois das 21h e durante
   o dia nada sai: o toque espera a noite seguinte. Ele vai na língua em que a conversa correu e fala da vaga que a pessoa disse,
   mesmo que tenha sido na conversa anterior. **Na conversa de vaga ela não oferece o botão *Trabalhe
   conosco***: quem atende a vaga é ela; o que não sabe (as tarefas, pagamento), diz que a equipe explica
   no contato. O detalhe está no manual `trabalhe-conosco.md`, seção 6. Ela fala dos **benefícios** que o
   cadastro da vaga traz, nunca de valor, e, quando existir o arquivo da vaga em
   `C:\AxiaAtende\docs\olivia\funcoes\`, do que a função faz (`LEIAME.md` ali).
   **A conversa de quem quer comprar** (#1589), com a chave `olivia.conduz_venda` ligada: ela só
   **recebe e direciona** (dono, 18/11/2026). Diz "temos" ou "não temos" (seção *Temos e não temos* da
   base), sem descrever o produto, e oferece indicar o representante da região. Pergunta com quem fala
   quando o nome não aparece no perfil. Aceita a indicação, pergunta **só o que falta** para escolher quem
   atende: se é produtor, revenda ou corretor, e o estado. Não pergunta cidade nem quantidade. Então
   **apresenta quem atende pelo nome** e o cartão sai logo depois, sem o botão "Sim". Pergunta técnica ela
   responde no básico, pela base, só se a pessoa perguntar; se a conversa aprofunda, diz que o
   representante sabe mais e o indica. Em dúvida, manda os botões de sempre. Não fala de preço, estoque
   nem prazo e não diz que vai fazer cotação. Fora do piloto abaixo, não avisa o representante: quem chama
   é a pessoa, pelo cartão. **O cartão nunca sai sem apresentação** (#1660): se ela não disser a frase, o
   sistema manda "Na sua região quem atende é o nosso consultor Fulano. Segue o contato dele." antes do
   cartão. Desligada a chave, quem quer comprar recebe os botões do Comercial, como antes. Liga e desliga
   sem restart: `scripts\olivia.py ligar-venda` e `desligar-venda`.
   **O piloto do produtor rural** (#1660), com a chave `olivia.qualifica_produtor` ligada (só vale com a
   da venda): para o **produtor rural de SC e do RS**, ela faz quatro perguntas rápidas **antes** do
   cartão, e **quem atende a região recebe no próprio WhatsApp a ficha da conversa**. Revenda, corretor e
   produtor de outro estado seguem como acima.
   - **Para que serve.** O consultor atende sabendo do que o produtor precisa, em vez de receber um
     contato vazio.
   - **Quem usa e quando.** O consultor da região (no piloto, o dono), toda vez que a OlivIA fecha uma
     conversa com um produtor desses estados. Não há tela: tudo chega no WhatsApp.
   - **O caminho comum.**
     1. Ela pede licença ("posso te fazer quatro perguntas rápidas?") e pergunta, uma por mensagem, só o
        que ainda não foi dito: qual semente e para quê; a área ou a quantidade; quando planta; o município.
     2. Chega no seu WhatsApp, do número da empresa, a mensagem **"Lead da OlivIA"** com o nome do produtor,
        o que ele procura e para quê, a área ou a quantidade, quando planta, o município, duas linhas de
        resumo e o link para conversar com ele.
     3. Ela diz ao produtor que você está recebendo o resumo, e o seu cartão sai logo depois. Ele pode te
        chamar antes de você chamar.
     4. Toque no link e atenda. Depois, conte na sessão como foi (um print serve): é com isso que as
        próximas etapas são desenhadas.
   - **Quem recebe** a ficha e o cartão é o destino da folha *Comercial › Produtor rural › SC* (ou *RS*) na
     tela **Destinos**. Trocar o destino ali troca quem recebe a ficha.
8. **O cliente da carteira no boletim** (#1754), com a chave `olivia.atende_carteira` ligada.
   - **Para que serve.** Fazer do boletim uma conversa: quem recebe e quer saber mais é atendido na hora,
     pelo nome, recebe o material completo, e quem cuida dele fica sabendo quem se interessou e por quê.
   - **O caminho comum.**
     1. O cliente toca *Quero saber mais* no boletim (ou escreve em resposta, em até 7 dias).
     2. Quem tocou recebe, do sistema e sem fala dela, o cumprimento pelo nome, as imagens do material
        completo e o **texto da parceria**, como o dono o aprovou
        (`C:\AxiaAtende\docs\olivia\parceria-da-carteira.md`). Quem escreveu é recebido por ela, que
        oferece o material.
     3. Ele conversa com a OlivIA. Se disser em que culturas tem interesse, ela anota **qualquer cultura da
        linha da Renascer**, não só as do boletim. O que ele pedir fora da linha (soja, por exemplo) também
        vai, com as palavras dele. **Ela nunca diz que não pode anotar** (emenda de 25/11/2026). A lista da
        linha se vê e se troca, sem reiniciar, com
        `C:\AxiaAtende\.venv\Scripts\python.exe C:\AxiaAtende\scripts\olivia.py linha` (para trocar:
        `linha "Aveia preta;Centeio;..."`).
     4. **Quem cuida do cliente recebe a ficha** no WhatsApp, do número da empresa: *"Interesse no boletim"*,
        com o cliente, quem falou (comprador ou técnico), as culturas, o que ele escreveu e o link para
        conversar. Cada cultura vem marcada **(do boletim)** ou **(fora do boletim)**, e o pedido fora da
        linha vem entre aspas, **(fora da linha)**. Se o cliente indicar mais coisa depois, chega outra
        ficha, **atualizada**. É o responsável **da linha do envio**, o mesmo que já recebe o resumo do lote.
     5. O interesse aparece no **Relacionamento** do cliente, no ERP: *"Quis saber mais. Interesse: …"*.
   - **O que ela sabe dele:** o primeiro nome, o nome do cadastro, se é o comprador ou o técnico, quem cuida
     dele, as culturas que o boletim destaca e a lista da linha. Não sabe faturamento, pedidos nem histórico.
   - **O que ela faz:** manda o material completo, anota o interesse, passa o contato de quem cuida dele
     (quem pede uma pessoa recebe na hora), oferece as opções do cliente (boleto, carga, qualidade, falar
     com a empresa) e encerra.
   - Ela se apresenta pelo nome e não diz por conta própria que é uma inteligência artificial; **se
     perguntarem, responde na mesma mensagem** que é a OlivIA, assistente virtual da Renascer.
8a. **O cliente do cadastro fala sempre com ela** (#2129), com a chave `olivia.carteira_sempre` ligada (que
   só vale com a da carteira, `olivia.atende_carteira`, e o texto da parceria aprovado).
   - **Para que serve.** O cliente que escreve ao número da empresa é reconhecido e atendido como cliente:
     tira a dúvida simples na hora e chega a quem cuida dele já com o assunto dito. Sem isso ele recebia o
     menu do cliente, ou era tratado como desconhecido (*"você é produtor, revenda ou corretor?"*).
   - **Quem entra.** O número que está na agenda do ERP como **cliente**, sem ser **equipe** nem
     **representante** em nenhum cadastro, e que escreve **texto** (o áudio transcrito conta). Com a chave
     `olivia.confronta_cadastro` ligada (#2543), **só o contato de relacionamento** (ou sem finalidade
     cadastrada): o do financeiro, da entrega e do legal começa pelo setor dele (item 8d). Quem recebeu
     um boletim com *Quero saber mais* nos últimos 7 dias continua na conversa do boletim (item 8). O toque,
     a foto e o arquivo seguem o caminho de sempre, e quem já está em outra conversa continua nela.
   - **O caminho comum.**
     1. O cliente escreve.
     2. A OlivIA responde pelo nome, tira a dúvida que estiver na base (inclusive o básico técnico de
        produto), ou pergunta o que falta.
     3. Se ele disser o que quer comprar, ela anota e **quem cuida dele recebe a ficha**: *"Interesse de
        cliente da carteira"*.
     4. Se o assunto for carga, boleto, nota ou qualidade, ela oferece a opção do cliente.
     5. Se ele pedir uma pessoa, recebe na hora o contato de quem cuida dele.
   - **Quem cuida dele**, nesta ordem: o responsável que a agenda do ERP trouxer (quando o ERP passar a
     mandar, #2133); o da linha de envio mais recente daquele número; e, sem nenhum, **o destino de "Falar
     com a empresa"** da tela Destinos (provisório até o #2133). Nesse caso ela fala da *nossa equipe
     comercial*, sem nome de pessoa, e a ficha e o contato vão a esse destino.
   - **O que ela sabe dele:** o primeiro nome do contato (ou do cadastro), o nome do cadastro, o setor do
     contato (comercial ou financeiro) e quem cuida dele. O número que está **em várias unidades do mesmo
     grupo** (a mesma raiz de CNPJ no ERP), com a chave `olivia.reconhece_grupo` ligada (#2163), é tratado
     pelo **nome do grupo**: ela sabe por quantas unidades ele fala, e a ficha diz *"<grupo> (N unidades;
     código …)"*, com o nome de cada unidade quando são até cinco. O número em cadastros de **grupos
     diferentes** (pessoa e empresa, duas empresas do mesmo dono, pessoas da família no mesmo número) é
     atendido como cliente, sem dizer de qual: a ficha diz *"cadastro não identificado"* e leva o número.
   - **Quem quer vender** (o fornecedor que também é cliente vindo oferecer produto ou frete): ela não anota
     interesse; diz que a oferta fica com a empresa e oferece *Falar com a empresa*.
   - **O portão vira a rede:** se ela não responder (a IA fora, um erro antes da primeira fala), quem
     recebeu envio nos últimos 30 dias recebe a linha do representante e o menu do cliente, como antes.
   - **Não vai ao Relacionamento do ERP** nesta etapa: o interesse de quem não veio pelo boletim fica na
     ficha e na conversa.
8a-2. **O que ela sabe e diz da safra** (#2162, 01/12/2026), nas conversas dos itens 8 e 8a. Vem de dois
   arquivos, que ela relê sozinha quando mudam, **sem reiniciar nada**:
   - `C:\AxiaAtende\docs\olivia\parceria-da-carteira.md`: o texto que o sistema manda logo depois do toque
     em "Quero saber mais". Quem escreve é o dono; sem a situação APROVADO o atendimento da carteira desliga.
   - `C:\AxiaAtende\docs\olivia\boletim-de-safra.md`: o que o boletim da vez diz, página a página
     (disponibilidade por cultura, qualidade, planejamento e as condições com data). É **só com isto** que
     ela fala de disponibilidade e de qualidade. **Boletim novo, troque o texto entre as marcas.** Em
     rascunho, ou sem o arquivo, ela sabe só o texto da parceria.
   Depois do toque ela oferece duas coisas, e o cliente escolhe: conhecer a situação da safra, cultura a
   cultura, ou organizar o planejamento do próximo inverno a partir do que ele comprou (o relatório do item
   8b, se a chave estiver ligada; senão, o contato de quem cuida dele).
   **O que ela não diz:** que a safra veio curta, que vai faltar ou que a casa segura estoque; reserva ou
   volume garantido; como o volume limitado é dividido; comparação com outros fornecedores; preço, condição
   ou prazo de pagamento (da condição com data ela diz só o que o boletim diz, e não a usa como ameaça);
   análise concluída onde o boletim não diz; safra anterior. Isso é instrução ao modelo, não trava: confere-se
   lendo as conversas. **O arquivo do boletim envelhece:** a disponibilidade muda e ele só muda à mão.
   **Desde o #2169 (02/12/2026) há o caminho sem cópia à mão, atrás da chave `olivia.textos_do_envio`**
   (nasce desligada; com ela desligada vale tudo o que está acima). Ligada, os dois textos não vêm mais dos
   arquivos: vêm **da própria peça aprovada na Agenda do Marketing**. Ao aprovar a onda com dia e hora, o
   dono congela o texto de cada arte (o que o script da peça grava ao lado da imagem) e o texto da parceria
   (escrito na Criação), e o Marketing manda os dois para cá, com a lista prevista daquela onda. Ela trata
   cada pessoa por um de três casos:
   - **A, recebeu uma onda:** sabe o texto da peça **que ela recebeu** e a parceria daquela onda; pode
     dizer "no boletim que te mandamos";
   - **B, está na lista de uma onda aprovada que ainda não saiu:** sabe o conteúdo e a parceria dessa onda,
     fala da situação da safra e **não promete** que a pessoa vai receber (a lista muda até o disparo);
   - **C, nenhum dos dois:** não fala do boletim nem das condições da carteira; fica em quem cuida dela, na
     ficha e no relatório.
   Depois do envio, **só a parceria se corrige** (na Publicação, "Corrigir o texto da parceria"; vale na
   hora para quem recebeu aquela onda). As páginas não se corrigem: elas são a arte. Para conferir o que ela
   saberia de um número, sem mudar nada: `scripts\olivia.py fatos 5549...` (diz o caso e os dois textos).
8b. **O relatório de produtos** (#2147), com a chave `olivia.envia_relatorio` ligada, nas conversas dos
   itens 8 e 8a.
   - **Para que serve.** O cliente recebe, na própria conversa, o resumo do que comprou nas últimas safras,
     sem esperar alguém montar e mandar. Serve para abrir a conversa da safra com o número na mão.
   - **Quem recebe.** O cliente da carteira cujo número está em **um único cadastro** de cliente e, com a
     chave `olivia.reconhece_grupo` ligada (#2163), também o que está em **várias unidades do mesmo grupo**.
     Qualquer contato do cadastro serve (comercial ou financeiro). **Quem decide o que cada número recebe é
     o cadastro do ERP:** o comprador cadastrado em todas as unidades recebe o grupo; o gerente cadastrado em
     uma unidade recebe a dele; quem está em 12 de 19 recebe as 12.
   - **O caminho comum.**
     1. Quando o assunto é compra, planejamento de safra ou o que ele comprou antes, ou ao fechar uma
        conversa em que anotou interesse, a OlivIA oferece o relatório, uma vez.
     2. O cliente aceita.
     3. Ela diz que o arquivo chega em instantes.
     4. Em um ou dois minutos chega o PDF na conversa, com a legenda *"Relatório de produtos · <cliente>"*
        (o nome do grupo, quando ele fala por várias unidades).
     5. Quem cuida do cliente recebe a ficha de novo, dizendo que o relatório foi enviado, e o ERP mostra o
        envio no Relacionamento do cliente.
   - **O arquivo**, com a chave `olivia.reconhece_grupo` ligada (#2163), cobre **só as unidades em que o
     número de quem pediu está cadastrado**: o ERP confere na hora do pedido, então contato acrescentado no
     ERP vale para o relatório no mesmo minuto (para ela reconhecer o grupo, em até uma hora, depois da
     leitura seguinte do cadastro). Com a chave desligada, é o PDF do **grupo** inteiro do cliente (todas as unidades do
     mesmo CNPJ), como o ERP gera em Relacionamento › Análise.
     O atendimento não lê nem muda o conteúdo, e **o PDF não vai à IA**. Ele passa minutos no disco e é
     apagado depois do envio (em 24 h em qualquer caso).
8c. **O contato de logística** (#2520, desde 08/12/2026), com a chave `olivia.atende_logistica` ligada (tela
   **Chaves**, grupo OlivIA, "Atende o contato de logística"; nasce desligada). A transportadora que tem frete
   com a empresa fala com o número fixo e é reconhecida: não precisa dizer quem é, recebe o que precisa para
   coletar ou entregar, e o que ela avisa chega a quem cuida de fretes com a carga identificada.
   1. No ERP, alguém marca o contato da transportadora como **Logística**, na ficha do cadastro (#2521). É
      essa marca que valida o número: sem ela, ninguém é reconhecido.
   2. Em até uma hora, o atendimento passa a reconhecer aquele número (a agenda do cadastro é lida de hora em
      hora desde 08/12/2026).
   3. O contato escreve ao número da empresa.
   4. A OlivIA o trata pelo nome e sabe a transportadora e o frete que há com ela. O que ela pode dizer
      depende do frete, que vem do ERP, e não da conversa:
      - **nenhum frete com esta transportadora:** as cargas liberadas para cotação, como no item dos fretes
        liberados, e ela colhe a proposta (com a chave da proposta de frete ligada);
      - **frete contratado, ainda não em rota:** o mesmo, **mais a outra ponta**: quem é e onde é a coleta ou
        a entrega, e a data;
      - **frete em rota:** o mesmo, e ela recebe o que ele traz (chegada, atraso, nota em mãos, problema).
      - **na entrega, o rastreamento por entrega** (dono, 08/12/2026): quais clientes da carga já receberam
        (o cliente assinou o recebimento da nota) e quais estão sem confirmação, o mesmo "1 de 2 entregues" da
        tela de Fretes. "Sem confirmação" não é "não entregou": se ele diz que entregou, ela registra o aviso.
        O financeiro da carga fica fora: ela não fala de pagamento do frete.
      - **a regra do saldo do frete** (dono, 08/12/2026). Ela não vê valor nem título: conhece a regra. O saldo
        é liberado com a **última assinatura**: quando o último cliente da carga assina o recebimento (assinatura
        eletrônica, pelo link no WhatsApp dele), o sistema conclui o frete sozinho, o financeiro recebe a
        informação e o saldo entra nos pagamentos do dia. Por isso:
        - **cobrou o saldo e falta assinatura:** ela diz qual cliente ainda não assinou e que o saldo é liberado
          quando ele assinar o recebimento, pelo link no WhatsApp dele. Diz o que falta, sem indicar quem deve
          cobrar: quem escreve pode ser o próprio motorista (dono, 08/12/2026);
        - **frete concluído** (finalizado nos últimos 7 dias, ou todas as entregas assinadas): ela diz que já
          identificou, que o financeiro já recebeu e que o saldo segue nos pagamentos do dia, o mais breve
          possível;
        - **voltou cobrando depois**, ou o frete já não aparece para ela: a logística encerrou a parte dela, e ela
          entrega o contato do **Financeiro** (o botão Financeiro › Financeiro da tela Destinos).
   5. **O documento é online:** ela confere, não recebe. Para cada frete, sabe se o **CT-e** daquele frete e,
      na coleta, a **nota do produtor** daquela carga já chegaram ao ERP pela Sefaz. Responde "já vi aqui"
      (com o número) ou "ainda não apareceu; aparece assim que a Sefaz liberar". O arquivo que ele mandar na
      conversa **não é baixado**: ela diz que, por segurança, não recebe documento por ali. Boleto também
      não: ela pede que vá ao financeiro.
   6. O que ele avisa vira **ficha** a quem cuida de fretes (o destino do botão de Fretes, tela **Destinos**):
      quem é, de qual transportadora, de qual carga, e o que disse, com as palavras dele. Na janela de 24 h de
      quem recebe, como texto; fora dela, pelo modelo do resumo. Coisa nova na mesma conversa sai de novo,
      marcada "(atualizada)".
   7. **O contato de produtor ou de fornecedor** marcado como Logística é reconhecido do mesmo jeito, e
      atendido em "recebe e encaminha": ela não tem dado de frete dele nesta etapa, anota o que ele trouxe e
      leva a ficha a quem cuida de fretes.
   8. **O contato da outra ponta** (pronto, e desligado): com a chave "Passa o contato da outra ponta"
      (`olivia.logistica_passa_contato`) também ligada, e **só para frete contratado ou em rota com aquela
      transportadora**, ela entrega o cartão de contato de quem trata da carga na outra ponta (o contato de
      Logística do produtor, na coleta; o de Assinatura e entrega do cliente, na entrega). O cartão sai pelo
      sistema, depois da frase dela: o número nunca passa pela IA nem aparece no texto. Sem contato
      cadastrado na outra ponta, ela diz isso e leva o pedido a quem cuida de fretes.
   **Quem é da casa** continua no modo da casa. O contato de logística de transportadora que **também é
   cliente** fica na logística. O **motorista autônomo sem cadastro** continua sendo atendido como quem é de
   fora (com os fretes liberados).
8d. **Quem ela reconhece pelo cadastro** (#2543), com a chave `olivia.confronta_cadastro` ligada (tela
   **Chaves**, grupo OlivIA, "Confronta o cadastro no começo da conversa"; nasce desligada, e **ligar é do
   dono**).
   - **Para que serve.** Ela não trata como desconhecido quem a casa já conhece, e não trata o financeiro de um
     cliente como quem compra semente. *"É o comprador da Bortoluzzi, cliente A+; é o financeiro da
     Renovagro."*
   - **Como funciona.** Na primeira mensagem, o sistema procura o número na cópia do cadastro do ERP (lida de
     hora em hora; ninguém consulta o ERP na hora da conversa) e monta a ficha: a empresa, os papéis, o nome do
     contato, as finalidades marcadas no ERP, a faixa, quem cuida dele e a campanha que ele recebeu nos últimos
     7 dias. **Quem decide quem a pessoa é é o sistema, não a OlivIA.**
   - **Por onde ela começa, pela finalidade do contato no ERP:**

     | Quem escreve | Como ela começa |
     |---|---|
     | Da casa (equipe, representante) | o modo da casa, como antes |
     | Contato de logística | o modo logística (item 8c), como antes |
     | **Relacionamento** (o comprador), também quando tem outras finalidades, e o cliente sem finalidade cadastrada | a conversa do cliente (itens 8 e 8a), como antes |
     | **Fiscal e financeiro** | cumprimenta pelo nome e pela empresa e oferece o **Financeiro**; não pergunta se é produtor ou empresa, nem o nome, nem a cidade |
     | **Assinatura e entrega** ou **legal**, sem outra | cumprimenta pelo nome e pela empresa e pergunta em que pode ajudar |
     | Só **fornecedor**, sem ser cliente | cumprimenta e leva ao setor do assunto; as regras do fornecedor e do documento continuam |
     | Número em cadastros de **empresas diferentes** | cumprimenta só pelo nome do contato, **não diz empresa** e pergunta por qual está falando |
     | Fora do cadastro | como quem é de fora, como antes |

     Quem recebeu um boletim com *Quero saber mais* nos últimos 7 dias continua na conversa do boletim (item 8),
     e o botão continua; a ficha só acrescenta qual campanha foi e quando, para ela ler se a pessoa volta por ela
     ou por outro assunto.
   - **O ponto de partida não prende.** Em qualquer caso a pessoa pode pedir outro setor (*"o financeiro me
     pediu para falar com o financeiro de vocês"*): ela encaminha.
   - **O que ela diz e o que não diz.** Diz o nome e a empresa. **Não** recita o cadastro, **não** diz a faixa,
     **não** informa valor e **não** manda documento por ter reconhecido a pessoa. A faixa chega a ela e à ficha
     de quem recebe, nunca à pessoa: a fala que a disser é trocada e conta como *Frase recusada: faixa*.
   - **Quem recebe o encaminhamento ganha a ficha "Quem está chegando"** no WhatsApp, antes do cartão: o
     contato, o cadastro (com o código), o papel, a finalidade, a faixa e quem cuida dele. Fora das 24 h, numa
     linha só (*"Resumo da OlivIA: Reconhecido pelo cadastro: …"*).
   - **Quando a pessoa diz ser outra** (*"não sou mais o fulano, assumi o lugar dele"*), ela aceita, passa a
     tratá-la pelo nome dito e **não mexe no cadastro**. A ficha leva a linha **"Cadastro a conferir: o contato
     no ERP é X; a pessoa diz ser Y"**. Se a conversa terminar sem ir a um setor, a Recepção mostra o selo
     **cadastro a conferir** (manual `recepcao.md`). Nos dois casos, **o que fazer é corrigir o contato no ERP**;
     a mudança vale na conversa seguinte, depois da próxima leitura de hora em hora.
   - **Desligada a chave**, tudo é como antes: o cliente do cadastro é atendido como comprador (item 8a) e quem
     está no cadastro sem ser cliente é tratado como de fora.
8e. **O comprador que responde ao pedido de venda** (#1927), com a chave `pedido.envio_ao_comprador` ligada
   (aba **Chaves**, grupo Envios e material; nasce desligada) e a da carteira (`olivia.atende_carteira`).
   - **De onde vem.** No ERP, na lista de Pedidos de Venda, quem cuida dos pedidos aperta o botão do WhatsApp.
     As telas trazem o pedido (o PDF, a página em imagem e um resumo) a cada minuto, e o recepcionista manda ao
     comprador: *"Olá, João! Segue o pedido PED-… da Sementes Renascer, de 09/12/2026. Situação: aprovado.
     Qualquer dúvida sobre o pedido, é só responder por aqui."* Com a chave `pedido.com_imagem` ligada (aba
     **Chaves**, nasce desligada), vai o modelo `pedido_de_venda_imagem`: a página do pedido em imagem, aberta na
     conversa, e o botão **Receber o PDF**, cujo toque manda o arquivo na hora (só a quem recebeu aquele pedido).
     Desligada, ou sem a imagem, vai o `pedido_de_venda` (o PDF no cabeçalho, que chega como cartão fechado). O
     estado (saiu, entregue, lido, não saiu) volta ao ERP, que o mostra debaixo do número do pedido.
   - **Quem entra.** Quem recebeu um pedido nos **últimos 7 dias** e escreve texto, desde que seja cliente do
     cadastro (item 8a), mesmo com `olivia.carteira_sempre` desligada. Quem recebeu um boletim com *Quero saber
     mais* nos 7 dias continua na conversa do boletim (item 8).
   - **O que ela sabe a mais.** O resumo DESTE pedido: número, data, situação, produtos com quantidade, preço e
     total, condição de pagamento, entrega prevista e frete. **Quem cuida dele passa a ser o vendedor do
     pedido**, e é a ele que vão a ficha e o contato.
   - **O que ela faz.** Responde a dúvida sobre o pedido com as palavras dela, **sem repetir número do pedido,
     quantidade nem valor** (o filtro de saída recusa, e os números estão no PDF que ele recebeu). Se ele quiser
     **mudar** algo (quantidade, produto, prazo, entrega, preço, cancelar), ela não muda nem promete: usa
     `avisar_mudanca_no_pedido`, e o vendedor recebe no WhatsApp a ficha *"Pedido PED-…: o comprador quer
     mudar"*, com o que ele pediu, o que escreveu e o link para conversar. Só diz que avisou depois de a ficha
     sair.
   - **Como desligar.** A chave `pedido.envio_ao_comprador` na aba **Chaves**, sem restart: nenhum pedido novo
     sai, o que o ERP pediu e não saiu fica parado, e em 7 dias nenhuma conversa tem pedido. No ERP, a chave
     *Pedido vai ao comprador* (painel Chaves e serviços) esconde o botão.
   - **Pré-requisito.** O modelo `pedido_de_venda` aprovado na Meta (proposto com `python -m backend.modelos_meta --propor
     --so pedido_de_venda --documento <um PDF de pedido>`). Sem a aprovação, o envio sai como **não saiu** com o motivo da Meta.
     Para a imagem, o `pedido_de_venda_imagem` aprovado (`--propor --so pedido_de_venda_imagem --imagem <um JPG de
     pedido>`) **antes** de ligar `pedido.com_imagem`.

8f. **O produtor do anúncio de cooperantes** (#2594, desde 10/12/2026), com a chave `olivia.atende_cooperante`
   ligada (tela **Chaves**, grupo OlivIA, "Atende o produtor do anúncio de cooperantes"; nasce desligada). O
   anúncio pago de cooperantes (ANU-0001: *"Procuramos produtor cooperante. Multiplique semente com compra
   garantida."*) tem o botão **Enviar mensagem**, que abre o WhatsApp da empresa. Quem toca nele cai aqui.
   1. **O anúncio leva ao atendimento de cooperante.** No AxiaMarketing, o anúncio é proposto marcado "leva ao
      atendimento de: cooperante" (o ANU-0001 já nasce assim). Quando o publicador cria o anúncio na Meta, ele
      avisa o atendimento sozinho com o número do anúncio, e avisa de novo a cada pausa, retomada ou
      encerramento. Ninguém digita número.
   2. **Quem recebe a ficha** nasce o Djeison de Oliveira (a DJ Agro Company): o ajuste
      `olivia.cooperante_destino`, que a tela **Chaves** mostra em **Números e textos**.
   3. **Ligar a chave** "Atende o produtor do anúncio de cooperantes". Ela só liga com o destino preenchido.
      **Ligue antes de publicar o anúncio:** com ela desligada, quem tocar ouve que não há demanda de
      fornecedor.
   4. Quem chega pelo anúncio (o WhatsApp traz o número do anúncio na primeira mensagem) é atendido pela
      OlivIA no **modo cooperante**, antes de qualquer outro caminho: não passa pelo filtro de fornecedor, pela
      regra da região distante, pela pergunta "produtor ou empresa" nem pela ficha de empresa. As mensagens
      seguintes da pessoa ficam na mesma conversa (até 7 dias).
   5. **A conversa é curta.** A primeira fala confirma o interesse e pergunta o **município**. Depois a **área**
      disponível e se **já planta nabo forrageiro ou milheto**. Cada pergunta uma vez; o nome vem do perfil.
   6. **O que ela diz, e só isso:** as quatro linhas do anúncio — nabo forrageiro e milheto; a partir de 80
      hectares; compra garantida por contrato; semente fornecida e acompanhamento técnico do plantio à colheita
      (o guia dela é `C:\AxiaAtende\docs\olivia\cooperante.md`). **Nunca** preço, data de plantio, padrão de
      qualidade, frete, unidade que recebe nem promessa de contrato: a quem pergunta, "isso é combinado com
      quem cuida da cooperação, conhecendo a sua área".
   7. **Ninguém é recusado.** Com as respostas, a ficha vai à DJ: quem é (o nome do perfil e o cadastro, se
      houver), município e estado, área, o que já planta, o que escreveu, e se veio do anúncio ou pelo assunto.
      **O sistema marca** o que está fora do anúncio: "abaixo dos 80 ha do anúncio", "fora da região do
      anúncio" (fora de MS e PR), "conferir o raio de Londrina e Maringá" (PR) e "não informou". Dentro da
      janela de 24 h da DJ, como texto; fora dela, pelo modelo `olivia_resumo`. Depois da ficha, o produtor
      recebe o **cartão de contato** de quem a recebeu. Área em alqueire conta como alqueire paulista (2,42 ha).
   8. **Mensagem nova depois da ficha:** a ficha sai de novo, marcada **(atualizada)**; o cartão não se repete.
   9. **A conversa que parou no meio:** duas horas depois da última mensagem, com algo dito, a ficha sai
      sozinha (mesmo com a chave desligada).
   10. **A segunda rede:** quem escreve, sem ter vindo pelo anúncio, que quer multiplicar semente, ser
       cooperante ou que viu o anúncio, também entra nessa conversa (a ficha diz "pelo assunto"). Funciona com
       o anúncio ainda sem aviso do Marketing.
   11. Quem escreve **menu** sai da conversa de cooperante e recebe o menu.

9. **Corrigir a base:** edite `C:\AxiaAtende\docs\olivia\base-da-empresa.md`. Cada afirmação traz a fonte
   e a data entre colchetes (a OlivIA não as repete à pessoa). A OlivIA relê o arquivo sozinha quando
   ele muda: **não precisa reiniciar nada**. O inventário das fontes, com o que entrou e por quê, está em
   `C:\AxiaAtende\docs\olivia\FONTES.md`.

## 4. O que significa cada sinal

| Sinal | Quer dizer |
|---|---|
| Na Recepção, a etiqueta **OlivIA falou** | a OlivIA conversou com essa pessoa com texto próprio |
| **OlivIA falou · sem saída** (etiqueta vermelha) e o cartão **OlivIA · sem saída** | o vigia das 23:40 viu que a conversa não terminou em currículo, opção do menu escolhida ou despedida. Vale ler a conversa |
| Filtros **OlivIA falou** e **OlivIA · sem saída** (Situação) | mostram só essas conversas |
| No seu WhatsApp, **"Resumo da OlivIA: Hoje a OlivIA falou em N conversas…"** | chega **só** nos dias em que houve conversa sem saída ou frase recusada, com o número de cada conversa (#…). **Dia sem resumo é dia limpo**, não "ninguém olhou" |
| **Frase recusada** | ela tentou dizer algo com número de 5 dígitos ou mais, valor, link, e-mail, ou as palavras *salário, remuneração, contrato, prazo de resposta*. O sistema mandou no lugar *"Me conte em uma linha o que você precisa…"* e contou no resumo |
| Na tela **Custos**, **OlivIA · conversa com quem é de fora** (Claude Sonnet 5.5) e **OlivIA · leitura do arquivo recebido** (Haiku) | o custo dela, por chamada, desde a primeira conversa |
| No `/saude` do recepcionista (`http://127.0.0.1:8008/saude`), **"olivia": "ligada"** | a voz dela está ligada no servidor |
| No `/saude`, **"olivia_vaga": "ligada"** | ela conduz a conversa de vaga (#1525) |
| No `/saude`, **"olivia_venda": "ligada"** | ela conduz a conversa de quem quer comprar (#1589) |
| No `/saude`, **"olivia_qualifica": "ligada"** | o piloto do produtor rural está valendo (#1660): a chave ligada **e** a venda ligada |
| Na ficha, **"Ficha incompleta: faltou …"** | o produtor teve pressa ou não quis responder; o cartão saiu assim mesmo |
| Na ficha, **"não disse"** ao lado de uma pergunta | ela não perguntou de novo, de propósito |
| Mensagem de uma linha começando com **"Resumo da OlivIA: Lead produtor rural …"** | você estava há mais de 24 horas sem escrever ao número da empresa, e a ficha veio pelo modelo curto, com o telefone escrito em vez do link. Escrever qualquer coisa ao número reabre a forma completa para as próximas |
| **Nenhuma ficha**, e o produtor te chamou pelo cartão | o envio falhou. Ele **não** ouviu que você tinha sido avisado; a falha conta no resumo do vigia ("leads do produtor: … sem envio") |
| **Frase recusada: aviso sem ficha** | ela tentou dizer que o consultor foi avisado ou está recebendo o resumo sem a ficha ter saído; saiu no lugar a apresentação simples, e contou no resumo |
| No resumo, **"leads do produtor: N completos, N incompletos, N sem envio"** | as fichas do dia (#1660); o resumo também chega quando alguma não saiu |
| Na conversa de compra, **o cartão de quem atende sem o botão "Sim" antes** | ela tinha certeza da categoria (produtor, revenda, corretor) e do estado. **Os botões** em vez do cartão: ficou em dúvida, ou a chave está desligada |
| Na tela **Envios**, a resposta **"quis saber mais"** | o cliente tocou *Quero saber mais*, ou escreveu em até 7 dias de um boletim com o botão (#1754). Com interesse anotado, as culturas aparecem ao lado |
| **"quis saber mais · sem indicação"** | entrou na conversa e não indicou cultura. **Não é "sem interesse"**: é sem indicação |
| **Frase recusada: disse que nao anota** | na conversa do boletim, ela tentou dizer que não podia anotar. O sistema anotou o que o cliente escreveu, mandou a ficha e disse a ele *"Anotei o seu pedido e passei a …"* |
| No seu WhatsApp, **"Interesse de cliente da carteira (conversa com a OlivIA)"** | a ficha de um cliente seu que escreveu **fora do boletim** (#2129). Fora das 24 h, numa linha só, como a do boletim |
| A ficha chegando **ao destino de "Falar com a empresa"** | o cliente não tem responsável conhecido no atendimento. Não é erro: some quando o ERP passar a mandar quem cuida dele (#2133) |
| Na ficha, **"cadastro não identificado"** | o número está em cadastros de grupos diferentes (ou em mais de um cadastro, com a chave `olivia.reconhece_grupo` desligada); ela não escolheu um |
| Na ficha, **"<grupo> (N unidades; código …)"** | o número está em N unidades do mesmo grupo (#2163); o código é o da menor unidade ativa. Até cinco unidades, vem o nome de cada uma |
| Cliente do cadastro que recebeu **o menu do cliente** em vez da OlivIA | a chave `olivia.carteira_sempre` estava desligada, ou ela não conseguiu responder e o portão assumiu |
| No WhatsApp de quem atende um setor, **"Quem está chegando (reconhecido pelo cadastro)"** | a ficha de quem a OlivIA reconheceu pelo cadastro e mandou ao seu setor (#2543): o contato, o cadastro, o papel, a finalidade, a faixa e quem cuida dele. A faixa é só para você; a pessoa não a ouviu |
| Na ficha, **"Cadastro a conferir: o contato no ERP é X; a pessoa diz ser Y"** | a pessoa disse ser outra que não o contato cadastrado (#2543). Ela foi tratada pelo nome que disse; **corrija o contato no ERP** |
| **Frase recusada: faixa** | ela ia dizer a faixa do cliente à pessoa (#2543). O sistema trocou a frase pela de reserva e contou no resumo |
| No seu WhatsApp, **"Interesse no boletim (conversa com a OlivIA)"** | a ficha de um cliente seu. Fora das 24 h de você ter escrito ao número da empresa, ela vem numa linha só (*"Resumo da OlivIA: Interesse no boletim: …"*), com o telefone escrito |
| No Relacionamento do ERP, **"Quis saber mais"** sem culturas | o cliente entrou na conversa e não indicou nenhuma. Enquanto a conversa corre, a linha mostra **tocou**; o texto com o interesse chega quando a ficha sai, a conversa fecha ou passam 24 h do toque |
| Na ficha, **"Relatório de produtos: enviado em …"** | o cliente recebeu o PDF (#2147) |
| Na ficha, **"pedido; não enviado: sem compra no período"** | não havia compra nas safras do relatório para mostrar, e o cliente ouviu isso |
| Na ficha, **"pedido; não enviado: o ERP não respondeu"** | depois de três tentativas o ERP não deu o PDF; o cliente ouviu que não foi possível agora. Vale mandar à mão, pela tela do ERP |
| Na ficha, **"pedido; não enviado: o número não está no cadastro das unidades"** | o ERP não achou o número em nenhuma unidade do grupo (#2163); o cliente ouviu que não foi possível agora. Corrige-se no ERP, pondo o número como contato na ficha da unidade |
| Relatório que chegou **com menos unidades do que o cliente esperava** | o número dele não está no cadastro das outras unidades. Corrige-se no ERP, na ficha de cada unidade; para o relatório vale na hora |
| Na ficha, **"pedido; não enviado: a janela de 24 h do cliente fechou…"** | o PDF não ficou pronto enquanto a janela estava aberta; o cliente não ouviu nada (fora da janela só sai mensagem paga) |
| No resumo do vigia, **"relatórios: N enviados, N sem compra, N com erro"** | os relatórios de produtos do dia (#2147); o resumo também chega quando algum deu erro |
| **Frase recusada: relatorio sem envio** | ela tentou dizer que enviou o relatório antes de ele sair. O sistema trocou a fala por *"O relatório está sendo gerado e chega aqui em instantes."* |
| Cliente a quem ela **não ofereceu o relatório** | o número está em cadastros de grupos diferentes (ou em mais de um, com `olivia.reconhece_grupo` desligada), a conversa era de outro assunto, ou a chave `olivia.envia_relatorio` está desligada |
| No `/saude`, **"olivia_grupo": "ligada"** | o número em várias unidades do mesmo grupo é reconhecido pelo grupo, e o relatório cobre as unidades do número (#2163) |
| No resumo do vigia, **"carteira: N conversas, N com interesse, N fichas com erro"** | as conversas da carteira no dia: as do boletim (#1754) e, com a chave ligada, as do cliente do cadastro (#2129). **Ficha com erro**: quem cuida do cliente não recebeu, e a OlivIA não disse ao cliente que ele foi avisado |
| No `/saude`, **"olivia_carteira"** | `chave` (ligada ou desligada), `parceria_aprovada` e `atende`: ela só atende a carteira com as duas. `sempre`: a chave do cliente do cadastro (#2129) |
| **Frase recusada: promessa** | numa conversa de vaga, ela tentou dizer que anotou ou encaminhou antes de a ficha ou o currículo estar gravado; saiu no lugar a frase do que ainda falta, e contou no resumo |
| No resumo, **"N fichas incompletas"** | fichas que foram à Fran pela metade porque a pessoa parou de responder |
| No `/saude`, em `audio`: **"de_fora": true** e **"pendentes_de_fora"** | o áudio de quem é de fora está ligado, e quantos esperam a transcrição |
| Uma mensagem dela começando a conversa depois de um áudio, e na conversa **(áudio) …** | o que a pessoa falou, transcrito; é o texto a que ela respondeu |
| Na Recepção, tipo **transportadora** ou **logística** | o número é contato de Logística de um cadastro (de transportadora; ou de produtor ou fornecedor) (#2520) |
| Assunto **logística** e "ficha enviada a <nome>" | o que o contato de logística trouxe chegou a quem cuida de fretes |
| Na Recepção, assunto e tipo **cooperante** | a pessoa chegou pelo anúncio de cooperantes ou falou em multiplicar semente (#2594); "ficha enviada a <nome>" quando a ficha saiu |
| Na Recepção, a linha vermelha **"N pessoas chegaram por um anúncio que o atendimento não conhece"** | alguém tocou num anúncio que não é de vaga nem foi avisado pelo Marketing como de cooperante (anúncio feito à mão no Gerenciador da Meta, anúncio sem a marca de cooperante no Marketing, ou o aviso que ainda não chegou): confira no Marketing (#2594) |
| No resumo das 23:40, **"cooperante: N conversas, N fichas entregues, N sem envio"** | o dia do anúncio de cooperantes; com ficha sem envio ou anúncio não registrado, o resumo vai ao dono (#2594) |
| **"Não consigo conferir agora"** na fala dela, numa conversa de logística | a cópia dos fretes em andamento está velha (o ERP não respondeu há mais de 10 minutos) |
| **Transportadora tratada como desconhecida** | o contato não está marcado como Logística no ERP, a marca foi feita há menos de uma hora, o número é contato de Logística de duas transportadoras, ou a chave está desligada |
| **Ela não deu o endereço** | o frete não está contratado com aquela transportadora no ERP |
| **"Já vi o CT-e aqui"** ou **"já vi a nota aqui"** | o documento chegou ao ERP pela Sefaz |
| **"1 de 2 entregues"** na fala dela | o rastreamento por entrega do ERP: o primeiro cliente assinou o recebimento, o segundo ainda não |
| **"Já identifiquei a entrega concluída"** | o frete foi finalizado pela última assinatura (ou todas as entregas estão assinadas); o saldo vai aos pagamentos do dia |
| O contato do **Financeiro** saiu a uma transportadora | ela cobrou saldo de frete já concluído: o caminho certo é o financeiro |
| **"Ainda não apareceu"** | o ERP ainda não recebeu o documento; ela confere de novo quando perguntarem |
| No resumo do vigia, **"logística: N conversas, N fichas entregues, N sem envio"** | as conversas do contato de logística no dia. **Sem envio**: a ficha ficou gravada e quem cuida de fretes não recebeu (destino de Fretes vazio, ou a Meta recusou); ela não disse ao contato que avisou |
| **Frase recusada: aviso sem ficha** numa conversa de logística | ela ia dizer que avisou antes de a ficha sair; o sistema gravou e mandou a ficha com o que a pessoa escreveu, e trocou a frase pelo que aconteceu |

## 5. O que NÃO faz

- **Não fala com quem é da casa** (salvo com a chave `olivia.atende_casa`, #2052: aí ela conversa com a
  casa e só encaminha; manual `recepcao.md`, *A conversa com a OlivIA, sem menu*) nem com o consultor do
  piloto, e, com a chave `olivia.carteira_sempre` desligada, **não atende o cliente da carteira
  fora dos 7 dias de um boletim com *Quero saber mais***: aí vale o contato do representante, como antes
  (#1189). Não atende por aqui a equipe nem os representantes, mesmo que estejam no cadastro como cliente. Esses têm os caminhos deles, que vêm antes dela. Na conversa de vaga, ela vem **antes** do fluxo fixo só com a chave
  `olivia.conduz_vaga` ligada; desligada, a conversa de vaga é a dos textos fixos.
- **Não sabe nada de cliente, pedido, boleto, nota ou carga**, e não finge saber: encaminha pelo botão.
  Não tem nenhuma ferramenta que toque dado de cliente. Sempre tem cinco: ver as vagas, ler o arquivo
  desta mensagem, oferecer uma opção do menu, encaminhar o currículo, encerrar. Com a chave da vaga
  ligada, ganha, conforme o ponto da conversa: escolher a vaga, começar a ficha (o aviso), anotar a ficha
  e marcar a visita (#1525). Quem grava a ficha e a manda à Fran é o código, não a fala dela.
- **Não pergunta idade, estado civil, nacionalidade, filhos nem saúde**, não marca dia de visita e não
  manda mais de um toque por conversa.
- **Não promete prazo, valor, salário nem vaga**, e não escreve telefone, e-mail ou link.
- **Na conversa de compra não negocia**: não diz preço, dose, época de plantio nem estoque, não recomenda
  produto para a área da pessoa. Fora do piloto do produtor rural de SC e RS (#1660), não guarda ficha de
  quem quer comprar e não avisa o representante. No piloto, não classifica o produtor, não agenda nada, não
  avisa outro representante além do destino da folha, e quem manda a ficha é o código, não a fala dela. A
  ficha é apagada com 12 meses.
- **Com o cliente da carteira** (#1754), não fala de preço, quantidade nem prazo, não reserva estoque, não
  conhece o histórico do cliente e não substitui o representante. Quem grava o interesse e manda a ficha é
  o código, não a fala dela; a ficha sai **uma vez por conversa**. Fora do boletim (#2129), não consulta
  pedido, boleto, carga nem lote (oferece a opção do setor) e não diz de qual cadastro é o número que está
  em cadastros de grupos diferentes. Do grupo (#2163), não diz quantas unidades ele tem ao todo nem cita
  unidade em que o número não está, não escolhe unidade pela conversa ("é da filial de Xaxim") e não junta
  grupos diferentes.
- **Com o relatório de produtos** (#2147), não lê nem explica os números (quem explica é quem cuida do
  cliente), não manda a quem não é do cadastro nem a número ligado a cadastros de grupos diferentes, não
  manda o grupo inteiro a quem está em parte das unidades (com `olivia.reconhece_grupo` ligada), não manda duas
  vezes no mesmo dia, não manda fora da janela de 24 h e não tira nem muda coluna: o arquivo é o que o ERP
  gera.
- **Não faz pré-triagem de currículo em foto**: a Fran olha.
- **Não responde figurinha nem localização**, e o **áudio só com a chave `audio.de_fora` ligada**; fora
  disso, a linha curta de sempre. **Não responde em áudio.**
- **Não abre link, não repassa a ninguém a mensagem que veio com link** (uma ordem de serviço, um
  rastreio) e **não conversa com quem só manda link**: essa pessoa não aparece na Recepção nem no resumo.
- **Não responde à propaganda de quem já recebeu o contato de Fornecedores** (26/11/2026): a mensagem longa
  e pronta (300 caracteres ou mais) de um número que já teve esse contato fica sem resposta. A primeira
  vez é respondida como sempre, e a mensagem curta desse número também.
- **Não passa adiante a oferta de quem quer vender à Renascer** (dono, 30/11/2026): embalagem, peças,
  frete, manutenção, representação. Ela diz que não há demanda aberta para aquilo, que a oferta fica
  registrada e que a equipe retorna se houver demanda, e encerra. Não manda o botão nem o contato de
  Fornecedores. A conversa fica na Recepção, encerrada, com o que a pessoa ofereceu. Quem **já é
  fornecedor** (nota, boleto, pagamento) continua indo ao Financeiro. Desligar, sem restart:
  `scripts\olivia.py filtro-fornecedor desligar` (volta o botão de Fornecedores); `ligar` religa.
  **O menu por botão segue a mesma regra:** quem toca em *Fornecedores › Ainda não sou* recebe a linha
  "No momento não temos demanda aberta para novos fornecedores…", e a conversa encerra, sem contato.
  **Quem quer multiplicar semente não é fornecedor** quando a chave do cooperante está ligada (#2594): vai ao
  modo cooperante (item 8f), antes deste filtro. Com ela desligada, vale a regra antiga (Fornecedores, sem
  promessa).
- **Não manda o cartão do consultor sozinho:** quando a pessoa chega ao consultor tocando nos botões do
  Comercial, numa conversa que ela conduz, a frase "Na sua região quem atende é o nosso consultor Fulano"
  sai antes do cartão, se ela ainda não o tinha apresentado.
- **Não responde duas vezes a "segue o arquivo" e ao arquivo:** o texto que veio logo antes de um PDF ou
  de uma foto não ganha resposta própria; a resposta ao arquivo já o leu. Dois arquivos seguidos ainda
  ganham uma resposta cada (o currículo em duas fotos precisa das duas).
- **Não responde à mesma mensagem repetida por um sistema** (30/11/2026): a resposta automática de outro
  robô ("não consegui entender", "em breve você será atendido") fica sem resposta a partir da segunda vez.
- **Não manda de novo o contato que a pessoa já recebeu nas últimas 24 horas**, a não ser que ela peça
  o contato outra vez.
- **Confirma a carga liberada, e não negocia** (#2128, com a chave `olivia.ve_fretes`): quando o
  transportador fala de uma carga nossa ("vi no Fretebras o frete de Cunha Porã pra Itapeva"), ela confere a
  lista dos fretes que a Logística **liberou para carga** na tela Fretes do ERP e ainda estão sem frota. Se
  bate, confirma a carga e diz **as cidades, a data do carregamento, o produto e o peso** (em toneladas);
  depois oferece o botão de Fretes. Se não bate, diz que essa carga não está aberta agora e oferece o botão
  do mesmo jeito. **Nunca diz valor** (nem o valor base da ANTT, que a lista traz para o degrau seguinte),
  **nunca diz o cliente** e não negocia: isso é com quem atende. A lista chega em até 1 minuto; se o ERP
  ficar mais de 10 minutos sem responder, ela não confirma nem nega e passa o botão. Quem só se apresenta
  ou oferece frete continua ouvindo que não há demanda aberta.
- **Colhe a proposta do transportador, e não negocia** (#2128 etapa 2, com a chave `olivia.proposta_frete`):
  quem **procura carga** ("tem carga?", "bitruck por casa?", oferece o caminhão) deixa de ouvir "não temos
  demanda aberta". Ela confere os fretes liberados:
  - **sem carga liberada:** diz que no momento não há carga aberta, que quando houver anunciamos, e encerra;
  - **com carga:** apresenta cada uma pela referência curta (**"carga 189"** para o FRT-2026-0189), com as cidades,
    a data, o peso, as entregas, os bags ou paletes e o caminhão sugerido, e pergunta qual interessa;
  - **colhe, uma pergunta por vez:** qual carga, **o valor que ele pede**, o caminhão, quando pode carregar e o nome
    ou a empresa; e manda a **ficha ao WhatsApp de quem cuida dos fretes** (o destino da opção Fretes na tela
    Destinos, hoje o Benedito). Depois diz que passou a proposta, que ele retorna, e manda o contato de Fretes.
  - **Nunca** diz valor (nem repete o que ele pediu), aceita, recusa, contrapropõe ou promete a carga, e não entra
    em brincadeira ou política.

  **A ficha que chega ao Benedito:**
  ```
  *Proposta de frete da OlivIA*
  Carga: FRT-2026-0189 · Cunha Porã/SC → Itapeva/SP, 05/12
  Transportador: Rodrigo (RPK Transportes)
  Pede: 2.800
  Caminhão: bitruck
  Carrega: amanhã cedo
  Responder a ele: https://wa.me/55...
  ```
  Fora da janela de 24 h do Benedito, ela chega numa linha só, pelo modelo do resumo da OlivIA. Quem responde ao
  transportador, aceita ou contrapropõe é o Benedito, pelo link. Uma proposta por conversa e carga: se o
  transportador mudar o valor, ela manda de novo com o valor novo.
- **Sabe quem atende cada setor, e não a negociação** (30/11/2026): ela conhece o primeiro nome de quem
  atende Fretes, Financeiro, Qualidade e Fornecedores, o mesmo da tela **Destinos**. Se a pessoa disser
  "estou negociando com o Benedito", ela confirma que é ele quem cuida de fretes e oferece o botão, para a
  pessoa conferir se é o mesmo contato. Se o nome não for o de quem atende, ela não confirma nem nega:
  diz quem atende e oferece o botão. Não sabe valor, combinado nem andamento, e não escreve número.
  Trocar o destino na tela Destinos troca o nome que ela diz, sem reiniciar.
- **Não lê o catálogo do ERP** nem números de produto (dose, janela, massa): esses ficam fora da base até
  o #857 reconciliar a base técnica.
- **Região distante só atacado** (04/12/2026): para quem é do Norte, do Nordeste ou do Centro-Oeste
  (produtor, revenda ou corretor), ela pergunta qual semente e quanto a pessoa precisa antes de passar
  qualquer contato. Quem decide é o sistema, pelo volume:
  - **abaixo de 12 toneladas** (ou quem não quis dizer): o sistema manda a explicação da logística (só carga
    fechada, a partir de 12 toneladas; sem envio fracionado) e a conversa fecha. **O contato não sai.**
  - **12 toneladas ou mais:** a ficha vai a quem atende (região, tipo, produto e volume) e depois sai o
    cartão de contato.
  - **exceção:** quem pede uma cultivar pelo nome e fala em categoria superior de semente (genética, básica,
    certificada) recebe o contato mesmo com volume pequeno, e a ficha diz "categoria superior".
  O estado é o que a pessoa disser; o DDD do número só serve de indício, para ela perguntar o estado cedo.
  O texto da logística é fixo (não é fala dela). Na Recepção, a conversa aparece como encerrada, e a
  mensagem como "logística distante", com o estado e o volume.
- **Não diz "o Comercial confirma"** para produto que não está na linha (04/12/2026): diz que a Renascer não
  trabalha com aquilo e, se houver outra variedade da mesma espécie, diz qual tem (pediu crotalária juncea:
  temos ochroleuca e spectabilis).
- **Quem fala por uma empresa** (06/12/2026): quem diz que trabalha numa empresa, ou que compra para ela, não
  ouve a pergunta "produtor rural, revenda ou corretor"; ela pergunta só o estado. E **a ficha vai a quem
  atende antes do cartão**, com o nome da pessoa e da empresa, o estado e o que ela procura ("Lead da OlivIA
  (empresa, RS)"). Ela não pesquisa a empresa na internet e não diz à pessoa que avisou alguém: quem pesquisa
  é quem recebe a ficha. Na janela de 24 h de quem atende a ficha chega como texto; fora dela, pelo modelo do
  resumo.

- **No modo cooperante (#2594):** não fala preço, data de plantio, padrão de qualidade, frete nem unidade que
  recebe; não promete contrato; não recusa ninguém (a área pequena e o outro estado vão na ficha, marcados);
  não fala de outro assunto (manda escrever *menu*); não lê o rascunho antigo de multiplicação de 18/11.

- **No modo logística (#2520):** não fala valor de frete. Não passa telefone de produtor nem de cliente (com a
  chave "Passa o contato da outra ponta" ligada, entrega o cartão de quem trata da carga do frete dele, e só
  esse). Não manda documento, e não baixa nota, CT-e nem boleto mandados na conversa: confere pelo sistema.
  Não fala de frete de outra transportadora. Não avisa o produtor nem o cliente do que a transportadora
  disse: leva a quem cuida de fretes. Não lança nada no ERP. Não reconhece o motorista autônomo sem cadastro.

## 6. Como desligar (e religar)

> **Pela tela (#2436, 06/12/2026):** as chaves de liga/desliga da OlivIA (a região distante, a ficha de
> empresa, a vaga, a venda, a qualificação, a carteira, o relatório, o grupo, os fretes, o áudio de fora…)
> também ligam e desligam pela aba **Chaves** do AxiaAtende, com a mesma recusa do script e o registro de
> quem mudou (manual `chaves.md`). Os comandos abaixo continuam valendo e gravam no mesmo registro. **A voz
> dela (`OLIVIA_FALA`) não muda pela tela:** é a chave de emergência, só no servidor.

A voz dela é uma chave no servidor, no arquivo `C:\AxiaAtende\.env.recepcionista`, em janela elevada:

```
OLIVIA_FALA=false
```

e depois, no PowerShell elevado:

```
Restart-Service axiaatende-recepcionista
```

Desligada, tudo volta ao menu de hoje, na hora, e nada se perde. A foto como currículo e a base continuam,
porque não dependem dela. Para religar, `OLIVIA_FALA=true` e o mesmo restart. Conferir em
`http://127.0.0.1:8008/saude`: `"olivia": "ligada"` ou `"desligada"`.

**A região distante** (04/12/2026) nasce ligada e desliga **sem restart**: `scripts\olivia.py sonda-distante`
mostra, `sonda-distante desligar` desliga e `sonda-distante ligar` religa. Desligada, quem é do Norte, do
Nordeste ou do Centro-Oeste recebe o contato como qualquer outro estado. O texto da logística pode ser
trocado pelo ajuste `olivia.texto_logistica`; sem ele, vale o texto do código.

**A ficha de empresa** (06/12/2026) nasce ligada e desliga **sem restart**: `scripts\olivia.py ficha-empresa`
mostra, `ficha-empresa desligar` desliga e `ficha-empresa ligar` religa. Desligada, quem fala por uma empresa
recebe só o cartão, como antes.

**A espera da rajada** (#1929) é um número de segundos, que muda **sem restart** (janela elevada, em
produção, com as duas variáveis de ambiente do bloco abaixo): `scripts\olivia.py espera-rajada` mostra,
`espera-rajada 0` desliga a espera (ela volta a responder em 1 segundo, uma resposta por mensagem) e
`espera-rajada 5` é o padrão.

**O áudio de fora** tem chave própria, que liga e desliga **sem restart** (janela elevada, em produção):

```
cd C:\AxiaAtende
$env:AXIAATENDE_AMBIENTE = 'producao'; $env:AXIAATENDE_PROCESSO = 'recepcionista'
.\.venv\Scripts\python.exe scripts\audio.py ligar-fora
```

`desligar-fora` volta à linha fixa na hora; `ver` mostra as três chaves (a transcrição, o áudio de fora e
o teto por número). Ele só vale com `OLIVIA_FALA=true` e a transcrição ligada.

**A conversa da vaga** (#1525) tem chave própria, `olivia.conduz_vaga`, que nasce desligada e liga e
desliga **sem restart** (janela elevada, em produção):

```
cd C:\AxiaAtende
$env:AXIAATENDE_AMBIENTE = 'producao'; $env:AXIAATENDE_PROCESSO = 'recepcionista'
.\.venv\Scripts\python.exe scripts\olivia.py ligar-vaga
```

`desligar-vaga` volta ao fluxo fixo na hora (a ficha que já tinha nome ainda vai à Fran); `mostrar` diz a
chave, os dois tempos (o toque às 2 h, a parcial 4 h depois do toque) e os textos ainda provisórios.
**`ligar-vaga` recusa** enquanto algum texto de cadastro da ficha tiver a marca `[TEXTO DO DONO]`. Conferir
em `http://127.0.0.1:8008/saude`: `"olivia_vaga": "ligada"`. Ela só vale com `OLIVIA_FALA=true`.

**O piloto do produtor rural** (#1660) tem chave própria, `olivia.qualifica_produtor`, que nasce desligada
e liga e desliga **sem restart**. **Antes de ligar**, confira na tela **Destinos** quem recebe *Comercial ›
Produtor rural › SC* e *› RS*: a ficha vai a essa pessoa. Em janela elevada, em produção:

```
cd C:\AxiaAtende
$env:AXIAATENDE_AMBIENTE = 'producao'; $env:AXIAATENDE_PROCESSO = 'recepcionista'
.\.venv\Scripts\python.exe scripts\olivia.py ligar-qualifica
```

`desligar-qualifica` volta, na hora, ao "recebe e direciona" (as fichas já guardadas ficam). **`ligar-qualifica`
recusa** com a venda desligada. `mostrar` diz a chave, os estados do piloto e quem recebe cada folha.
Conferir em `http://127.0.0.1:8008/saude`: `"olivia_qualifica": "ligada"`. **Quem recebe a ficha precisa
escrever ao número da empresa** de vez em quando: dentro das 24 h a ficha chega completa, com o link; fora
delas, numa linha só.

**O cliente da carteira no boletim** (#1754) tem chave própria, `olivia.atende_carteira`, que nasce
desligada e **só o dono liga**, quando o boletim com *Quero saber mais* for sair. **Antes de ligar:** o
modelo `boletim_quero_saber_mais` aprovado na Meta e o texto da parceria com **Situação: APROVADO** em
`C:\AxiaAtende\docs\olivia\parceria-da-carteira.md` (com `olivia.textos_do_envio` ligada, #2169: uma onda
aprovada na Agenda com o texto da parceria). Em janela elevada, em produção:

```
cd C:\AxiaAtende
$env:AXIAATENDE_AMBIENTE = 'producao'; $env:AXIAATENDE_PROCESSO = 'recepcionista'
.\.venv\Scripts\python.exe scripts\olivia.py ligar-carteira
```

`desligar-carteira` volta na hora, sem restart: o toque em *Quero saber mais* passa a responder com a linha
do representante (como o *Falar com meu atendimento*), e o texto volta ao portão do cliente. Conversas já
abertas com ela terminam pelo caminho de sempre. **`ligar-carteira` recusa** enquanto o texto da parceria não
estiver APROVADO; e mesmo com a chave ligada, sem o texto aprovado ela não atende. `mostrar` diz a chave e a
situação do texto. Conferir em `http://127.0.0.1:8008/saude`: `"olivia_carteira"`. Só vale com
`OLIVIA_FALA=true`.

**Quem ela reconhece pelo cadastro** (#2543) tem a chave `olivia.confronta_cadastro`: ausente quer dizer
desligada, e **só o dono liga**, pela tela **Chaves** (grupo OlivIA, "Confronta o cadastro no começo da
conversa"). Desligar vale na conversa seguinte, sem reiniciar nada; o que ficou gravado nas conversas (o ponto
de partida e o nome dito) fica, e ninguém o lê com a chave desligada.

**O cliente do cadastro fala sempre com ela** (#2129) tem a chave `olivia.carteira_sempre`, que nasce
desligada e **só o dono liga**. **Antes de ligar:** a linha deste fluxo na política de uso de IA
(`C:\AxiaSecurity\docs\governanca\politica-uso-ia.md`). Em janela elevada, em produção:

```
cd C:\AxiaAtende
$env:AXIAATENDE_AMBIENTE = 'producao'; $env:AXIAATENDE_PROCESSO = 'recepcionista'
.\.venv\Scripts\python.exe scripts\olivia.py ligar-carteira-sempre
```

`desligar-carteira-sempre` volta na hora, sem restart: o portão volta para quem tem envio recente, o
atendimento de quem é de fora para o resto, e o boletim continua como está. **`ligar-carteira-sempre`
recusa** com a chave da carteira desligada ou o texto da parceria sem aprovação. `mostrar` diz a chave.
Conferir em `http://127.0.0.1:8008/saude`: `"olivia_carteira"` → `"sempre"`. **A agenda é lida de hora em hora**
(desde 08/12/2026, #2520): cliente cadastrado agora é atendido como de fora até a próxima leitura.

**Os textos do envio** (#2169) têm a chave `olivia.textos_do_envio`, que nasce desligada e **só o dono liga**.
Ligada, o boletim e a parceria que ela sabe vêm da peça aprovada na Agenda do Marketing (casos A, B e C do
item 8a-2), e não mais dos dois arquivos de `docs\olivia`. **Antes de ligar:** pelo menos uma onda aprovada
com o texto da parceria (as do Boletim nº 2 entram pelo `congelar_textos_olivia` do Marketing) e a conferência
de um número de cada caso. Em janela elevada, em produção:

```
cd C:\AxiaAtende
$env:AXIAATENDE_AMBIENTE = 'producao'; $env:AXIAATENDE_PROCESSO = 'recepcionista'
.\.venv\Scripts\python.exe scripts\olivia.py fatos 5549XXXXXXXXX
.\.venv\Scripts\python.exe scripts\olivia.py ligar-textos-do-envio
```

`desligar-textos-do-envio` volta na hora, sem restart, aos dois arquivos. **`ligar-textos-do-envio` recusa**
enquanto nenhuma onda tiver o texto da parceria. Com ela ligada, a trava do modo carteira passa a ser "há
parceria em alguma onda", e não o arquivo APROVADO. `mostrar` diz a chave e quantas ondas previstas estão no
ar. Conferir em `http://127.0.0.1:8008/saude`: `"olivia_carteira"` → `"textos_do_envio"`. **Quem recebeu uma
onda que saiu sem texto** (antes do #2169, e sem o `congelar_textos_olivia`) é tratado como o caso C.

**O relatório de produtos** (#2147) tem a chave `olivia.envia_relatorio`, que nasce desligada. Ela **só serve
com a porta do ERP no ar** (#2148: a rota do relatório e a atividade CRM.REL do agente ATENDIMENTO). Em janela
elevada, em produção:

```
cd C:\AxiaAtende
$env:AXIAATENDE_AMBIENTE = 'producao'; $env:AXIAATENDE_PROCESSO = 'recepcionista'
.\.venv\Scripts\python.exe scripts\olivia.py ligar-relatorio
```

`ligar-relatorio` **recusa** se a porta do ERP não responder a uma chamada de conferência (ele usa o segredo
das telas, por isso a janela elevada). `desligar-relatorio` volta na hora, sem restart: a ferramenta e a
oferta somem, e os pedidos ainda não enviados expiram com a janela. Conferir em
`http://127.0.0.1:8008/saude`: `"olivia_relatorio"`. No ERP, tirar CRM.REL do usuário ATENDIMENTO também
desliga: todo pedido vira *"não foi possível gerar agora"*.

**Os fretes liberados** (#2128) têm a chave `olivia.ve_fretes`, que nasce desligada. Ela **só serve com a
porta do ERP no ar** (#2416: a rota dos fretes liberados e a atividade LOG.OFR do agente ATENDIMENTO). Em
janela elevada, em produção:

```
cd C:\AxiaAtende
$env:AXIAATENDE_AMBIENTE = 'producao'; $env:AXIAATENDE_PROCESSO = 'recepcionista'
.\.venv\Scripts\python.exe scripts\olivia.py ligar-fretes
```

`ligar-fretes` **recusa** se a porta do ERP não responder (ele usa o segredo das telas, por isso a janela
elevada). Ligada, as telas copiam a lista do ERP a cada minuto. `desligar-fretes` volta na hora, sem
restart: a ferramenta e a regra somem e a cópia para. No ERP, tirar LOG.OFR do usuário ATENDIMENTO também
desliga: a cópia envelhece e, depois de 10 minutos, ela só passa o botão. **Quem decide o que ela confirma
é a Logística**, pelo botão **Liberar / Retirar** da tela Fretes do ERP.

**A proposta de frete** (#2128 etapa 2) tem a chave `olivia.proposta_frete`, que nasce desligada e **só vale com
`olivia.ve_fretes` ligada**. Em janela elevada, em produção, depois do `ligar-fretes`:

```
.\.venv\Scripts\python.exe scripts\olivia.py ligar-proposta-frete
```

`desligar-proposta-frete` volta na hora, sem restart: quem procura carga volta a ouvir "não temos demanda aberta",
e as cargas liberadas continuam sendo confirmadas a quem fala de uma carga nossa (etapa 1). O boletim do dia conta
as propostas passadas e as que não saíram.

**O cliente de várias unidades pelo grupo** (#2163) tem a chave `olivia.reconhece_grupo`, que nasce desligada.
Ela **só serve com o #2170 no ar no ERP** (a agenda trazendo o grupo de cada cadastro, e a porta do relatório
aceitando o número de quem pediu) e com a agenda relida depois dele (de hora em hora, ou num restart das telas). Em
janela elevada, em produção:

```
cd C:\AxiaAtende
$env:AXIAATENDE_AMBIENTE = 'producao'; $env:AXIAATENDE_PROCESSO = 'recepcionista'
.\.venv\Scripts\python.exe scripts\olivia.py ligar-grupo
```

`ligar-grupo` **recusa** enquanto nenhuma linha da agenda tiver o grupo, ou se a porta do relatório não
responder. `desligar-grupo` volta na hora, sem restart: o número de várias unidades volta a *"cadastro não
identificado"*, e o relatório volta ao grupo inteiro para quem está em um cadastro. `mostrar` diz a chave e
quantas linhas da agenda já trazem o grupo. Conferir em `http://127.0.0.1:8008/saude`: `"olivia_grupo"`.

**O produtor do anúncio de cooperantes** (#2594): a chave **"Atende o produtor do anúncio de cooperantes"**
(`olivia.atende_cooperante`), na tela **Chaves**, grupo OlivIA, nasce desligada e só liga com o destino da ficha
preenchido. Desligar vale na mensagem seguinte, sem restart: quem chega pelo anúncio volta ao caminho de antes,
as fichas já entregues ficam, e a ficha da conversa que já tinha resposta ainda sai sozinha. Os dois valores
ficam assim: o número do anúncio chega sozinho do Marketing, e quem recebe a ficha aparece em **Números e textos**.

**O contato de logística** (#2520) tem duas chaves, na tela **Chaves**, grupo OlivIA, as duas nascendo
desligadas: **"Atende o contato de logística"** (`olivia.atende_logistica`) e **"Passa o contato da outra
ponta"** (`olivia.logistica_passa_contato`). A primeira **só serve com o #2521 no ar no ERP** (a finalidade
Logística no cadastro, a agenda trazendo as finalidades, e a porta dos fretes em andamento), e a tela **recusa
ligá-la** se a porta não responder. A segunda exige a primeira. Desligar volta na hora, sem restart: o contato
de logística volta a ser tratado como antes, e as fichas já entregues ficam. Desligar a segunda faz o telefone
da outra ponta sair da cópia na volta seguinte (um minuto).
