# Toda conversa começa confrontando o cadastro
**Data:** 2026-12-08
**Chamado:** #2543
**Status:** APROVADO

## Contexto

A OlivIA atende hoje em quatro modos, e cada um reconhece só o pedaço dele:

| Modo | Quem ela reconhece | Chave (em vigor em 08/12) |
|---|---|---|
| Carteira | o número com papel `cliente` no cadastro (`interesse.do_cadastro`) e quem recebeu campanha nos últimos 7 dias (`interesse.do_boletim`) | `olivia.atende_carteira` e `olivia.carteira_sempre` ligadas |
| Logística | o contato com a finalidade `logistica` | `olivia.atende_logistica` ligada |
| Casa | o número com papel `equipe` | `olivia.atende_casa` ligada |
| De fora | todos os outros | — |

O que falta, lido no código em 08/12:

1. **Quem está no cadastro sem papel de cliente é tratado como desconhecido.** A cópia do ERP
   (`atendimento.agenda`) tem 438 números que são só fornecedor; nenhum modo olha para eles. O retrato
   gravado na conversa (`motor._nova_conversa`, #969) existe, mas "o caminho não muda por isso".
2. **A finalidade do contato não escolhe o caminho.** Com `olivia.carteira_sempre` ligada, todo número de
   cliente é atendido como comprador. O financeiro de um cliente recebe a conversa de quem compra semente.
3. **Não há onde registrar que o contato mudou.** Se a pessoa diz "não é mais o fulano, assumi o lugar
   dele", isso se perde.
4. **Cada modo monta o seu "quem é"** (`interesse.do_cadastro`, `logistica`, `internos`, `agenda.reconhecer`),
   com regras parecidas e não iguais.

O dono, 08/12/2026: *"primeira coisa, confronta o cadastro, e começa a agir dessa premissa: opa, é contato
de compradora, é o comprador da Bortoluzzi, cliente A+, é o financeiro da Renovagro"*; *"a pesquisa inicial
parte do número, pede para ver se existe no ERP; se existe, quem é"*; *"a primeira etapa vai ser
reconhecer, entender e direcionar, mas usar o que já sabe"*.

## Os fios que encostam

- **Quem escreve o que esta etapa lê.** `atendimento.agenda` é escrita só por `agenda.atualizar`, de hora em
  hora, a partir do ERP (porta do #2521). Esta etapa **não escreve** na agenda nem no ERP.
- **Quem lê a agenda para decidir** (todos passam a ler pela mesma ficha, D1): `interesse.do_cadastro` e
  `grupo_do_numero` (carteira), `logistica` (contato de frete), `internos` (equipe), `motor._nova_conversa`
  (retrato da conversa), `rotas_telas` (tela de Recepção), `responsavel_do_dia` (#1288).
- **O que esta etapa escreve:** colunas novas em `atendimento.conversas` (a finalidade reconhecida e o nome
  que a pessoa disse ter, D5). Lê delas: a ficha que vai ao setor e a tela de Recepção.
- **Quem volta depois:** a leitura horária da agenda (um contato corrigido no ERP passa a valer na conversa
  seguinte, não na aberta); o fechamento da conversa por tempo (a troca de nome dita e não encaminhada
  precisa sobreviver a ele, D5).
- **A instrução da OlivIA** (`olivia.instrucao`) vai em cache: a ficha de quem é entra como nota da conversa,
  não na instrução, como já fazem `nota_do_perfil` e `nota_da_regiao`.

## O universo medido

Medições de 08/12/2026, só leitura (`C:\SuporteAxia\docs\medicoes\2026-12-08-2520-quem-escreve-confrontado-com-o-cadastro.py`):

| | |
|---|---|
| Números que escreveram em 30 dias | 129 |
| No cadastro | 27 (todos com papel `cliente`; 4 em mais de um cadastro) |
| Fora do cadastro | 102 |
| Conversas abertas em 30 dias | 172: 29 com um cadastro, 5 com vários, 138 fora |
| Finalidade dos 27 | relacionamento 26, assinatura e entrega 17, fiscal e financeiro 4, legal 2 (um contato pode ter várias) |
| Faixa dos 27 | A+ 5, A 9, A− 7, sem faixa 6 |
| A cópia do ERP | 1.169 números: 715 com `cliente`, 438 só `fornecedor`, 11 `fornecedor` e `transportadora` |
| Finalidades na cópia | fiscal e financeiro 114, logística 3 |

Leitura: a etapa muda o atendimento de cerca de 27 números por mês hoje, e dos 4 com finalidade fiscal e
financeiro em especial. Os 102 de fora seguem como estão. Nenhum dos 454 números sem papel de cliente
escreveu no período: o fornecedor reconhecido é caso raro hoje e o desenho não depende dele.

## Conformidade com o Manual legal

Não se aplica: nenhuma regra tributária ou texto legal muda.

## Conformidade com a casa

- **R7 (agentes de IA), conforme.** Trecho lido: *"a política nomeia o provedor como parte (o que vai ao
  modelo é processado e guardado por ele) e classifica o dado em cinco classes; cada uso de IA de
  `design\agentes.json` diz o provedor e a classe mais alta que manda"*. O que passa a ir ao modelo é nome do
  contato, empresa, papel, finalidade e faixa — o mesmo tipo de dado que a carteira já manda. O plano
  confere a classe declarada do uso `olivia` em `design\agentes.json`; se a faixa subir a classe, vira
  passo do plano.
- **R3, R4, R2, R9, R8:** não se aplica — nenhum segredo, serviço, porta, dado fora do banco já coberto
  pelo backup, sessão de agente ou projeto novo.
- **A regra da casa que não muda:** a recepcionista não fala com o ERP. A consulta "existe no ERP?" é
  feita na cópia.

## Decisão

**Caminho B (dono, 08/12/2026): ela usa o que sabe e trata a pessoa pelo nome e pela empresa.**

- **D1. Uma ficha só, montada pelo código.** No começo de toda conversa, `quem_e` devolve, a partir do
  número: está no cadastro ou não; o cadastro (ou o grupo, #2163); os papéis; o nome do contato; as
  finalidades; a faixa; quem cuida; e o que a casa sabe dele (campanha recebida nos últimos 7 dias, frete
  em andamento). Os quatro modos passam a partir dela. O modelo não decide quem a pessoa é.
- **D2. A ordem.** Equipe (casa) → contato de logística com frete (logística) → os demais do cadastro, pela
  finalidade (D3) → de fora. Quem já é atendido hoje pela casa e pela logística não muda.
- **D3. A finalidade escolhe o ponto de partida, não prende.**
  - `relacionamento` (o comprador): a carteira, como hoje.
  - `fiscal_financeiro`: ela cumprimenta pelo nome e pela empresa e oferece o Financeiro. Não pergunta
    "produtor ou empresa", nem nome, nem cidade.
  - `logistica`: o modo logística, como hoje.
  - `assinatura_entrega` e `legal`, sem outra finalidade: cumprimenta e pergunta em que pode ajudar.
  - Só fornecedor, sem papel de cliente: cumprimenta e direciona; a regra do documento (7b, #2528) vale
    para ele como vale hoje.
  - Contato com mais de uma finalidade: parte da de `relacionamento`, se houver.
  - **Em qualquer um, a pessoa pode pedir outro setor** ("o financeiro me pediu para falar com o financeiro
    de vocês"): ela só encaminha, com a ficha dizendo quem é.
- **D4. Reconhecer muda o tratamento, não entrega dado.** Ela diz o nome e a empresa. Não recita cadastro,
  não diz a faixa, não informa valor nem manda documento por ser reconhecida. O que cada público pode
  receber é degrau próprio (logística #2520, fornecedor #2528, financeiro do cliente depois).
- **D5. O contato mudou.** Se a pessoa disser que é outra ("assumi o lugar do fulano"), ela aceita, passa a
  tratar pelo nome dito e grava na conversa. A ficha que vai ao setor leva a linha *"Cadastro a conferir: o
  contato no ERP é X; a pessoa diz ser Y"*. Ela **não** altera cadastro. Se a conversa terminar sem
  encaminhamento, a linha aparece na tela de Recepção, no que pede atenção (acréscimo meu ao que o dono
  ditou: sem isso a informação se perderia em quem não pede setor).
- **D6. A volta da campanha não depende do botão.** O comprador reconhecido que recebeu campanha nos
  últimos 7 dias chega com isso na ficha (qual campanha, quando, a regra dela). Ela lê pela mensagem se a
  volta é pela campanha ou por outro assunto. O botão do modelo continua existindo nesta etapa: tirá-lo é
  mudança de modelo na Meta, ato do dono, depois de a leitura sem botão estar provada.
- **D7. Número em mais de um cadastro.** Do mesmo grupo: o grupo (#2163). De grupos diferentes: ela
  cumprimenta pelo nome do contato, não diz empresa, e pergunta por qual está falando.
- **D8. A faixa chega a ela e à ficha do setor, e nunca à pessoa.** Reabre a D10 do #2279 ("é coluna de
  tela: não vai à OlivIA"), pela fala do dono de 08/12 ("cliente A+"). Nesta etapa a faixa não muda o que
  ela oferece; só informa quem recebe a ficha.
- **D9. Chave `olivia.confronta_cadastro`**, ausente = desligada, na tela Chaves. Desligada, tudo como hoje.

## Lançar manual

Não se aplica: nenhuma tela nova nem entrada por leitor, API ou IA. O dado vem do cadastro do ERP, que já
se edita à mão.

## Escopo desta etapa

**Dentro:** a ficha única (D1) e a ordem (D2); o ponto de partida pela finalidade (D3); o tratamento pelo
nome (D4); a troca de contato na ficha e na Recepção (D5); a campanha na ficha (D6); vários cadastros (D7);
a faixa (D8); a chave (D9); o manual `docs/manuais/olivia.md`.

**Fora:** opções próprias do financeiro do cliente (boleto, segunda via de nota); o fornecedor reconhecido
saber se a nota chegou (#2528); tirar o botão do modelo da campanha; escrever no cadastro do ERP; a lista
de ações para o ERP executar; consulta ao ERP na hora da conversa.

## Impacto em produção

- Serviços: `axiaatende-recepcionista` (a conversa) e `axiaatende-backend` (a tela de Recepção). Uma
  migração com colunas novas em `atendimento.conversas`, com `_VOLTA`.
- Com a chave desligada, nenhuma conversa muda. Ligada, mudam as conversas de quem está no cadastro
  (cerca de 27 números por mês), e mais visivelmente as dos contatos de fiscal e financeiro.
- Fracasso silencioso a vigiar: ela cumprimentar pelo nome errado (cadastro desatualizado, número em vários
  cadastros). Por isso D5 e D7, e a leitura das primeiras conversas com o dono.

## ROLLBACK_PLAN

1. Desligar `olivia.confronta_cadastro` na tela Chaves: vale na conversa seguinte, sem restart.
2. Se for preciso tirar o código: reverter os commits da etapa e reiniciar os dois serviços pela Porta-Ação.
3. As colunas novas podem ficar (ninguém as lê com a chave desligada); para tirá-las, a `_VOLTA` da migração.

## Manual de uso

Atualizar `C:\AxiaAtende\docs\manuais\olivia.md`: uma seção "Quem ela reconhece", com a tabela finalidade →
como começa, o que ela diz e o que não diz de quem reconhece, o que fazer quando a ficha traz "Cadastro a
conferir" (corrigir o contato no ERP), e a chave. Caçar no manual as frases que dizem que todo cliente é
atendido como comprador.

## Próximo passo

/writing-plans
