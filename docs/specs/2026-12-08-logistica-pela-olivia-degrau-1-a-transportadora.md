# Logística pela OlivIA, primeiro trecho: o contato de logística reconhecido, e a transportadora atendida pelo contexto

**Data:** 2026-12-08
**Chamado:** #2520 — a metade do AxiaAtende; a do ERP é o #2521, com spec própria no AxiaGestão
**Status:** PROPOSTO

## Contexto

O dono, em 08/12/2026, encabeçou o projeto: *"O Benedito faz a logística, mas nem tudo é frete. Tem a
carga, o recebimento, a parte que vai originar lá com o produtor (...) às vezes tem o contato com o
cliente, quando é a venda, a saída (...) e aí a gente tem que começar a pensar de que forma atender esses
contatos pela OlivIA."* O horizonte dele: os telefones paralelos somem, tudo converge para o número fixo, o
Benedito acompanha pelo AxiaAtende em vez do celular, e a OlivIA abre chamado interno quando precisa de
outra pessoa. A logística vem primeiro *"porque ela permite a gente errar um pouco mais agora: o
transportador é fornecedor, a gente ajusta, corrige e vai calibrando a OlivIA"*.

As decisões dele no desenho:

- **como a conversa chega:** *"a gente vai pelo caminho B [o contato vem, por qualquer forma] e deixa os
  dois prontos"* (o sistema falar primeiro, por evento, fica preparado);
- **reconhecer é o centro:** *"quando o Jardel vier, seja por qual forma, a gente tem que estar ligado:
  Jardel, transportadora X, essa transportadora tem um CT-e ativo, ou tem um frete fechado e está em
  deslocamento"*; o contato é *"validado no cadastro pelo operador humano"*;
- **o limite:** *"o contato dele pode ser hackeado, então ele vai ter que ter uma limitação naquilo que
  fala, no acesso que tem"*;
- **o que ela pode dizer:** *"depende do contexto"* (frete novo, frete fechado, carga em andamento);
- **finalidade nova no cadastro:** *"vamos criar um logística"*; para o cliente, quem trata a entrega é
  *"aquele que assina a nota fiscal"*.

Hoje (lido em `C:\AxiaAtende\backend` em 08/12/2026):

- a agenda (`agenda.atualizar`) é lida do ERP ao subir e às 06:00, e guarda número, cadastro, papéis
  (equipe, representante, cliente, produtor, fornecedor), o setor e o nome do contato, o responsável, o
  grupo e a faixa. **Não guarda a finalidade do contato, e não há papel de transportadora**;
- a OlivIA tem três modos: quem é de fora (`olivia.atender`), o cliente da carteira (`olivia.carteira`) e
  quem é da casa (`casa.atender`). O número de um fornecedor ou de um produtor que não é cliente é tratado
  como **de fora**: ela não sabe quem é;
