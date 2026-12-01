# O cliente do cadastro fala sempre com a OlivIA

**Data:** 2026-12-01
**Chamado:** #2129
**Status:** APROVADO

## Contexto

O dono, em 01/12/2026: *"Vamos subir mais um degrau da OlivIA. Ela hoje já conhece a carteira, então
cliente de carteira fala sempre com ela, ela tira dúvidas dentro do que ela já conhece, encaminha para
o canal quando é necessário, dentro daquilo que todas as versões da OlivIA já conhecem da empresa,
inclusive a parte técnica de produtos, com dicas básicas. Eu vou ficar de olho; se errarmos eu chamo o
cliente e ajusto e recalibramos aqui."* E, sobre quem entra: *"vamos subir o degrau para os 705 do
cadastro"*.

É o caminho que a spec do #1754 deixou de fora (*"a OlivIA atender todo cliente da carteira, fora do
boletim"*). Hoje há três tratamentos para quem é cliente:

- **No boletim** (#1754): quem tocou "Quero saber mais", ou escreveu em até 7 dias depois dele, fala com
  a OlivIA no modo carteira (`olivia.carteira`, `interesse.do_boletim`).
- **Com envio recente:** quem recebeu um envio nos últimos 30 dias e escreve cai no portão do cliente
  (`motor.portao_do_cliente`, #1189): a linha de quem cuida dele e o menu do cliente.
- **No cadastro, sem envio recente:** é atendido como alguém de fora. A OlivIA pergunta se é produtor,
  revenda ou corretor, e o estado, a quem já compra da casa.

## Os fios que encostam

Lido em `C:\AxiaAtende\backend` em 01/12/2026.

**O que a etapa escreve, e quem mais escreve ali**

- `atendimento.interesses`: hoje `destinatario_id` é `NOT NULL` e aponta para a linha do envio.
  Escrevem `interesse.abrir` (nasce com a conversa), `interesse.anotar` e `interesse.mandar`. A etapa
  passa a criar a linha também para o cliente sem linha de envio. **Quem lê para decidir:**
  `interesse.e_da_carteira` (é por ter a linha que a conversa é "da carteira": `olivia.carteira`,
  `olivia.travou`), `eventos_erp` (o que vai ao Relacionamento do ERP), o vigia `fechar_dia` e as fichas.
- `atendimento.agenda`: um escritor, `agenda.atualizar` (processo das telas, ao subir e às 06:00), que
  apaga e regrava tudo. Leem `agenda.reconhecer` (o retrato que a conversa guarda), `internos` (quem é
  da casa, pelo papel `equipe`) e `logos`. A etapa acrescenta três colunas, preenchidas quando o ERP
  passar a mandá-las (#2133).
- `atendimento.conversas`: `conduzida_por = 'olivia'` e o nó `raiz_carteira`, como `interesse.abrir`
  já faz.
- `atendimento.ajustes`: uma chave nova.

**Quem volta depois**

- O portão do cliente (#1189) vem logo depois no motor: se a OlivIA não responder (API fora, erro antes
  da primeira fala), ele atende quem tem envio recente, como hoje. É a rede.
- O vigia das 23:40 (`fechar_dia`) conta as conversas da carteira, os interesses e as fichas com erro.
- `eventos_erp` leva ao ERP a resposta de quem tem linha de envio; o cliente sem linha de envio não
  tem para onde ir no Relacionamento nesta etapa.
- A retomada de conversa parada e a pergunta das 4h30 valem para a conversa nova como para as outras.
- O modo casa (#2052) e o tratador de boleto (#1952) vêm antes no motor e não mudam.

## O universo medido

Banco de produção do AxiaAtende, leitura `axiaatende_ro`, 01/12/2026.

| O quê | Quanto |
|---|---|
| Linhas da agenda do ERP (lida às 06:00) | 1.152, em 1.022 números |
| Linhas com o papel `cliente` | 705, em **584 números** |
| Desses, com o papel `equipe` | 8 |
| Desses, com o papel `representante` (sem equipe) | 11 |
| **Entram** (cliente, sem equipe nem representante) | **565 números** |
| Entram e também são `produtor` | 26 |
| Números de cliente em mais de um cadastro | 49 |
| Entram **com** responsável conhecido no atendimento (linha de envio) | 96 |
| Entram **sem** responsável conhecido | 469 |
| Setor do contato nas linhas de cliente | comercial 668, financeiro 33, outro 4 |
| Números que receberam envio em 30 dias (a população do portão) | 81 |
| Vezes que o portão respondeu desde 29/10 | 6, a 6 números |
| Conversas de número com papel cliente, em 60 dias | 38 de 397; a OlivIA conduziu 2 |
| Conversas no modo carteira até hoje | 4, todas provas do dono (24 e 25/11) |

Das 6 respostas do portão, duas tinham assunto e pararam no meio: *"Assim que tiver as condições me
passa, vamos reservar volume mais cedo"* (09/11) e *"Quais são todos os meus lotes de centeio e aveia?
Para saber qual espécie e volume que foi reprovado"* (19/11).

Não medido: quantos dos 469 têm responsável no ERP (o banco do ERP não foi lido); e o comportamento do
modo carteira depois do conserto de 25/11, que não tem conversa gravada em produção.

## Conformidade com o Manual legal

não se aplica: atendimento e registro de interesse comercial, sem regra tributária. A pergunta de lei
sobre avisar clientes de que há um operador de IA no exterior continua em aberto na política da casa
(#1584), como na spec do #1754.

## Conformidade com a casa

- **R7 — muda.** Trecho lido (`C:\AxiaSecurity\RESPONSABILIDADES.md`): *"a política nomeia o provedor
  como parte (o que vai ao modelo é processado e guardado por ele) e classifica o dado em cinco
  classes; cada uso de IA de `design\agentes.json` diz o provedor e a classe mais alta que manda"*. A
  política descreve hoje a conversa da OlivIA com o cliente **do boletim**. Com esta etapa o nome do
  contato, o nome do cadastro e o papel de **todo cliente do cadastro que escrever** vão ao modelo.
  **Passo do plano, antes de a chave ligar:** `politica-uso-ia.md` ganha a linha deste fluxo, a ficha
  da OlivIA no inventário é atualizada e `design\agentes.json` é conferido.
- **R3 — conforme.** Trecho lido: *"Segredo é legível só por quem executa"*. Nenhum segredo novo: a
  agenda já é lida pelo processo das telas com o agente `ATENDIMENTO`, e o recepcionista, que a
  internet alcança, continua sem carregar o segredo do ERP.
- **R2 — conforme:** as colunas novas nascem no banco do atendimento, já coberto pelo backup.
- **R4 — conforme:** nenhuma porta, serviço ou saída nova.

## Decisão

- **D1. Quem.** O número que está na agenda do ERP com o papel `cliente` e **sem** `equipe` nem
  `representante` em nenhum cadastro daquele número; que não é interno nem consultor do piloto.
- **D2. A entrada.** O **texto** que abriria conversa (o áudio de fora transcrito chega como texto). O
  toque em botão, a reação, a foto e o arquivo seguem o caminho de hoje. Quem tem outra conversa em
  curso continua nela.
- **D3. A ordem.** No motor, no mesmo ponto do modo carteira de hoje: depois do que é da casa e do
  boleto, **antes** do portão. O boletim (#1754) tem precedência: quem recebeu um boletim com "Quero
  saber mais" nos últimos 7 dias é atendido com a linha daquele envio, como hoje.
- **D4. O que ela sabe.** O primeiro nome do contato (ou do cadastro, se o contato não tem nome), o
  nome do cadastro, o setor do contato (comercial ou financeiro), quem cuida dele quando houver, a
  linha de culturas da casa e o texto da parceria. **Não** sabe pedido, nota, boleto, carga,
  faturamento nem histórico, e não tem ferramenta de busca. Para o número em mais de um cadastro, ela
  sabe que é cliente e **não** diz de qual cadastro.
- **D5. O que ela responde.** O que está na base da empresa, inclusive o básico técnico de produto
  (uma ou duas frases, sem inventar), e o que o texto da parceria diz da safra. Preço, quantidade,
  prazo, estoque e recomendação para a área do cliente são com quem cuida dele.
- **D6. O que ela faz.** As ferramentas do modo carteira de hoje: anotar o interesse (a linha inteira
  da casa), passar o contato de quem cuida dele, oferecer as opções do cliente (carga e entrega,
  boleto e nota, qualidade, falar com a empresa) e encerrar. Mandar o material só existe com boletim.
- **D7. Quem cuida dele**, nesta ordem: o responsável que a agenda trouxer (#2133, quando existir); o
  da linha de envio mais recente daquele número; e, sem nenhum, **o destino de "Falar com a empresa"**
  (decisão do dono, "A": provisório até o ERP mandar o responsável).
- **D8. A ficha.** Todo interesse declarado gera ficha, do código, a quem cuida do cliente (D7). O
  título diz de onde veio: "Interesse no boletim" ou "Interesse de cliente da carteira". A fala que diz
  que avisou sem a ficha ter saído continua trocada.
- **D9. O portão.** Com a chave ligada, ele deixa de ser o primeiro a responder a quem D1 alcança. Fica
  como rede (a OlivIA não respondeu) e para quem recebeu envio e não está no cadastro como cliente.
- **D10. A chave.** `olivia.carteira_sempre`, ajuste no banco, nasce `false`, liga e desliga por
  `scripts\olivia.py` sem restart, aparece no `/saude`, e só vale com `olivia.atende_carteira` ligada e
  o texto da parceria aprovado.
- **D11. O vigia.** O resumo do dia conta essas conversas junto das da carteira.
- **D12. O ERP manda quem cuida.** Chamado #2133 (AxiaGestão): a agenda passa a trazer o responsável
  de cada cadastro. Esta etapa lê o campo quando ele vier e funciona sem ele.

O dono acompanha as conversas e recalibra na sessão, como vem fazendo com quem é de fora.

## Escopo desta etapa

**Dentro:** D1 a D12 do lado do AxiaAtende; a migração com `_VOLTA`; o script da chave; os testes; o
manual; a política de IA e o inventário (AxiaSecurity).

**Fora:**
- a rota do ERP que manda o responsável (#2133);
- o interesse de quem não tem linha de envio aparecer no Relacionamento do ERP;
- ela conhecer pedido, carga, boleto, lote ou histórico do cliente (degrau seguinte, com spec própria);
- o produtor cooperante ter atendimento próprio: os 26 entram como clientes, e a pergunta de lote
  reprovado vai à opção Qualidade;
- o cliente que escreve por arquivo, foto ou toque;
- trocar o menu do cliente ou os destinos dele.

## Impacto em produção

- **Serviços:** `axiaatende-recepcionista` e `axiaatende-backend` reiniciam uma vez (a migração roda
  no arranque). Com a chave desligada, nada muda para ninguém.
- **Dados:** uma migração (colunas em `interesses` e em `agenda`, a chave). Nenhuma linha existente
  muda.
- **IA:** as conversas usam a mesma chamada (`conversar`, Sonnet) e o mesmo teto de gasto da chave. O
  volume medido é pequeno: 38 conversas de cliente em 60 dias.
- **Pessoas:** os representantes passam a receber ficha de interesse fora do boletim; o destino de
  "Falar com a empresa" recebe as fichas e os contatos de quem não tem responsável conhecido.

## ROLLBACK_PLAN

1. **Desligar a chave** `olivia.carteira_sempre` (`scripts\olivia.py desligar-carteira-sempre`): na
   hora, sem restart. Volta o portão para quem tem envio recente e o atendimento de quem é de fora
   para o resto. O boletim continua como está.
2. Defeito de código: reverter os commits e reiniciar os dois serviços.
3. A `_VOLTA` da migração: saem as colunas novas e a chave, e `interesses.destinatario_id` volta a
   `NOT NULL`. **Antes**, as linhas de interesse sem linha de envio têm de ser apagadas ou a `_VOLTA`
   recusa: elas não cabem no formato antigo.
4. O que não se desfaz: as fichas já enviadas e o que o cliente já ouviu.

## Manual de uso

O manual `docs/manuais/olivia.md` diz hoje que ela atende o cliente da carteira só na conversa do
boletim, e `docs/manuais/recepcao.md` descreve o portão como o caminho de todo cliente que escreve. Os
dois passam a dizer errado, e o plano os corrige.

1. **Para que serve.** O cliente que escreve ao número da empresa é reconhecido e atendido como
   cliente: tira a dúvida simples na hora e chega a quem cuida dele já com o assunto dito. Sem isso
   ele recebe um menu, ou é tratado como desconhecido.
2. **Quem usa e quando.** O contato de um cliente do cadastro, a qualquer hora em que escrever. O
   representante, que recebe a ficha. O dono, que lê o resumo do dia e as conversas na Recepção.
3. **O caminho comum.**
   1. O cliente escreve.
   2. A OlivIA responde pelo nome, tira a dúvida que estiver na base, ou pergunta o que falta.
   3. Se ele disser o que quer comprar, ela anota e quem cuida dele recebe a ficha.
   4. Se o assunto for carga, boleto, nota ou qualidade, ela oferece a opção do cliente.
   5. Se ele pedir uma pessoa, recebe na hora o contato de quem cuida dele.
4. **O que significa cada sinal.**
   - Na Recepção, a conversa aparece com o cadastro reconhecido e a etiqueta **OlivIA falou**.
   - **Ficha "Interesse de cliente da carteira"** no WhatsApp do representante: veio de uma conversa
     fora do boletim. **"Interesse no boletim"**: veio do boletim.
   - A ficha chegando **ao destino de "Falar com a empresa"**: o cliente não tem responsável conhecido
     no atendimento. Não é erro; some quando o ERP passar a mandar quem cuida dele (#2133).
   - No resumo do dia, **carteira: N conversas, N com interesse, N fichas com erro**: agora soma as de
     dentro e as de fora do boletim.
   - **Ficha com erro:** quem cuida não recebeu, e a OlivIA não disse ao cliente que ele foi avisado.
   - Cliente que recebeu **o menu do cliente** em vez da OlivIA: a chave estava desligada, ou ela não
     conseguiu responder e o portão assumiu.
5. **O que NÃO faz.** Não fala de preço, quantidade, prazo nem estoque. Não consulta pedido, boleto,
   carga ou lote: oferece a opção do setor. Não diz de qual cadastro é o número que está em mais de
   um. Não substitui o representante: quem pede uma pessoa recebe o contato. Não atende por aqui a
   equipe nem os representantes, que têm caminho próprio.

Para quem cuida: a chave `olivia.carteira_sempre`, como ligar e desligar, e que ela depende da chave
da carteira e do texto da parceria aprovado.

## Próximo passo

`/writing-plans`, na sessão do desenho; a execução é em sessão própria.
