# A OlivIA oferece o relatório de produtos ao cliente, e o sistema envia o PDF

**Data:** 2026-12-01
**Chamado:** #2147 — a metade do AxiaAtende; a porta do ERP tem spec e chamado próprios no AxiaGestão
**Status:** APROVADO

## Contexto

O dono, em 01/12/2026: *"temos um relatório de produtos por cliente, em Análise, dentro de
Relacionamento. A OlivIA pode sugerir ao cliente se ele gostaria de receber; pode ser um ponto para
entrar na base de conhecimento dela, que pode ir na ficha do cliente, no atendimento da carteira."*

Decisões dele na mesma conversa:

- quem envia é **o sistema**, sozinho, quando o cliente aceita;
- o arquivo é **o PDF resumido, como o sistema gera** (*"seja pela OlivIA, seja pelo representante, o
  relatório já viaja por WhatsApp, como o sistema gera"*), com quantidades e valores;
- o recorte é **o grupo** do cliente (a raiz do CNPJ, com as unidades).

Hoje o relatório existe só na tela do ERP (Relacionamento › Análise › Produto por cliente), para quem
tem a atividade do Relacionamento. No atendimento, a OlivIA do modo carteira (#1754, #2129) não sabe
histórico nem valor do cliente e não tem ferramenta de busca; continua assim nesta etapa: ela **pede**
o arquivo, não o lê.

## Os fios que encostam

Lido em `C:\AxiaAtende\backend` em 01/12/2026.

**O que a etapa escreve, e quem mais escreve ali**

- Uma tabela **nova** de pedidos de relatório, com três escritores, cada um num processo: o
  recepcionista grava o pedido (a ferramenta nova) e o envio; as telas gravam o arquivo que chegou do
  ERP, ou o motivo de não ter chegado.
- `atendimento.interesses`: a etapa acrescenta a marca de que o cliente pediu o relatório. Escrevem
  hoje `interesse.abrir`, `anotar` e `mandar`; leem `e_da_carteira`, a ficha, `eventos_erp` e o vigia.
- `atendimento.enviadas`: todo envio grava ali; `_portao_hoje` conta os resumos que começam por
  `portao do cliente`, e o resumo novo não pode começar assim.
- A pasta `envios_pasta\relatorios`: as telas escrevem, o recepcionista lê (em `envios_pasta` a conta
  do recepcionista só lê, #971; é o arranjo do termo de reprovação, #1542).
- `atendimento.ajustes`: uma chave nova.

**Quem volta depois**

- A volta das telas, a cada minuto (o molde de `termo_erp.volta`): busca o PDF de cada pedido novo e
  devolve ao ERP o que foi enviado.
- A rotina do minuto do recepcionista: envia o que ficou pronto, enquanto a janela de 24 h do cliente
  está aberta.
- A ficha a quem cuida do cliente (`interesse.mandar`): sai de novo, marcada atualizada, quando entra
  coisa nova; o relatório enviado é coisa nova.
- A limpeza: o arquivo tem valores do cliente e não fica no disco depois de enviado.
- O vigia das 23:40 conta os relatórios do dia.

## O universo medido

Banco de produção do AxiaAtende, leitura `axiaatende_ro`, 01/12/2026.

| O quê | Quanto |
|---|---|
| Números com papel `cliente` que o modo carteira atende (#2129) | 565 |
| Desses, em mais de um cadastro (não recebem a oferta) | 49 |
| Conversas de número com papel cliente, em 60 dias | 38 de 397 |
| Conversas no modo carteira até hoje | 4, todas provas do dono |
| Conversas de cliente do cadastro desde que o #2129 ligou (01/12, 13:07) | 0 |

Não medido: quantos desses clientes têm compra nas safras que o relatório mostra (o banco do ERP não
foi lido); o tamanho do PDF de um grupo grande.

## Conformidade com o Manual legal

não se aplica: é envio de um relatório comercial já existente, sem regra tributária.

## Conformidade com a casa

- **R7 — conforme.** Trecho lido (`C:\AxiaSecurity\RESPONSABILIDADES.md`): *"a política nomeia o
  provedor como parte (o que vai ao modelo é processado e guardado por ele)"*. O PDF **não vai ao
  modelo**: sai do ERP para o disco do atendimento e dali para a Meta. O que o modelo recebe a mais é
  a existência da ferramenta e a resposta dela ("pedido registrado", "já enviado hoje"). Nenhuma
  classe de dado nova chega ao provedor. A política de uso de IA ganha uma frase dizendo isso, no
  mesmo commit da execução.
- **R3 — conforme.** Trecho lido: *"Segredo é legível só por quem executa"*. Nenhum segredo novo: as
  telas usam o agente `ATENDIMENTO` de sempre; o recepcionista, que a internet alcança, continua sem
  o segredo do ERP.
- **R2 — não se aplica:** o arquivo é de trânsito e é apagado depois do envio; a tabela nasce no banco
  do atendimento, já coberto.
- **R4 — conforme:** nenhuma porta, serviço ou saída nova.

## Decisão

- **D1. Ela oferece, uma vez por conversa, com motivo.** Quando o assunto é compra, planejamento de
  safra ou o que o cliente comprou antes, ou ao fechar uma conversa em que anotou interesse. Não
  oferece em conversa de boleto, carga, nota ou qualidade. A frase é dela, curta: se ele quer receber
  o resumo do que comprou nas últimas safras, por produto.
- **D2. A quem.** Só ao cliente do modo carteira cujo número está em **um único cadastro**. Para o
  número em mais de um cadastro a ferramenta não é oferecida, e o que não é oferecido não pode ser
  chamado. Qualquer contato do cadastro serve (comercial ou financeiro).
- **D3. A ferramenta.** `enviar_relatorio_de_produtos`, sem parâmetro. Grava o pedido e responde ao
  modelo que o arquivo chega na conversa em instantes. Um pedido por número a cada 24 h: o segundo
  ouve que o relatório de hoje já foi enviado.
- **D4. O arquivo.** O PDF resumido de Produto por cliente, agrupado por cliente, do **grupo** daquele
  cadastro, como o ERP o gera (com faixa, responsável, quantidades e valores). Quem o monta é o ERP;
  o atendimento não lê nem altera o conteúdo.
- **D5. O caminho.** O recepcionista grava o pedido; as telas, na volta do minuto, buscam o PDF no ERP
  e o guardam em `envios_pasta\relatorios`; o recepcionista o envia como documento, com a legenda
  "Relatório de produtos · <nome do cliente>", enquanto a janela de 24 h do cliente está aberta. Sem
  modelo de mensagem: fora da janela o pedido expira.
- **D6. Quando não há o que mandar.** Sem compra no período: uma linha fixa dizendo que não há compras
  registradas nas últimas safras para montar o relatório, e que quem cuida dele pode ajudar. ERP fora
  ou erro depois de três voltas: uma linha fixa dizendo que não foi possível gerar agora e que quem
  cuida dele foi avisado. Nos dois casos a ficha diz o que houve.
- **D7. Ela não promete o que o código não fez.** A fala que diz "enviei o relatório" antes de o
  arquivo ter saído entra na trava de fala, como o "avisei" sem ficha.
- **D8. A ficha.** A linha de interesse ganha a marca do pedido, e a ficha a quem cuida do cliente diz
  "Relatório de produtos: enviado em DD/MM às HH:MM" (ou "pedido; não enviado: <motivo>").
- **D9. O registro no ERP.** As telas devolvem ao ERP que o relatório foi enviado, com a hora e a
  referência da mensagem; o ERP o mostra no Relacionamento do cliente.
- **D10. O arquivo não fica.** Apagado do disco quando o envio é aceito, e em 24 h em qualquer caso.
- **D11. A chave.** `olivia.envia_relatorio`, ajuste no banco, nasce `false`, liga e desliga por
  `scripts\olivia.py` sem restart, aparece no `/saude`. Desligada, a ferramenta não existe e a regra
  não entra na instrução.
- **D12. O vigia.** O resumo do dia conta: relatórios enviados, sem compra e com erro.

## Escopo desta etapa

**Dentro:** D1 a D12 no AxiaAtende; a migração com `_VOLTA`; o cliente da porta em `erp.py`; a volta
das telas; os testes; o manual; a frase na política de IA.

**Fora:**
- a porta do ERP (a montagem do relatório no servidor, a atividade do agente, o registro no
  Relacionamento): spec e chamado próprios no AxiaGestão;
- uma versão do relatório para o cliente, sem faixa nem responsável (o dono escolheu o PDF como é);
- enviar fora da janela de 24 h, por modelo de mensagem;
- o representante pedir o envio pela OlivIA;
- a OlivIA ler ou comentar o conteúdo do relatório.

## Impacto em produção

- **Serviços:** `axiaatende-recepcionista` e `axiaatende-backend` reiniciam uma vez. Com a chave
  desligada, nada muda.
- **Dados:** uma migração (a tabela de pedidos, a marca em `interesses`, a chave). Nenhuma linha
  existente muda.
- **Ordem:** o AxiaAtende pode subir antes do ERP, com a chave desligada. A chave só liga com a porta
  do ERP no ar.
- **Meta:** nenhum modelo novo; o documento é mensagem livre, dentro da janela.
- **Disco:** PDFs com valores de cliente passam por `envios_pasta\relatorios`, por minutos.

## ROLLBACK_PLAN

1. **Desligar a chave** `olivia.envia_relatorio` (`scripts\olivia.py desligar-relatorio`): na hora,
   sem restart. A ferramenta some, a oferta some, e os pedidos ainda não enviados expiram.
2. Defeito de código: reverter os commits e reiniciar os dois serviços.
3. A `_VOLTA` da migração: sai a tabela de pedidos, a marca em `interesses` e a chave. Antes, apagar os
   arquivos de `envios_pasta\relatorios`.
4. O que não se desfaz: o PDF que o cliente já recebeu.

## Manual de uso

O manual `docs/manuais/olivia.md` diz hoje, em "O que NÃO faz", que ela não conhece o histórico do
cliente. Continua verdade; passa a faltar dizer que ela pode pedir ao sistema o relatório dele.

1. **Para que serve.** O cliente recebe, na própria conversa, o resumo do que comprou nas últimas
   safras, sem esperar alguém montar e mandar. Serve para abrir a conversa da safra com o número na
   mão.
2. **Quem usa e quando.** O cliente do cadastro, na conversa com a OlivIA, quando o assunto é compra
   ou planejamento. Quem cuida dele, que fica sabendo pela ficha. O dono, pelo resumo do dia.
3. **O caminho comum.**
   1. A OlivIA oferece o relatório, uma vez.
   2. O cliente aceita.
   3. Ela diz que o arquivo chega em instantes.
   4. Em um ou dois minutos chega o PDF na conversa.
   5. Quem cuida do cliente recebe a ficha dizendo que o relatório foi enviado, e o ERP mostra o envio
      no Relacionamento.
4. **O que significa cada sinal.**
   - Na ficha, **"Relatório de produtos: enviado em …"**: o cliente recebeu o arquivo.
   - **"pedido; não enviado: sem compra no período"**: não havia o que mostrar, e o cliente ouviu isso.
   - **"pedido; não enviado: o ERP não respondeu"**: o cliente ouviu que não foi possível agora; vale
     mandar à mão.
   - No resumo do dia, **"relatórios: N enviados, N sem compra, N com erro"**.
   - Cliente a quem ela **não ofereceu**: o número está em mais de um cadastro, a conversa era de
     outro assunto, ou a chave está desligada.
   - Arquivo que **não chegou** e nada foi dito: a janela de 24 h fechou antes de ele ficar pronto.
5. **O que NÃO faz.** Não lê nem explica os números do relatório: quem explica é quem cuida do
   cliente. Não manda a quem não é do cadastro, nem a número ligado a mais de um cadastro. Não manda
   duas vezes no mesmo dia. Não manda fora da janela de 24 h. Não tira nem muda coluna: o arquivo é o
   que o ERP gera.

Para quem cuida: a chave `olivia.envia_relatorio`, e que ela só serve com a porta do ERP no ar.

## Próximo passo

`/writing-plans`, na sessão do desenho; a execução é em sessão própria.