- dos fretes, ela conhece só os **liberados** para cotação (`fretes_erp`, cópia do ERP a cada minuto,
  #2128), sem valor e sem a outra ponta, e pode colher a proposta do transportador (chave desligada);
- o que a logística manda hoje pelo número fixo: o banner do frete liberado e o pedido de CT-e, ao
  WhatsApp de quem cuida de fretes (#2445, #1128).

## Os fios que encostam

**O que a etapa escreve, e quem mais escreve ali**

- `atendimento.agenda`: ganha a coluna das finalidades do contato, e o papel `transportadora` chega dentro
  de `papeis`. Só `agenda.atualizar` escreve (as telas, trocando a tabela inteira). Leem
  `agenda.reconhecer`, `interesse.do_cadastro`, `interesse.quem_cuida`, `internos.quem_e`,
  `relatorio_erp.codigo_do_relatorio`, `responsavel_do_dia.da_agenda` (#1288), a tela de Envios (a faixa e
  o comprador) e a de Recepção (o tipo de pessoa).
- Uma tabela **nova**, a cópia dos fretes contratados e em rota por transportadora. Escrevem as telas (no
  mesmo laço dos fretes liberados); lê o recepcionista.
- Uma tabela **nova** das fichas de logística (o que o contato trouxe e a quem foi). Escreve o
  recepcionista.
- `atendimento.conversas`: a conversa do contato de logística nasce conduzida pela OlivIA, como as outras.
- `atendimento.ajustes`: uma chave nova, com ficha em `backend/chaves.py`.

**Quem volta depois**

- A leitura da agenda, que passa a rodar **de hora em hora**: é quando o contato marcado pelo Benedito
  passa a ser reconhecido. Depois de cada leitura roda também o `responsavel_do_dia.seguir` (#1288), que é
  idempotente.
- O laço dos fretes das telas, a cada minuto: troca a cópia dos fretes em andamento.
- O vigia das 23:40 (`olivia.fechar_dia`) e a tela de Recepção, pela função comum do desfecho
  (`desfecho.terminou_bem`): a conversa de logística termina bem com a ficha entregue.
- A pesquisa de atendimento das 4h30: não se aplica a esta conversa (não há link de contato).

## O universo medido

Banco do AxiaAtende (leitura `axiaatende_ro`) e do ERP (leitura), 08/12/2026. Medições em
`C:\SuporteAxia\docs\medicoes\2026-12-08-2520-*.py`, com a saída ao lado.

| O quê | Quanto |
|---|---|
| Mensagens recebidas em 90 dias / números | 1.935 / 307 |
| De quem está fora do cadastro | 1.311 mensagens, 266 números |
| De produtor cooperante | 3 mensagens, 2 números (os dois também clientes) |
| De fornecedor que não é cliente | 0 |
| Transportadoras movimentadas no ERP desde julho | 19 (14 com celular em algum contato) |
| Produtores ativos | 38 (34 com celular) |
| Contatos com finalidade de logística | 0 (a finalidade não existe) |
| Fretes lançados no ERP / com transportadora | 11 / 2 |
| Clientes ativos com celular no contato de Assinatura e entrega | 560 de 1.041 |

O que os números dizem: a logística do cadastro **não passa pelo número fixo hoje**; passa pelo celular de
quem negocia. O único cooperante que escreveu algo de substância (Alfonso, 19/11: *"Quais são todos os meus
lotes de centeio e aveia?"*) respondia a um documento que a empresa tinha mandado pelo número fixo. O que
chega de frete é transportador de fora, pela Fretebras.

Não medido: quantos números são, ao mesmo tempo, contato de transportadora e cliente ou equipe (decide a
precedência entre os modos; é passo do plano, depois de o ERP mandar o papel); quantos fretes estarão
contratados quando a etapa subir.

## Conformidade com o Manual legal

não se aplica: reconhecimento de contato e leitura do estado de um frete, sem regra tributária. A contra-nota
e a nota de transferência por agente são o quinto degrau do projeto, com desenho próprio.

## Conformidade com a casa

- **R7 — muda.** Trecho lido (`C:\AxiaSecurity\RESPONSABILIDADES.md`): *"a política nomeia o provedor como
  parte (o que vai ao modelo é processado e guardado por ele)"*. Passa a ir ao modelo uma classe de dado
  nova: **o nome e o endereço da outra ponta de um frete contratado** (o produtor da coleta, ou o cliente
  da entrega), além do nome da transportadora e do contato. A política de uso de IA
  (`C:\AxiaSecurity\docs\governanca\politica-uso-ia.md`) ganha essa frase, **como passo do plano**.
- **R3 — conforme.** Trecho lido: *"Segredo é legível só por quem executa"*. Nenhum segredo novo: as telas
  usam o agente `ATENDIMENTO` de sempre; o recepcionista continua sem o segredo do ERP.
- **R2 — conforme.** Trecho lido: *"Todo dado vivo tem cópia verificada, em disco e fora, e a restauração foi
  ensaiada"*. As tabelas novas nascem no banco do atendimento, já coberto; a cópia dos fretes é refeita a
  cada minuto a partir do ERP.
- **R4 — conforme:** nenhuma porta, serviço ou saída nova.

## Decisão

- **D1. Quem é contato de logística.** O número que o cadastro do ERP marca com a finalidade **Logística**
  num cadastro de transportadora, de fornecedor ou de produtor. Marcar a finalidade é ato de uma pessoa, na
  ficha do ERP: é essa a validação. Para o **cliente**, o contato de logística é o de Assinatura e entrega
  (fica para o trecho do cliente; ver Escopo).
- **D2. A agenda traz a finalidade e a transportadora, e é lida de hora em hora.** Cada linha ganha as
  finalidades do contato; o papel `transportadora` chega nos papéis. Sem os campos na resposta do ERP (o ERP
  sem o #2521), o atendimento grava vazio e ninguém é reconhecido: nada muda.
- **D3. O modo logística.** O contato de logística que escreve ao número da empresa conversa com a OlivIA
  num modo próprio, com instrução própria. Precedência: quem é da casa continua no modo casa; o contato de
  logística de uma transportadora entra no modo logística mesmo que o cadastro também seja cliente. O
  transportador **sem cadastro** continua como hoje (o modo de quem é de fora, com os fretes liberados).
- **D4. O que ela sabe de quem escreve.** O primeiro nome do contato, a transportadora (ou o produtor, ou o
  fornecedor), a cidade, e que é o contato de logística dali. Não pergunta "com quem eu falo".
- **D5. O que ela pode dizer depende do contexto**, e o contexto vem do ERP, não da conversa:

  | Contexto, no ERP | O que ela sabe e pode dizer | O que ela faz |
  |---|---|---|
  | **Nenhum frete com esta transportadora** | Os fretes liberados para cotação: rota, data, peso, volumes, caminhão (o que vai no banner) | Confirma a carga e colhe a proposta, como no #2128 |
  | **Frete contratado com ela, ainda não em rota** | O mesmo, **mais a outra ponta**: quem é e onde é a coleta ou a entrega, e a data | Responde o que ele precisa para chegar lá; o que não souber, leva a quem cuida de fretes |
  | **Frete em rota com ela** | O mesmo | Recebe o que ele traz (chegada, atraso, nota em mãos, problema) e leva a quem cuida de fretes, com a carga identificada |

  Em qualquer contexto, **nunca**: valor de frete, telefone ou contato de terceiro, arquivo de documento,
  frete de outra transportadora, nada de cliente ou de produtor que não seja a outra ponta do frete dele.
- **D5a. O documento é online: ela confere, não recebe.** Dono, 08/12/2026: *"se o contato diz 'NF do
  produtor emitida', ela sabe ver se está na fila; 'segue CT-e': ok, eu não baixo CT-e por aqui, por
  segurança, mas consigo ver online assim que a Sefaz liberar; ou: já vi o CT-e aqui, Jardel."* Para cada
  frete em andamento da transportadora, a cópia traz **o estado dos documentos como o ERP os vê** (D7): se a
  nota do produtor da coleta já chegou, e se o CT-e daquele frete já chegou. Com isso ela responde uma de
  duas coisas: "já vi aqui" (com o número, quando houver), ou "ainda não apareceu; aparece assim que a Sefaz
  liberar". **Arquivo de nota ou de CT-e mandado na conversa não é baixado:** ela diz que por segurança não
  recebe documento por ali e que confere pelo sistema. O boleto em PDF de fornecedor continua pelo caminho
  dele (#1952), que não muda.
- **D5b. O contato da outra ponta: pronto, e desligado.** Dono, 08/12/2026: *"em algum momento ela vai
  precisar passar contato sim, da outra ponta; vamos deixar pronto, só desligado."* Uma segunda chave,
  `olivia.logistica_passa_contato`, que nasce desligada e só vale com a do modo logística ligada. Ligada,
  e **só para frete contratado ou em rota com aquela transportadora**, ela ganha uma ferramenta que entrega
  o **cartão de contato** de quem trata da carga na outra ponta: o contato de Logística do produtor (coleta)
  ou o de Assinatura e entrega do cliente (entrega). O cartão sai pelo código, depois da frase dela; **o
  número nunca vai ao modelo nem aparece no texto**. Sem contato cadastrado na outra ponta, a ferramenta diz
  isso e ela leva o pedido a quem cuida de fretes. Com a chave desligada, a ferramenta não existe, o
  telefone **não é copiado** do ERP (D7) e vale a regra de cima: ela não passa contato de terceiro.
- **D6. O limite mora no código.** O recepcionista só entrega ao modelo os fretes da transportadora do
  cadastro em que aquele número é contato de logística. O que não é entregue não pode ser dito.
- **D7. A cópia dos fretes em andamento.** As telas, no laço de um minuto, buscam no ERP os fretes
  contratados e em rota (#2521) e trocam a cópia: a transportadora, a carga curta ("carga 189"), a direção,
  a situação, a rota, a data, a carga em números, a outra ponta (nome, cidade e endereço) e o estado dos
  documentos (a nota da outra ponta e o CT-e: chegou, com o número e a hora, ou não chegou). **Sem valor, e
  sem o documento em si:** só o fato de ele ter chegado. O nome e o telefone do contato da outra ponta só
  são pedidos ao ERP, e copiados, com a chave da D5b ligada.
  O ERP fora mantém a cópia anterior, com a hora; cópia velha, ela diz que não consegue conferir agora.
- **D8. A ficha de logística.** O que o contato trouxe vai a quem cuida de fretes (o destino de Fretes da
  tela Destinos) como ficha: quem é, de qual transportadora, de qual carga, e o que disse, com as palavras
  dele. Dentro da janela de 24 h de quem recebe, como texto; fora, pelo modelo do resumo. A ficha sai de
  novo, marcada atualizada, quando entra coisa nova.
- **D9. Ela não promete o que o código não fez.** A fala "avisei", "já passei" antes de a ficha ter saído
  entra na trava de fala, como na carteira.
- **D10. O contato de logística de produtor ou de fornecedor** (que não é transportadora) é reconhecido do
  mesmo jeito (D4) e atendido em **recebe e encaminha**: ela não tem fato do ERP para ele nesta etapa, anota
  o que ele trouxe e leva a ficha a quem cuida de fretes.
- **D11. O sistema falar primeiro fica preparado, e não nesta etapa.** O reconhecimento é pelo número, não
  por link nem por toque: a resposta a qualquer mensagem que a empresa mande ao contato (o banner, o pedido
  de CT-e, uma mensagem de evento futura) cai no modo logística sem peça nova.
- **D12. As chaves.** `olivia.atende_logistica`, nasce desligada (ausente = desligada), liga e desliga pela
  tela Chaves, com ficha em `backend/chaves.py`. Desligada, o contato de logística é tratado como hoje. E
  `olivia.logistica_passa_contato` (D5b), também desligada, com a primeira como pré-requisito.
- **D13. Recepção e vigia.** Na tela de Recepção, o tipo de pessoa ganha "transportadora" e "logística", e o
  assunto, "logística". O resumo das 23:40 conta as conversas de logística, as fichas entregues e as que
  não saíram.

## Lançar manual

não se aplica: a etapa não cria tela que recebe dado por leitor, API ou IA. O que a OlivIA colhe vai como
ficha a uma pessoa; quem lança no ERP continua sendo essa pessoa.

## Escopo desta etapa

**Dentro:** D1 a D13 no AxiaAtende: a migração (a coluna das finalidades, a cópia dos fretes em andamento, as
fichas de logística), `agenda.atualizar` lendo os campos e rodando de hora em hora, o cliente da porta em
`erp.py`, o laço das telas, o reconhecimento, o modo logística (instrução, fatos, ferramentas), a ficha, a
trava de fala, a chave, a Recepção, o vigia, os testes, o manual e a frase na política de IA.

**Fora (os próximos trechos do #2520, cada um com spec própria):**
- o contato de entrega do **cliente** (Assinatura e entrega) no modo logística;
- o **sistema falar primeiro** por evento (frete posto em rota, coleta marcada, entrega marcada);
- a OlivIA abrir **chamado interno** ou avisar a outra ponta (o atraso que precisa chegar ao produtor);
- a **consulta** sob demanda ao ERP além do frete em andamento (a nota de uma entrega antiga, o boleto) e a
  fila de perguntas com catálogo;
- a **tela do Benedito** no AxiaAtende para acompanhar a logística;
- os **agentes fora de hora** (contra-nota, nota de transferência);
- a mensagem de ausência do WhatsApp do Benedito (configuração do aplicativo dele).

**Fora, do ERP (#2521):** a finalidade Logística na ficha, o cartão "Sem contato de logística", os campos
novos da agenda e a porta dos fretes em andamento.

## Impacto em produção

- **Serviços:** `axiaatende-recepcionista` e `axiaatende-backend` reiniciam uma vez. Com a chave desligada,
  nada muda para quem escreve.
- **Dados:** uma migração (uma coluna, duas tabelas). A agenda é relida ao subir.
- **Ordem:** o AxiaAtende pode subir antes do ERP, com a chave desligada. A chave só serve com o #2521 no ar,
  a agenda relida e ao menos um contato marcado como Logística.
- **Carga:** a agenda passa de 1 para 24 leituras por dia (1.167 linhas cada).
- **Dado em repouso:** o nome e o endereço da outra ponta dos fretes em andamento passam a ficar no banco do
  atendimento, que é o do processo exposto. Hoje são 2 fretes com transportadora.

## ROLLBACK_PLAN

1. **Desligar a chave** `olivia.atende_logistica` na tela Chaves: na hora, sem restart. O contato de
   logística volta a ser tratado como hoje; as fichas já entregues ficam.
2. Voltar a agenda a uma leitura por dia: reverter o commit dela e reiniciar as telas.
3. Defeito de código: reverter os commits e reiniciar os dois serviços.
4. A `_VOLTA` da migração: saem a coluna, a cópia e as fichas de logística.
5. O que não se desfaz: o que a transportadora já ouviu.

## Manual de uso

O manual `docs/manuais/olivia.md` diz hoje que ela conversa com quem é de fora, com o cliente da carteira e
com quem é da casa. Passa a faltar o quarto: o contato de logística.

1. **Para que serve.** A transportadora que tem frete com a empresa fala com o número fixo e é reconhecida:
   não precisa dizer quem é, recebe o que precisa para coletar ou entregar, e o que ela avisa chega a quem
   cuida de fretes com a carga identificada.
2. **Quem usa e quando.** O contato de logística da transportadora, quando quer cotar uma carga, saber onde
   coletar ou entregar, ou avisar o que aconteceu no caminho. Quem cuida de fretes, que recebe a ficha.
   Quem mantém o cadastro: é marcar o contato como Logística que faz a pessoa ser reconhecida.
3. **O caminho comum.**
   1. No ERP, alguém marca o contato da transportadora como Logística.
   2. Em até uma hora, o atendimento passa a reconhecer aquele número.
   3. O contato escreve ao número da empresa.
   4. A OlivIA o trata pelo nome e sabe a transportadora e o frete que há com ela.
   5. Ela responde o que cabe no contexto e leva a quem cuida de fretes o que ele trouxe.
4. **O que significa cada sinal.**
   - Na Recepção, tipo **transportadora** ou **logística**: o número é contato de logística de um cadastro.
   - Assunto **logística** e "ficha enviada a <nome>": o que ele trouxe chegou a quem cuida de fretes.
   - **"Não consigo conferir agora"** na fala dela: a cópia dos fretes está velha (o ERP não respondeu).
   - **Transportadora tratada como desconhecida:** o contato não está marcado como Logística, a marca foi
     feita há menos de uma hora, ou a chave está desligada.
   - **Ela não deu o endereço:** o frete não está contratado com aquela transportadora no ERP.
   - **"Já vi o CT-e aqui"** ou **"já vi a nota aqui":** o documento chegou ao ERP pela Sefaz.
   - **"Ainda não apareceu":** o ERP ainda não recebeu o documento; ela confere de novo quando perguntarem.
5. **O que NÃO faz.** Não fala valor de frete. Não passa telefone de produtor nem de cliente (com a chave
   "passa o contato da outra ponta" ligada, entrega o cartão de quem trata da carga do frete dele, e só
   esse). Não manda
   documento, e não baixa nota nem CT-e mandados na conversa: confere pelo sistema. Não fala de frete de outra transportadora. Não avisa o produtor nem o cliente do que a
   transportadora disse: leva a quem cuida de fretes. Não lança nada no ERP. Não reconhece o motorista
   autônomo sem cadastro: esse continua sendo atendido como quem é de fora.

Para quem cuida: a chave `olivia.atende_logistica`, na tela Chaves, e que ela só serve com o #2521 no ar.

## Próximo passo

Aprovação do dono; depois `/writing-plans` em sessão própria, e a execução em outra.
