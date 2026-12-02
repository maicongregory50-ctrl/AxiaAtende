# Tela de Envios: uma fila só, com filtros de pesquisa, e três guias

**Data:** 2026-12-02
**Chamado:** #2279
**Status:** APROVADO

## Contexto

O dono, em 02/12/2026, com a primeira leva do Boletim de safra nº 2 na rua: *"hoje escolho as rajadas de
envio por campanha. Vamos mudar: esse passa a ser só um filtro. Todas as rajadas da mesma campanha são
uma campanha. (...) Tudo vira uma fila só, com filtros de pesquisa. Clientes, Equipes, Chamados viram
guias."*

E sobre a rajada: *"não vejo motivo para ter um quadro específico da rajada se a gente vai ter linha a
linha o que entra aqui."* Sobre a situação: *"transforma numa coluna só (...) vai mostrando o último
acontecimento. Está na fila, foi enviado, foi entregue, foi lido"*, com *"a data do último status"* ao
lado. E o fim do caminho: *"o último status que vamos medir é o retorno (...) vamos registrar isso como
voltou. Daí pra frente é trabalho da tela de Recepção."*

Hoje (lido em `frontend/src/Envios.jsx` e `backend/rotas_telas.py`, linhas 348-428, em 02/12/2026):

- a tela abre em **um envio** (uma rajada), escolhido numa caixa "tipo · campanha · data"; os cartões e
  a tabela são só dele (`GET /envios/{id}`);
- os filtros de responsável, situação e resposta valem dentro do envio escolhido;
- as colunas são Cliente, Cidade, Responsável, Situação, Enviado, Entregue, Lido, Resposta e Imagens;
- o estado da rajada (enviando, parado pela nota, suspenso), quem aprovou e os botões **Suspender** e
  **Religar o envio** ficam num quadro da rajada; **Segurar tudo** fica na linha dos filtros;
- "Avisos à equipe" e "Chamados no WhatsApp" (30 dias) são duas tabelas no pé da mesma página.

## Os fios que encostam

**O que a etapa escreve, e quem mais escreve ali**

- `atendimento.agenda`: ganha a coluna `faixa`. Só `agenda.atualizar` escreve (processo das telas, troca
  a tabela inteira ao subir e às 06:00). Leem `agenda.reconhecer`, `interesse.do_cadastro`,
  `interesse.quem_cuida`, `relatorio_erp.codigo_do_relatorio`, o grupo do #2163 e `motor` (os papéis).
  **A faixa não entra nos fatos que vão à OlivIA:** é coluna de tela.
- `atendimento.envios.situacao` e `suspenso_por`/`suspenso_em`: a etapa passa a suspender e religar
  **todas as rajadas não terminadas de uma campanha** de uma vez. Escrevem hoje `POST
  /envios/{id}/suspender`, `POST /envios/{id}/religar`, o Segurar tudo (`segurar`), o envio em lote
  (`envio.py`, que marca `concluido` e `parado_nota`) e a chegada do pedido do Marketing
  (`rotas_pedido.py`). **Quem lê para decidir:** o laço de envio, que só manda de rajada `ativo`.
- Nada mais é escrito. As horas de cada etapa (`convite_em`, `entregue_em`, `lido_em`, `resposta_em`)
  continuam gravadas por quem já grava; a tela só deixa de mostrar três colunas.

**Quem volta depois**

- O laço de envio, a cada minuto: lê a situação da rajada. Suspender por campanha tem de deixar cada
  rajada no mesmo estado que o suspender de hoje deixa.
- O Segurar tudo, que ao soltar religa só o que **ele** suspendeu (`suspenso_por = 'segurar tudo'`):
  a suspensão por campanha grava quem suspendeu, e o soltar não a desfaz.
- A leitura da agenda às 06:00: é quando a faixa chega e muda.
- Os avisos de status do WhatsApp (entregue, lido), que atualizam a linha depois do envio.

## O universo medido

Banco de produção do AxiaAtende, leitura `axiaatende_ro`, 02/12/2026.

| O quê | Quanto |
|---|---|
| Envios (rajadas), de 15/10 a 02/12 | 34 |
| Campanhas distintas (pelo texto) | 11 |
| Envios sem campanha | 0 |
| Linhas de destinatário | 449 |
| Cadastros distintos / números distintos | 106 / 111 |
| Cadastros em mais de um envio | 99 |
| Destinatários por envio | de 1 a 96, mediana 2 |
| Envios ativos / suspensos / concluídos | 4 / 2 / 28 |
| Linhas com o nome do contato na agenda (o comprador) | 423 de 449 |
| Linhas com a faixa guardada | 0 (a coluna não existe) |
| Avisos à equipe em 30 dias | 64 |

