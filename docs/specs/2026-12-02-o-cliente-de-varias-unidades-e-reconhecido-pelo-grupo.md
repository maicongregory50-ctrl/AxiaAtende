# O cliente de várias unidades é reconhecido pelo grupo, e o relatório cobre as unidades do número

**Data:** 2026-12-02
**Chamado:** #2163 — a metade do AxiaAtende; a do ERP é o #2170, com spec própria no AxiaGestão
**Status:** APROVADO (dono, 02/12/2026)

## Contexto

O dono, em 01/12/2026: *"a maioria dos clientes A+ tem mais de uma unidade, e esse ponto ficou fora do
envio do relatório de análise por produtos, precisamos rever isso."*

A regra que ele deu em 02/12/2026: **"Enquanto cadastro a pessoa tiver, ela recebe."** O comprador que
está cadastrado em todas as unidades recebe o relatório do grupo; o gerente cadastrado em uma unidade
recebe o da unidade dele; quem está em 12 de 19 recebe das 12.

No mesmo dia o cadastro foi ajustado pela API do ERP, para o comprador central estar em todas as
unidades: Itaipu (19), Bortoluzzi (7) e Passo da Felicidade (2). Sete contatos novos; medição e script
em `C:\SuporteAxia\docs\medicoes\2026-12-02-2163-completar-compradores.py`.

Hoje (lido em `C:\AxiaAtende\backend` em 02/12/2026):

- `interesse.do_cadastro` (linhas 184-208): o número em mais de um cadastro de cliente fica sem código e
  sem nome. A OlivIA ouve "Cadastro: não identificado" (`olivia._fatos_do_cadastro`, linha 2252), e a
  ficha a quem cuida dele diz "cadastro não identificado" (`interesse.py`, linha 393).
- `relatorio_erp.codigo_do_relatorio` (linhas 65-76): a ferramenta do relatório só existe para o número
  em um único cadastro de cliente.
