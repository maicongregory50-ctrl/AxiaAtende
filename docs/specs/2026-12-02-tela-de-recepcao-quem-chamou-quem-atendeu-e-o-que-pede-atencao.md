# Tela de Recepção: quem chamou, quem atendeu, como terminou e o que pede atenção

**Data:** 2026-12-02
**Chamado:** #2284
**Status:** APROVADO

## Contexto

O dono, em 02/12/2026, depois do desenho da tela de Envios (#2279) e de um dia inteiro acompanhando a
OlivIA atender a primeira leva do Boletim de safra nº 2: *"agora o mesmo exercício com a tela Recepção"*.

O que ele disse do uso: *"só mensagem sem atendimento (...) é o status que deve ficar lá no envio, não
vem para cá na recepção. A recepção, aí sim, é uma chamada por cliente (...) quando o cliente ou chama de
forma espontânea ou retorna de um marketing que a gente enviou."* E do que quer ver: *"talvez um filtro a
mais para ver quem está atendendo. OlivIA falou, OlivIA encaminhou (...) conversa que fique truncada, que
requer alguma atenção (...) baseado no resumo dos atendimentos dela que vai para mim todo dia (...) quando
eu venho aqui na tela eu já precisaria ver."*

Hoje (lido em `frontend/src/Recepcao.jsx` e `backend/rotas_telas.py`, linhas 146-292, em 02/12/2026):

- uma linha por número, pela última mensagem em qualquer sentido (`_contatos`), **inclusive quem só
  recebeu mensagem nossa e nunca teve atendimento** (estado `contato`, "só mensagem, sem atendimento");
- colunas: Última mensagem, Quem, Último atendimento (o caminho do menu), Mandado para, Situação;
- o filtro de situação tem dez opções que misturam cinco assuntos: o estado do atendimento, a vaga, a
  imagem do campo, a resposta da pesquisa e quem falou (só a equipe, OlivIA falou, OlivIA sem saída);
- onze cartões; sem busca por nome, sem tipo de pessoa, sem faixa, sem campanha;
- "OlivIA sem saída" só existe depois das 23:40: quem grava `conversas.saida` é o vigia
  (`olivia.fechar_dia`), e é dele que sai o resumo ao dono.

## Os fios que encostam

**O que a etapa escreve, e quem mais escreve ali**

- **Nada.** A tela e a rota só leem. `conversas.saida` continua sendo escrita só pelo vigia das 23:40.
- A regra do que é "terminou bem" e "sem saída" mora hoje dentro de `olivia.fechar_dia` (linhas
  1961-1969). A etapa a tira para **uma função só**, usada pelo vigia e pela tela. **Quem lê `saida`
  para decidir:** o resumo da noite ao dono, o filtro "sem saída" da tela e os cartões.

**Quem volta depois**

- O vigia das 23:40, que grava `saida` nas conversas da OlivIA paradas há 30 minutos ou mais. Depois
  dele, a tela mostra o que ele gravou; antes, o que a mesma função calcula na hora.
- A leitura da agenda às 06:00, de onde vêm o tipo de pessoa, a empresa e a faixa (#2282).
- A pesquisa de atendimento (4h30 depois), que grava `recebeu` e `satisfacao`.
- Os avisos de status do WhatsApp, que marcam a mensagem nossa como não entregue.

## O universo medido

Banco de produção do AxiaAtende, leitura `axiaatende_ro`, 02/12/2026, 30 dias.

| O quê | Quanto |
|---|---|
| Atendimentos (conversas que a pessoa abriu) / números | 163 / 111 |
| Números com 1 / 2 / 3 ou mais atendimentos | 79 / 23 / 9 |
| Números que receberam mensagem nossa | 205 |
| Desses, sem atendimento no período (saem da tela) | 81 |
| Número fora do cadastro / em um cadastro / em vários | 138 / 20 / 5 |
| Em 7 dias: atendimentos / números | 27 / 24 |

Quem atendeu, e o assunto:

| Quem | Atendimentos |
|---|---|
| Menu, assunto geral | 47 |
| Menu, vaga | 41 |
| OlivIA, quem é de fora (compra, fornecedor, outro) | 44 |
| OlivIA, vaga | 16 |
| OlivIA, cliente da carteira | 13 |
| OlivIA, produtor novo com ficha | 2 |

Como terminou: menu: 33 parou no meio, 31 sem currículo, 11 com o contato de alguém, 10 currículo
recebido, 3 imagem recebida. OlivIA: 28 parou no meio, 24 com o contato de alguém, 13 encerrada, 6 sem
currículo, 4 currículo recebido. Pelo vigia: 41 bem, 25 sem saída, 9 ainda sem avaliação.

Os sinais de atenção, em 30 dias: OlivIA sem saída 25; parou no meio no menu 33; fala recusada 2;
mensagem nossa não entregue 2; "não fui atendido" ou avaliação ruim 0 (a pesquisa foi respondida em 10
de 163); voltou e parou 2 (observadas hoje, na primeira leva do Boletim 2; o sinal não era medido).

Não medido: ficha e relatório com erro no período (a consulta não fechou); quantas linhas ficam sem
faixa.

## Conformidade com o Manual legal

não se aplica: tela de acompanhamento de atendimento, sem regra tributária.

## Conformidade com a casa

não se aplica: nenhum segredo, serviço, porta, agente ou chamada a modelo novos, e nenhum dado novo. A
tela continua só para ler (#989), e a abertura do histórico continua registrada (#1205).

## Decisão

- **D1. Quem aparece.** Só quem teve atendimento no período: chamou por conta própria ou voltou de um
  envio. Quem só recebeu mensagem nossa, ou só mandou algo sem virar atendimento, não aparece; o lugar
  dele é a tela de Envios. A equipe que falou com o número continua aparecendo, como tipo "equipe".
- **D2. Uma linha por pessoa** (por número), com a empresa ao lado quando o número está no cadastro
  (o grupo, quando o #2163 o reconhece). Duas pessoas da mesma empresa são duas linhas. A linha traz o
  último atendimento da pessoa e quantos ela teve no período.
- **D3. As colunas.** Última mensagem, Quem, Assunto, Quem atendeu, Como terminou, Atenção. Saem
  "Último atendimento" (o caminho do menu, que passa a aparecer ao passar o mouse no Assunto) e
  "Mandado para" (que entra em Quem atendeu e em Como terminou).
- **D4. Quem.** O nome da pessoa (o contato do cadastro, ou o nome do perfil), a empresa e o código, o
  tipo (cliente, produtor, fornecedor, candidato, equipe, representante, fora do cadastro) e a faixa
  quando for cliente. "Candidato" é quem está fora do cadastro e conversou de vaga. O link "Conversar
  no WhatsApp" fica como está.
- **D5. Assunto.** Um de: vaga, carteira, compra, fornecedor, frete, campo (a foto ou a logo da
  equipe), outro. "Carteira" traz a campanha curta quando a pessoa voltou de um envio (CAM-0008, como na
  tela de Envios).
- **D6. Quem atendeu.** Menu; OlivIA; ou "OlivIA → <pessoa>" quando ela passou o contato ou a ficha a
  alguém. No menu, "Menu → <pessoa>" quando a pessoa recebeu o contato de alguém.
- **D7. Como terminou.** Um de: recebeu o contato de <pessoa>; ficha enviada a <pessoa>; relatório
  enviado; currículo recebido; sem currículo; imagem recebida; encerrou; parou no meio; em andamento
  (última mensagem há menos de 30 minutos). A resposta da pesquisa (Sim, Não, Bom, Normal, Ruim) aparece
  ao lado, quando houver.
- **D8. Atenção: seis sinais.** A linha ganha um selo quando:
  1. **OlivIA sem saída:** ela falou e a conversa não terminou em nada;
  2. **fala recusada:** a trava trocou uma frase dela;
  3. **algo não saiu:** mensagem nossa não entregue, ficha com erro ou relatório com erro;
  4. **não foi atendido:** respondeu Não à pesquisa, ou avaliou Ruim;
  5. **voltou e parou:** cliente da carteira que tocou no envio ou cumprimentou e não disse mais nada,
     sem ficha e sem relatório;
  6. **parou no meio (menu):** selo mais fraco, cinza.
  Mais de um sinal: aparecem todos. O selo diz o motivo por extenso ao passar o mouse.
- **D9. O sinal é calculado na hora, pela mesma função do vigia.** A regra de "terminou bem" e "sem
  saída" sai de dentro de `fechar_dia` para uma função que o vigia e a rota da tela chamam. A tela
  mostra "sem saída" assim que a conversa da OlivIA fica 30 minutos parada sem desfecho, sem esperar as
  23:40. O vigia continua gravando `saida` e mandando o resumo, e os dois não divergem porque a conta é
  uma só.
- **D10. Os filtros.** Período (hoje e ontem, 7 dias, 30 dias), tipo de pessoa, assunto, quem atendeu,
  como terminou, atenção (qualquer sinal, ou um deles), faixa, e uma busca por texto no nome da pessoa,
  na empresa e no código. Cada opção mostra a contagem. Os filtros somam.
- **D11. Os cartões, de onze para quatro:** pessoas atendidas, atendidas pela OlivIA, terminaram bem,
  pedem atenção. Somam o que está filtrado. Clicar em "pedem atenção" liga o filtro.
- **D12. A tela abre em tudo**, nos últimos 7 dias, a mais recente primeiro, com o selo à vista.
- **D13. Quem filtra é a tela**, como na de Envios (#2279, D12): a rota entrega as linhas do período já
  com assunto, quem atendeu, desfecho e sinais; filtro, busca e cartões acontecem no navegador.
- **D14. O que não muda.** O clique na linha abre o histórico da pessoa, só para ler, atualizando a
  cada 10 segundos; a linha "Cadastro lido em…"; a máscara do número de quem está fora do cadastro.

## Lançar manual

não se aplica: a tela só mostra o que aconteceu no atendimento; nada é digitado nela.

## Escopo desta etapa

**Dentro:** D1 a D14: a rota da Recepção, a função comum do desfecho (usada pelo vigia), a tela, os
testes e o manual `docs/manuais/recepcao.md`.

**Fora:**
- a faixa na agenda: #2282 (AxiaGestao); sem ela, a faixa fica em branco e o filtro vazio;
- saber se quem cuida do cliente falou com ele depois da ficha: o atendimento não enxerga o WhatsApp
  de ninguém;
- responder pela tela (continua só leitura);
- juntar as pessoas de uma empresa numa linha;
- mudar o texto ou a hora do resumo da noite;
- o que aconteceu com quem só recebeu um envio: é a tela de Envios.

## Impacto em produção

- **Serviços:** `axiaatende-backend` (as telas) reinicia e o frontend é rebuildado. Como a função do
  desfecho sai de `olivia.fechar_dia`, o `axiaatende-recepcionista` também reinicia.
- **Dados:** nenhuma migração, nenhuma linha muda.
- **O resumo da noite** tem de sair igual ao de hoje: a função comum é a mesma conta, mudada de lugar.
- **Quem usa:** o dono, e quem acompanha o atendimento. 81 números deixam de aparecer na lista de 30
  dias.

## ROLLBACK_PLAN

1. Reverter os commits da etapa, rebuildar o frontend e reiniciar os dois serviços. A tela volta às
   cinco colunas, com "só mensagem, sem atendimento".
2. Nada a desfazer no banco.
3. Se só o resumo da noite sair diferente: reverter o commit que moveu a função do desfecho; a tela
   volta a mostrar "sem saída" só depois das 23:40.

## Manual de uso

O manual `docs/manuais/recepcao.md` passa a dizer errado: que a lista é "um contato por número, quem
falou ou recebeu mensagem"; as colunas Último atendimento e Mandado para; as dez situações do filtro; os
onze cartões; e que "OlivIA sem saída" só aparece no dia seguinte.

1. **Para que serve.** Ver quem chamou a empresa no WhatsApp, quem atendeu, como a conversa terminou, e
   achar de imediato as que precisam de alguém olhar.
2. **Quem usa e quando.** O dono, durante o dia, para acompanhar o atendimento e a OlivIA; e depois de
   um envio do Marketing, para ver o que aconteceu com quem voltou.
3. **O caminho comum.**
   1. Abra Recepção: os últimos 7 dias, a conversa mais recente em cima.
   2. Olhe a coluna Atenção, ou toque no cartão "pedem atenção".
   3. Clique na linha para ler a conversa inteira.
   4. Para falar com a pessoa, clique em "Conversar no WhatsApp", na coluna Quem.
   5. Para achar alguém, digite o nome da pessoa ou da empresa na busca.
4. **O que significa cada sinal.**
   - **OlivIA sem saída:** ela conversou e a pessoa ficou sem contato, sem ficha e sem resposta final.
     Vale ler a conversa.
   - **fala recusada:** ela ia dizer algo que não pode, e o sistema trocou a frase.
   - **algo não saiu:** uma mensagem, uma ficha ou um relatório nosso não chegou.
   - **não foi atendido:** a pessoa respondeu Não à pesquisa, ou avaliou Ruim.
   - **voltou e parou:** cliente da carteira que respondeu a um envio e não continuou. É a hora de
     ligar.
   - **parou no meio (cinza):** entrou no menu e não escolheu até o fim. A maioria é desistência.
   - **em andamento:** a última mensagem tem menos de 30 minutos; ainda não há desfecho.
   - **Sem selo:** terminou bem, ou ainda está em andamento. Não quer dizer que a pessoa ficou
     satisfeita: quer dizer que nenhum dos seis sinais apareceu.
   - **Faixa em branco:** não é cliente, não tem faixa no ERP, ou a leitura do dia ainda não trouxe.
5. **O que a tela NÃO faz.** Não responde nem escreve a ninguém. Não mostra quem só recebeu um envio e
   não voltou: isso é a tela de Envios. Não sabe se quem cuida do cliente falou com ele depois. Não
   junta as pessoas de uma empresa numa linha só.

## Próximo passo

`/writing-plans`, em sessão própria; a execução em outra.