O último acontecimento das 449 linhas, como a coluna única as mostraria:

| Situação | Linhas |
|---|---|
| lido | 178 |
| na fila | 155 |
| entregue | 56 |
| voltou (quero receber 16, quis saber mais 13, escreveu 8, tocou em falar 2) | 39 |
| enviado, ainda sem entrega | 3 |
| não quer receber | 3 |
| não saiu: sem aceite 8, sem responsável 4, já recebeu 2, recusou antes 1 | 15 |

O texto da campanha: 6 das 11 começam por "CAM-000N"; 3 por "avulsa:"; 2 por "PROVA - CAM-000N".
Crescimento: 449 linhas em 7 semanas, cerca de 3 mil por ano.

Não medido: quantas linhas ficam sem faixa (o ERP não foi lido para isso); o tempo da rota com a fila de
seis meses.

## Conformidade com o Manual legal

não se aplica: tela de acompanhamento de envio, sem regra tributária.

## Conformidade com a casa

não se aplica: nenhum segredo, serviço, porta, agente ou chamada a modelo novos, e nenhum dado que se
perca com o disco (a coluna `faixa` é reescrita todo dia a partir do ERP). A faixa não vai a modelo de
IA. O `PROJETO.md` do AxiaGestão foi o projeto encostado: a agenda (`GET /atendimento/agenda`) já é
oferecida ao atendimento, e ganha um campo.

## Decisão

- **D1. Três guias.** Clientes, Equipes e Chamados. Equipes é a tabela "Avisos à equipe" e Chamados é a
  "Chamados no WhatsApp", as duas como são hoje, sem mudança de coluna. A guia aberta é lembrada.
- **D2. A fila é uma só.** Uma linha por envio a um cliente (destinatário × rajada), de todas as
  rajadas dos últimos 180 dias, a mais recente primeiro. A caixa de escolha da rajada sai, e o quadro
  da rajada também.
- **D3. As colunas.** Campanha, Cliente, Faixa, Comprador, Cidade, Responsável, Situação, Quando. Saem
  Enviado, Entregue, Lido, Resposta e Imagens.