- `erp.relatorio_de_produtos` (linha 557) pede o PDF pelo código do cadastro, e o ERP devolve o grupo
  inteiro (#2148). O gerente de uma unidade recebe hoje as compras de todas.
- A agenda (`agenda.atualizar`) grava número, código, nome, papéis, contato e responsável. Não tem o
  grupo.

## Os fios que encostam

**O que a etapa escreve, e quem mais escreve ali**

- `atendimento.agenda`: ganha quatro colunas (grupo, nome do grupo, unidades do grupo, cadastro ativo).
  Só `agenda.atualizar` escreve, no processo das telas, trocando a tabela inteira. Leem `reconhecer`,
  `interesse.do_cadastro`, `interesse.quem_cuida`, `relatorio_erp.codigo_do_relatorio`, a tela da
  agenda e `motor` (os papéis).
- `atendimento.relatorios_pedidos`: o pedido já guarda `erp_codigo`, `cliente_nome` e `numero`. Nenhuma
  coluna nova: o número de quem pediu já está na linha, e é ele que passa a ir ao ERP.
- `atendimento.interesses`: a linha da carteira guarda `erp_codigo` e `cliente_nome`. Para o número
  reconhecido pelo grupo, passa a guardar o código de uma unidade dele e o nome do grupo.
- `atendimento.ajustes`: uma chave nova.

**Quem volta depois**

- A leitura da agenda, ao subir as telas e todo dia às 06:00: é quando o grupo chega. Contato novo no
  ERP só vale no atendimento no dia seguinte.
- A volta do relatório, a cada minuto (`relatorio_erp.volta`): passa a mandar o número junto do código.
- A ficha a quem cuida do cliente (`interesse.mandar`), que sai de novo quando entra coisa nova.
- O registro do envio no Relacionamento do ERP (`erp.relatorio_enviado`): continua por um código de
  cadastro; o ERP grava na raiz do grupo.

## O universo medido

Banco do ERP, só leitura, 02/12/2026, pela mesma consulta que monta a agenda
(`C:\SuporteAxia\docs\medicoes\2026-12-02-2163-numeros-por-grupo-e-unidade.py`, saída ao lado).

| O quê | Quanto |
|---|---|
| Números de cliente que o modo carteira atende | 567 |
| Em um cadastro de cliente | 523 |
| Desses, de uma unidade só de um grupo com mais unidades (hoje receberiam o grupo inteiro) | 57 |
| Em mais de um cadastro de cliente (hoje sem cadastro e sem relatório) | 44 |
| Desses, em todas as unidades de um grupo | 15 |
| Desses, em parte das unidades de um grupo | 7 |
| Desses, em mais de um grupo | 22 |

Os 15 de "todas as unidades" incluem os três compradores ajustados hoje e os de Disam (12), Lar (7),
Casa Rural (6), Comercial Sul Paraná (5), Mercoagro, Coperdia e Zecão (4 cada).

Os 22 de "mais de um grupo": 3 são compradores de duas empresas do mesmo dono (Plantagro e PG Insumos;
Sollo e Agromitos, dois números); os outros 19 são pessoa e empresa, ou pessoas da mesma família no
mesmo número.

Não medido: quantas conversas esses números tiveram (a regra do #2129 ligou em 01/12); o tamanho do PDF
de 19 unidades.

## Conformidade com o Manual legal

não se aplica: reconhecimento de cadastro e envio de relatório comercial já existente, sem regra
tributária.

## Conformidade com a casa

- **R7 — conforme.** Trecho lido (`C:\AxiaSecurity\RESPONSABILIDADES.md`): *"a política nomeia o
  provedor como parte (o que vai ao modelo é processado e guardado por ele)"*. O que o modelo recebe a
  mais é o nome do grupo e quantas unidades o número cobre. O nome do cadastro já ia ao modelo para o
  número de um cadastro só (#2129); é a mesma classe de dado. O PDF continua sem ir ao modelo.
- **R3 — conforme.** Trecho lido: *"Segredo é legível só por quem executa"*. Nenhum segredo novo.
- **R2 — não se aplica:** colunas novas em tabela que é reescrita todo dia a partir do ERP.
- **R4 — conforme:** nenhuma porta, serviço ou saída nova.

## Decisão

- **D1. A regra é o cadastro.** O atendimento não decide quem é comprador e quem é gerente. Vale onde o
  número está cadastrado como contato de um cadastro de cliente, sem saída registrada. Papel
  (comprador, técnico) e "principal" não entram.
- **D2. Quem é reconhecido pelo grupo.** O número em mais de um cadastro de cliente, **todos do mesmo
  grupo**, deixa de ser "não identificado": o cliente da conversa é o grupo. O nome é o nome do grupo;
  o código é o menor código de cadastro ativo entre os dele.
- **D3. O número em mais de um grupo continua como hoje.** Sem cadastro escolhido, sem a oferta do
  relatório. São 22 números. Os 3 compradores de duas empresas do mesmo dono ficam para uma etapa
  seguinte, se o dono quiser.
- **D4. O que a OlivIA sabe.** Nos fatos do cliente: "Cadastro: <nome do grupo> (fala por N unidades)".
  Para o número de uma unidade só, como hoje: o nome do cadastro. Ela não diz quantas unidades o grupo
  tem ao todo, nem cita unidade em que o número não está.
- **D5. O relatório cobre as unidades do número.** A ferramenta `enviar_relatorio_de_produtos` passa a
  existir também para o número reconhecido pelo grupo. O pedido ao ERP leva o código e **o número de
  quem pediu**; o ERP devolve só as unidades em que esse número é contato (#2170). Vale para todos: o
  gerente de uma unidade de um grupo grande recebe a unidade dele, e não mais o grupo inteiro.
- **D6. Quem resolve as unidades é o ERP, na hora.** O atendimento não manda lista de unidades. A agenda
  do atendimento tem até um dia de atraso, e o cadastro é do ERP.
- **D7. A legenda e a ficha.** A legenda do arquivo é "Relatório de produtos · <nome do cliente ou do
  grupo>". A ficha a quem cuida diz "<grupo> (N unidades; código <c>)" no lugar de "cadastro não
  identificado", e lista as unidades do número quando são até cinco.
- **D8. A agenda traz o grupo quando o ERP mandar.** Quatro campos por linha: `grupo`, `grupo_nome`,
  `grupo_unidades`, `ativo`. Sem eles na resposta (o ERP sem o #2170), o atendimento grava vazio e se
  comporta como hoje. Mesmo arranjo do responsável (#2129, D12).
- **D9. A chave.** `olivia.reconhece_grupo`, ajuste no banco, nasce `false`, liga e desliga por
  `scripts\olivia.py` sem restart, aparece no `/saude`. Desligada: D2, D4, D5 e D7 não valem, e o pedido
  do relatório vai ao ERP sem o número (o grupo inteiro, como hoje).
- **D10. O cliente do boletim.** Quem chegou pelo boletim traz o código do envio. A conferência de
  "está em mais de um cadastro" (`codigo_do_relatorio`) passa a usar a mesma regra do grupo.

## Escopo desta etapa

**Dentro:** D1 a D10 no AxiaAtende; a migração com `_VOLTA`; `agenda.atualizar` lendo os campos novos;
`interesse.do_cadastro`; `relatorio_erp` e `erp.relatorio_de_produtos` com o número; os fatos da OlivIA;
a ficha; os testes; o manual.

**Fora:**
- a porta e a agenda no ERP, e a forma do PDF para o cliente: #2170;
- o número em mais de um grupo (D3);
- o retrato da conversa (`agenda.reconhecer`), que só registra e não muda de caminho;
- o responsável na agenda: #2133;
- escolher a unidade pela conversa ("é da filial de Xaxim").

## Impacto em produção

- **Serviços:** `axiaatende-recepcionista` e `axiaatende-backend` reiniciam uma vez. Com a chave
  desligada, nada muda.
- **Dados:** uma migração (quatro colunas na agenda, a chave). A agenda é relida ao subir.
- **Ordem:** o AxiaAtende pode subir antes do ERP, com a chave desligada. A chave só liga com o #2170 no
  ar e a agenda relida com o grupo.
- **Para o cliente:** com a chave ligada, 22 números passam a ser reconhecidos e a receber a oferta
  (15 do grupo inteiro, 7 de parte); 57 números de uma unidade passam a receber só a unidade deles.

## ROLLBACK_PLAN

1. **Desligar a chave** `olivia.reconhece_grupo`: na hora, sem restart. O número de várias unidades
   volta a "não identificado" e o relatório volta ao grupo inteiro para quem está em um cadastro.
2. Defeito de código: reverter os commits e reiniciar os dois serviços.
3. A `_VOLTA` da migração: saem as quatro colunas e a chave.
4. O que não se desfaz: o PDF que o cliente já recebeu.

## Manual de uso

O manual `docs/manuais/olivia.md` diz hoje que o número em mais de um cadastro não recebe a oferta do
relatório e que ela não diz de qual cadastro é. Passa a valer só para o número em mais de um grupo.

1. **Para que serve.** O comprador de um grupo com várias unidades é tratado pelo nome do grupo e recebe
   o relatório das unidades em que está cadastrado. O gerente de uma unidade recebe o da unidade dele.
2. **Quem usa e quando.** O cliente do cadastro, na conversa com a OlivIA. Quem cuida dele, pela ficha.
   Quem mantém o cadastro no ERP: é o cadastro que decide o que cada número recebe.
3. **O caminho comum.**
   1. O comprador escreve ao número da empresa.
   2. A OlivIA o trata pelo nome e sabe o grupo.
   3. Ela oferece o relatório, ele aceita.
   4. Chega o PDF com as unidades em que o número dele está cadastrado.
   5. A ficha a quem cuida diz o grupo e quantas unidades.
4. **O que significa cada sinal.**
   - Na ficha, **"<grupo> (N unidades; código …)"**: o número está em N cadastros do mesmo grupo.
   - **"cadastro não identificado"**: o número está em cadastros de grupos diferentes.
   - Relatório que chegou com **menos unidades do que o cliente esperava**: o número dele não está no
     cadastro das outras. Corrige-se no ERP, na ficha de cada unidade; vale no atendimento no dia
     seguinte para o reconhecimento, e na hora para o relatório.
5. **O que NÃO faz.** Não escolhe unidade pela conversa. Não junta grupos diferentes. Não manda o grupo
   inteiro a quem está em parte das unidades. Não olha papel nem "principal" do contato.

Para quem cuida: a chave `olivia.reconhece_grupo`, e que ela só serve com o #2170 no ar.

## Próximo passo

Aprovada pelo dono em 02/12/2026; plano e execução na mesma sessão, a pedido dele.
