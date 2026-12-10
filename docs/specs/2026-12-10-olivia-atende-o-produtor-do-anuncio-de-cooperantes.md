# OlivIA atende o produtor que chega pelo anúncio de cooperantes
**Data:** 2026-12-10
**Chamado:** #2594
**Status:** APROVADO (dono, 10/12/2026)

## Contexto

O AxiaMarketing tem pronto o anúncio pago ANU-0001 (#2581): *"Procuramos produtor cooperante. Multiplique
semente com compra garantida."* O botão é "Enviar mensagem" e abre o WhatsApp da empresa. Quem tocar cai na
OlivIA, que hoje não sabe nada disso. O dono, 10/12/2026: *"OlivIA precisa saber desse anúncio, hoje ela
não sabe nada de produtor procurando parceria para multiplicação."*

O que o anúncio promete, e só isto (texto aprovado pelo dono em 10/12): nabo forrageiro e milheto; área a
partir de 80 hectares; compra garantida por contrato; semente fornecida; acompanhamento técnico do plantio
à colheita. Região mirada: Mato Grosso do Sul inteiro e um raio de 80 km de Londrina e de Maringá.

O que aconteceria hoje com quem tocar no anúncio (lido no código em 10/12):

1. **Ouviria que não há demanda.** A base manda "quem quer multiplicar sementes vai a Fornecedores"
   (`docs/olivia/base-da-empresa.md`, linha 85), e com `olivia.filtra_fornecedor` ligada quem se oferece em
   "Fornecedores > Ainda não sou" recebe `motor.SEM_DEMANDA`: *"No momento não temos demanda aberta para
   novos fornecedores"*.
2. **Seria tratado como comprador de região distante.** O DDD do Mato Grosso do Sul cai na regra 22a
   (`olivia.sonda_distante`): ela perguntaria o volume e, abaixo de 12 toneladas, encerraria.
3. **Ouviria "produtor ou empresa"** e seguiria a conversa de venda.

O #1609 (18/11) tentou este atendimento e foi recusado por falta do anúncio; o rascunho
`docs/olivia/multiplicacao-de-sementes-rascunho.md` ficou parado, e a OlivIA não o lê.

## Os fios que encostam

- **Quem lê a referência do anúncio.** `motor.Entrada.anuncio` guarda o `referral.source_id` da mensagem
  (#1098). Hoje só a vaga o usa (`vaga.vaga_aberta`, por `atendimento.vagas.anuncio_ids`). O número do
  anúncio de cooperante não pode coincidir com o de uma vaga; a vaga continua na frente.
- **Só a primeira mensagem traz a referência.** As seguintes são reconhecidas pela conversa aberta, como na
  vaga.
- **Quem decide antes e desviaria este produtor:** `motor.filtra_fornecedor` (a frase de sem demanda), a
  regra 22a e o portão de `passar_contato` (região distante), a qualificação de venda
  (`olivia.conduz_venda`), e a ficha de empresa (`olivia.ficha_de_empresa`). O modo cooperante entra antes
  dos quatro.
- **Quem está no cadastro (`quem_e`, #2543):** o cliente ou fornecedor reconhecido que toca no anúncio
  entra na conversa de cooperante do mesmo jeito; a ficha à DJ diz quem ele é no cadastro. Quem é da casa
  continua no modo casa.
- **O que a etapa escreve:** a ficha do cooperante (na tabela de fichas que o plano escolher: `leads`, com
  tipo novo, é a candidata — quem mais escreve ali é `olivia._ficha_de_fora`, e quem lê é `lead.tipo`,
  `lead.mandar`, a Recepção e o vigia). E os ajustes novos (D7, D8).
- **Quem volta depois:** a mensagem seguinte do produtor depois de a ficha sair (a ficha sai de novo,
  marcada atualizada); o agradecimento (`motor.depois_do_atendimento`); a resposta automática
  (`motor.automatica_a_mensagem_nossa`); a janela de 24 h de quem recebe a ficha.
- **`cooperante.py` é outra coisa** (#1664): a resposta padrão ao cooperante que já tem contrato e responde
  a um aviso. Está desligada e não muda. O nome novo não pode se confundir com ele.

## O universo medido

Banco do AxiaAtende, só leitura, 10/12/2026
(`C:\SuporteAxia\docs\medicoes\2026-12-10-2594-quem-chega-por-anuncio-e-quem-pede-multiplicacao.py`):

| | |
|---|---|
| Mensagens com referência de anúncio, 60 dias | 166, de 166 pessoas, em 3 anúncios (os três de vaga) |
| Chaves que a referência traz | `source_id`, `source_type`, `headline`, `image_url`, `media_type`, `source_url`, às vezes `ctwa_clid` |
| O `headline` que veio | "api.whatsapp.com" nos três: **não serve** para reconhecer; só o `source_id` serve |
| Quem escreveu sobre multiplicar semente ou ser cooperante, 60 dias | ninguém |
| `olivia.filtra_fornecedor` | ligada |
| O destino da DJ Agro Company | "Djeison de Oliveira" (destino 2, ativo), que já recebe o Comercial de SP, PR e revenda de SC |

Leitura: reconhecer pelo número do anúncio é caminho provado (166 de 166 caíram na vaga certa). O público é
novo: não há conversa real para calibrar antes de o anúncio sair.

## Conformidade com o Manual legal

Não se aplica: nenhuma regra tributária nem texto legal. O contrato de multiplicação não é tocado.

## Conformidade com a casa

- **R7 (agentes de IA), conforme.** Trecho lido (`C:\AxiaSecurity\RESPONSABILIDADES.md`): *"a política
  nomeia o provedor como parte (o que vai ao modelo é processado e guardado por ele) e classifica o dado em
  cinco classes; cada uso de IA de `design\agentes.json` diz o provedor e a classe mais alta que manda"*.
  Vai ao modelo o que o produtor escreve (município, área, cultura), a mesma classe da conversa de venda de
  hoje. O plano confere a linha do uso `olivia` em `design\agentes.json`.
- **R3, R4, R2, R9, R8:** não se aplica — sem segredo, serviço, porta, dado fora do banco já coberto pelo
  backup, sessão de agente ou projeto novo.

## Decisão

- **D1. O gatilho é o anúncio.** A mensagem cuja referência traz um número de anúncio registrado como de
  cooperante (D8) abre a **conversa de cooperante**. As mensagens seguintes daquela pessoa ficam nela.
- **D2. A segunda rede: o assunto.** Quem escreve, sem referência, que quer multiplicar semente, ser
  cooperante ou que viu o anúncio entra na mesma conversa, por uma ferramenta que o modelo aciona. A linha
  85 da base ("vai a Fornecedores, sem promessa") passa a valer só com a chave desligada.
- **D3. A precedência.** Casa → vaga → cooperante → o resto. A conversa de cooperante **não** passa pelo
  filtro de fornecedor, pela regra da região distante, pela pergunta "produtor ou empresa" nem pela ficha
  de empresa.
- **D4. A conversa é curta.** A primeira fala depois do toque é uma pergunta curta (dono, 08/12: "as
  pessoas leem pouco"): confirma o interesse e pergunta o município. Depois a área disponível, e se já
  planta nabo forrageiro ou milheto. **Cada pergunta uma vez**; o que a pessoa já disse não se pergunta. O
  nome vem do perfil do WhatsApp; ela não pede.
- **D5. O que ela pode dizer: as quatro promessas do anúncio, e só** (dono, 10/12, resposta "a"): nabo
  forrageiro e milheto, área a partir de 80 hectares; compra garantida por contrato; semente fornecida;
  acompanhamento técnico do plantio à colheita. **Nunca:** preço, data de plantio, número de padrão de
  qualidade, frete, unidade que recebe, promessa de contrato, nome de outro cooperante. A quem perguntar,
  ela diz que isso é combinado com quem cuida da cooperação, conhecendo a área. O guia dela é um arquivo
  novo e curto, `docs/olivia/cooperante.md`; o rascunho de 18/11 continua fora da leitura dela.
- **D6. Ninguém é recusado por ela** (dono, 10/12, resposta "a"). Todo produtor que respondeu vai à DJ. O
  **código** marca na ficha o que está fora do anúncio:
  - área abaixo de 80 hectares: "abaixo dos 80 ha do anúncio";
  - estado diferente de MS e de PR: "fora da região do anúncio";
  - PR: "conferir o raio de Londrina e Maringá" (o código não calcula a distância);
  - área ou município não ditos: "não informou".
- **D7. A ficha vai à DJ Agro Company** (dono, 10/12). O destino é um ajuste (`olivia.cooperante_destino`),
  que nasce apontando para o destino da DJ (hoje "Djeison de Oliveira"). A ficha diz: quem é (nome do
  perfil, número, e o cadastro, se houver), município e estado, área, o que já planta, as marcas da D6, o
  que escreveu, e que veio do anúncio de cooperantes (ou pelo assunto). Dentro da janela de 24 h de quem
  recebe, como texto; fora, pelo modelo `olivia_resumo`, que já existe. Depois de a ficha sair, o produtor
  recebe o cartão de contato da DJ. Mensagem nova do produtor: a ficha sai de novo, marcada atualizada.
- **D8. O número do anúncio vai do Marketing ao Atende sozinho** (dono, 10/12/2026, depois do plano: "essa troca
  de informação de número de anúncio precisa ser automatizada entre Atende e Marketing"; trocou a lista digitada
  na tela Chaves, que a primeira versão desta decisão previa).
  - No AxiaMarketing, o anúncio ganha "leva ao atendimento de" (nenhum ou `cooperante`), dito na proposta. O
    ANU-0001 nasce marcado `cooperante`.
  - O publicador, quando cria o anúncio na Meta e a cada mudança de estado (rodando, pausado, encerrado),
    avisa o Atende pela porta do pedido (`POST /pedido/anuncio`, com a chave `X-Axiaatende-Chave`): o código, o
    número da Meta, o atendimento e o estado. Atende fora do ar: tenta de novo na volta seguinte, até confirmar.
    A seta da casa não inverte: o Atende nunca chama o Marketing.
  - No Atende, a tabela `atendimento.anuncios` guarda o que chegou; é por ela que a OlivIA reconhece o anúncio
    de cooperante. O anúncio feito à mão no Gerenciador da Meta fica fora (é o caso das vagas hoje).
  - Até o aviso chegar, e para quem vem sem anúncio, vale a segunda rede (D2).
- **D9. Ela não promete o que o código não fez.** "Já passei", "avisei" antes de a ficha sair entra na
  trava de fala, como na carteira e na logística.
- **D10. A chave `olivia.atende_cooperante`**, ausente = desligada, na tela Chaves, com ficha em
  `backend/chaves.py`. Desligada, tudo como hoje.
- **D11. Recepção e vigia.** A Recepção ganha o tipo "cooperante"; o resumo das 23:40 conta as conversas de
  cooperante, as fichas entregues e as que não saíram.

## Lançar manual

Não se aplica: o número do anúncio vem do Marketing sozinho (D8), e a ficha vai a uma pessoa, que conduz a
negociação.

## Escopo desta etapa

**Dentro:** D1 a D11 no AxiaAtende; a metade da D8 no AxiaMarketing (o campo do anúncio e o aviso do
publicador); o guia curto `docs/olivia/cooperante.md`; a linha 85 da base; os testes; os manuais.

**Fora:** os anúncios feitos à mão no Gerenciador da Meta (as vagas); ela explicar o processo do
contrato (a resposta "b" do dono fica para depois, com conversas reais lidas); os números do padrão, o
frete e a unidade de entrega; recusar quem está fora do perfil; outros anúncios (venda, frete); a tela de
acompanhamento dos cooperantes captados.

## Impacto em produção

- Serviços: `axiaatende-recepcionista` e `axiaatende-backend`, um restart de cada; no AxiaMarketing,
  `axiamarketing-publicador` e `axiamarketing-backend`, os dois juntos (#1291). Migrações com `_VOLTA` nos dois.
- Com a chave desligada, nada muda. Ligada, muda só a conversa de quem chega pelo anúncio ou pelo assunto.
- **Fracasso silencioso a vigiar:** o anúncio no ar sem a marca de cooperante no Marketing (ou o aviso que
  não chegou) e a pessoa mandando só a frase pronta do botão — ela cairia no caminho antigo. O vigia do dia conta mensagem com referência de
  anúncio que não é de vaga nem de cooperante, e a Recepção a mostra.
- **Antes de esta etapa estar no ar, o anúncio não deveria ser publicado:** quem tocar ouve que não há
  demanda (Contexto, item 1).

## ROLLBACK_PLAN

1. Desligar `olivia.atende_cooperante` na tela Chaves: vale na mensagem seguinte, sem restart. As fichas já
   entregues ficam.
2. Para tirar o código: reverter os commits e reiniciar os dois serviços pela Porta-Ação.
3. Se houve migração, a `_VOLTA` dela, depois do passo 2.

## Manual de uso

- `docs/manuais/olivia.md`: seção nova "O produtor do anúncio de cooperantes" — quem entra, as três
  perguntas, o que ela diz e o que não diz, para quem vai a ficha, as marcas, a chave, e como registrar o
  número do anúncio. Corrigir a frase que manda quem quer multiplicar a Fornecedores.
- `docs/manuais/recepcao.md`: o tipo "cooperante".
- Para a DJ: um parágrafo, na devolução do chamado, dizendo o que a ficha traz e o que a OlivIA prometeu
  (as quatro linhas do anúncio, nada além).

## Próximo passo

/writing-plans