- **D4. A campanha curta.** A coluna mostra o código quando o texto começa por ele ("CAM-0008"; "PROVA ·
  CAM-0009"); "avulsa" para as avulsas; os 24 primeiros caracteres no resto. O nome inteiro, o tipo
  (material ou direta) e a peça aparecem ao passar o mouse. Duas rajadas com o mesmo código são a mesma
  campanha no filtro, mesmo com nomes diferentes (a CAM-0009 tem dois).
- **D5. A situação é o último acontecimento.** O caminho: **na fila → enviado → entregue → lido →
  voltou**. "Voltou" é qualquer retorno do cliente: tocou em Quero receber, em Quero saber mais, em
  falar, ou escreveu. Fora do caminho:
  - **não quer receber** (tocou em Não quero);
  - **não entregue** e **número não é WhatsApp**;
  - os que não saíram, com o motivo: sem aceite, sem responsável, responsável sem WhatsApp, sem
    WhatsApp, já recebeu esta peça, recusou antes, teto do mês;
  - **na fila · suspensa** e **na fila · parada pela nota**, quando a rajada da linha está assim.
- **D6. Quando.** A data e a hora do último acontecimento da linha. Na fila: a da aprovação da rajada.
- **D7. Os filtros.** Campanha, faixa, situação e responsável, cada um com a contagem ao lado da opção,
  e uma busca por texto que procura no nome do cliente, no código e no nome do comprador. Os filtros
  somam (campanha + faixa + situação). Clique no título da coluna ordena, como hoje.
- **D8. Os cartões somam o que está filtrado:** enviados, entregues, lidos, voltaram, não querem
  receber, não entregues, na fila e custo.
- **D9. Suspender e religar por campanha.** Com o filtro numa campanha que tem rajada não terminada,
  aparece um botão: "Suspender a CAM-0008" (suspende as rajadas ativas e paradas pela nota) ou "Religar
  a CAM-0008" (religa as suspensas e paradas). Grava quem e quando, como hoje. **Segurar tudo** fica
  como está.
- **D10. A faixa é a de hoje, do ERP.** Vem na agenda (campo `faixa` por cadastro: A+, A, A−,
  Recuperar, ou vazio), relida às 06:00. Vale para todas as linhas do cadastro, inclusive as antigas.
  Sem o campo na resposta do ERP, a coluna e o filtro ficam vazios e o resto da tela funciona.
- **D11. O comprador** é o nome do contato daquele número naquele cadastro, na agenda. Sem contato com
  nome, em branco.
- **D12. Quem filtra é a tela.** Uma rota entrega a fila inteira dos 180 dias; filtro, busca, ordem e
  cartões acontecem no navegador. A paginação no servidor fica para quando a fila passar de alguns
  milhares de linhas.
- **D13. "Sem aceite" continua na tela.** O Marketing deixar de mandar ao envio quem não tem aceite é
  ajuste de lá, em chamado próprio.

## Lançar manual

não se aplica: a tela só mostra o que o Marketing pediu e o que a Meta devolveu; nada é digitado nela.

## Escopo desta etapa

**Dentro:** D1 a D13 no AxiaAtende: a rota da fila, a rota de suspender e religar por campanha, a
migração da coluna `faixa` (com `_VOLTA`), `agenda.atualizar` lendo o campo, a tela, os testes e o
manual `docs/manuais/envios.md`.

**Fora:**
- o campo `faixa` na agenda do ERP: chamado próprio no AxiaGestão;
- o Marketing não mandar ao envio quem não tem aceite: chamado próprio no AxiaMarketing;
- mudar as guias Equipes e Chamados por dentro;
- o que o cliente disse ao voltar e o que aconteceu depois: é a tela de Recepção;
- estudo de onde os clientes param (as horas de cada etapa continuam gravadas para isso);
- paginação e filtro no servidor.

## Impacto em produção

- **Serviços:** `axiaatende-backend` (as telas) reinicia uma vez; o `frontend` é rebuildado. O
  recepcionista não muda.
- **Dados:** uma migração, a coluna `faixa` em `atendimento.agenda`. Nenhuma linha de envio muda.
- **Ordem:** o AxiaAtende pode subir antes do ERP; a faixa aparece na leitura seguinte da agenda depois
  de o ERP mandar o campo.
- **Quem usa:** a tela muda de cara para o dono, que é quem a abre.

## ROLLBACK_PLAN

1. Reverter os commits da etapa e rebuildar o frontend; reiniciar o `axiaatende-backend`. A tela volta
   à caixa de rajada.
2. A `_VOLTA` da migração tira a coluna `faixa`.
3. Rajadas suspensas ou religadas por campanha ficam como estão: religar ou suspender uma a uma pela
   tela antiga, que volta com o passo 1.

## Manual de uso

O manual `docs/manuais/envios.md` passa a dizer errado: que se escolhe o envio numa caixa; que há um
quadro do envio com Suspender e Religar; as colunas Enviado, Entregue, Lido, Resposta e Imagens; e que
os avisos à equipe e os chamados ficam no pé da página.

1. **Para que serve.** Ver, numa lista só, o que aconteceu com cada mensagem que o Marketing mandou a
   cada cliente, e achar rápido quem falta receber e onde cada um parou.
2. **Quem usa e quando.** O dono, depois de aprovar um envio no Marketing e nos dias seguintes, para
   acompanhar a campanha. Quem cuida do atendimento, para ver os avisos à equipe e os chamados.
3. **O caminho comum.**
   1. Abra Envios; a guia Clientes mostra a fila inteira, o mais recente primeiro.
   2. Escolha a campanha no filtro.
   3. Escolha a faixa e a situação (por exemplo: CAM-0008, A−, na fila) para ver quem falta receber.
   4. Troque a situação para "entregue" ou "lido" para ver quem já recebeu.
   5. Para parar a campanha, com ela no filtro, toque em "Suspender a CAM-0008".
4. **O que significa cada sinal.**
   - **na fila:** ainda não saiu; sai nos próximos lotes.
   - **na fila · suspensa / · parada pela nota:** não vai sair até a campanha ser religada.
   - **enviado / entregue / lido:** a última coisa que o WhatsApp informou daquela mensagem.
   - **voltou:** o cliente tocou num botão ou escreveu. O que ele disse está na Recepção.
   - **não quer receber:** tocou em Não quero.
   - **sem aceite, sem responsável, já recebeu, recusou antes, teto do mês:** a mensagem não saiu, e
     este é o motivo.
   - **Quando:** a hora do último acontecimento, não a do envio.
   - **Faixa em branco:** o cliente não tem faixa no ERP, ou a leitura do dia ainda não trouxe.
   - **Comprador em branco:** o contato daquele número não tem nome no cadastro.
5. **O que a tela NÃO faz.** Não mostra o que o cliente escreveu nem a conversa: isso é a Recepção. Não
   mostra mais as horas de cada etapa, só a última. Não suspende um cliente só, nem uma rajada só: é a
   campanha inteira, ou tudo. A faixa é a de hoje, não a do dia do envio. Não mostra envios com mais de
   180 dias.

## Próximo passo

`/writing-plans`, em sessão própria; a execução em outra.
