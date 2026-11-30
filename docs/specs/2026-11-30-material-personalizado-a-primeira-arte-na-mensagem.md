# Material personalizado: a primeira arte chega na mensagem, e as demais num toque

**Data:** 2026-11-30
**Chamado:** #1620 (AxiaAtende) — desenho único com o #1621 (AxiaMarketing), cuja spec aponta para esta
**Status:** APROVADO

## Contexto

O dono, em 18/11/2026: *"Campos Gerais não precisa convite, já tem autorização no sistema."* E em
30/11/2026, ao aprovar este desenho: o material com a marca da revenda *"é material de apoio para ele,
não é um marketing que nós estamos fazendo com ele. Aliás, ele está esperando esse material."*

Hoje o envio de tipo `material` sai sempre pelo modelo de uso `convite` (`pecas_da_revenda`): a capa e
os botões "Quero receber" / "Não quero receber". As imagens só saem depois do toque, na janela de
24 h (`backend/envio.py`, docstring e `_mandar_um`). A única exceção é a janela já aberta (#1267,
`Envio._na_janela`). Sem toque, não chega imagem nenhuma.

Fora da janela de 24 h a Meta só aceita modelo aprovado, e um modelo leva **uma** mídia no cabeçalho.
O único formato com várias imagens é o carrossel, que tem o número de cartões fixo no modelo e corta
a imagem para formato largo (documentação da Meta lida em 23/11/2026). Por isso "todas as artes numa
mensagem só, inteiras" não existe.

O dono separou dois tipos (30/11/2026):

1. **Envio em massa** (boletim, informativo, peça específica, a clientes e compradores): **sempre arte
   única**. É o envio `direta` de hoje, e não muda nesta etapa.
2. **Material personalizado** (folders e banners com a marca da revenda, como os da Campos Gerais): a
   **primeira arte já inteira** na mensagem paga, com **um botão** para receber as demais.

## Os fios que encostam

Medido no código do AxiaAtende em 30/11/2026.

**O que a mudança escreve, e quem mais escreve ali**

- `atendimento.modelos` (duas linhas novas, uso e botão novos): só as migrações escrevem. Leem para
  decidir: `envio.receber_pedido` (`USO_DO_TIPO`: o modelo do pedido tem de ser do uso do tipo),
  `envio._mensagem` (os botões saem de `m["botao"]`), `modelos_meta.componentes` (a forma que vai à
  Meta), e o AxiaMarketing, que lê o cadastro pela porta local (`uso_do_modelo`).
- `envio_destinatarios.imagens_enviadas`: hoje só `Envio._mandar_imagens` escreve. Passa a ter um
  segundo escritor, `_mandar_um`, que grava 1 quando a mensagem paga já levou a primeira arte. Leem
  para decidir: `mandar_imagens_pendentes` (o que falta mandar) e a tela Envios (`rotas_telas.py`).
- `envio_destinatarios.resposta` e `resposta_em`: escrevem `tratar_toque` (`quero`, `nao_quero`),
  `tratar_texto_de_convidado` (`texto`), `_falar_pelo_toque` e `falar` (`falar`), `_na_janela`
  (`resposta_em`) e `interesse.py` (`saber`, #1754). Leem para decidir: `mandar_imagens_pendentes`
  (`resposta = 'quero' OR sem_convite`, e `resposta_em` dentro de 24 h), `_mandar_imagens` (a janela),
  `eventos_erp.py` e `rotas_pedido.py` (o que vai ao ERP e ao resumo do KR2), a tela Envios.
- `atendimento.consentimentos`: `tratar_toque` grava `aceite` no toque `quero`. O botão novo usa a
  mesma carga (`envio:<id>:quero`), então o toque em "Receber as demais" grava um aceite, como hoje.
- `atendimento.ajustes`: uma chave nova, `material.personalizado`, lida na hora de mandar.

**Quem volta depois**

- `mandar_imagens_pendentes`, a cada minuto: manda o que falta enquanto `resposta_em` está dentro de 24 h.
- O portão do cliente (#1189, `motor.portao_do_cliente`): quem recebeu um envio nos últimos 30 dias e
  escreve recebe a linha do representante. Continua, e na mesma mensagem dele as artes pendentes saem.
- O empurrão dos estados ao ERP (#1090, `eventos_erp.py`): lê o `convite_wamid` e a resposta; a linha
  do material personalizado tem os mesmos campos.
- O resumo do lote ao representante (#1142, #1271): sai como hoje, uma vez por lote.
- O teto de duas por mês (#1163) só vale para `papel = 'comprador'`; as 25 linhas de revenda têm o
  papel nulo, e ele não as alcança.

## O universo medido

Banco de produção do AxiaAtende, leitura `axiaatende_ro`, 23/11 e 30/11/2026.

- **5 revendas** receberam material pelo `pecas_da_revenda` desde 15/10; **4 têm aceite gravado** hoje
  (Agro Real, Campos Gerais, Casa Rural, Cooper Palmasola); a Agro Simil não tem. Nenhuma está com
  recusa como último consentimento.
- **21 convites pagos** a revendas: 14 a quem já tinha aceite antes do convite (1 "quero", 1 "não",
  12 sem toque; 8 de 78 imagens entregues) e 7 a quem não tinha (4 "quero", 2 sem toque; 21 de 42).
- **Artes por envio de revenda:** 3 (5 linhas), 4 (1), 6 (10), 7 (5), 8 (4). **Nenhum envio teve uma
  arte só.**
- Em todas as 25 linhas `aceite_cadastro` está `false`: o AxiaMarketing não manda a chave (#1621).
- **Nenhum envio de material desde 18/11/2026.**
- O limite de marketing por pessoa da Meta (erro 131049) barrou **2** mensagens da casa (30/10 e
  11/11), as duas em informativo a cliente que não tinha recebido nada nosso nos 7 dias anteriores.
- O tempo do convite ao "quero", nas 5 vezes em que houve: mínimo 5 min, mediana 8 min, máximo 2 h 26.

Não medido: como a imagem do cabeçalho aparece na conversa (inteira ou em miniatura cortada). Na
migração 044 está anotado que, com botões de resposta rápida, o toque na foto abre a foto. A prova
no número do dono mostra.

## Conformidade com o Manual legal

não se aplica: não é assunto tributário nem legal do ERP.

## Conformidade com a casa

não se aplica: o desenho não cria segredo, serviço, porta, agente, chamada a modelo de IA nem dado
novo fora do banco do atendimento, que já tem backup. Vale o `CLAUDE.md` deste projeto: regra 6
(*categoria declarada é a verdadeira*), e por isso os dois modelos novos são propostos como
**Marketing**; e regra 4 (*consentimento não se apaga*), e por isso a recusa gravada continua
tirando a revenda da lista (`recusou_antes`) até a retomada no ERP.

## Decisão

1. **O modelo novo, `material_personalizado`** (Marketing, imagem no cabeçalho, um botão de resposta
   rápida, "Receber as demais"). O cabeçalho leva a **primeira arte da revenda, inteira**. O texto:

   > Olá, {{1}}! O seu material personalizado chegou, preparado com o apoio de {{2}}. Veja como ficou
   > a primeira arte. Toque em "Receber as demais" e mandamos as outras aqui na conversa.

   `{{1}}` é o primeiro nome; `{{2}}` é quem atende a revenda (o representante do cadastro do ERP, na
   forma de `nome_de_quem_atende`). O nome do representante está no texto de propósito: o dono
   relatou que o representante teme a empresa passar na frente dele.
2. **Sem botão de saída.** Decisão do dono (30/11/2026): o material é apoio que a revenda espera, e
   parar de receber é conversa comercial com ele ou com o representante. O desligamento é a tela
   Parceiras (tirar a autorização) ou a marca "não enviar", que já existem.
3. **As demais artes saem de graça**, na janela de 24 h, em três situações: o toque no botão; qualquer
   mensagem escrita pela revenda depois de receber; e, se ela não reagiu, a próxima vez que escrever
   ao número (até 30 dias depois do envio). A primeira arte não é repetida.
4. **Janela já aberta** (#1267): continua como hoje. Todas as artes saem de graça, sem mensagem paga.
5. **Material de uma arte só:** modelo `material_personalizado_arte_unica`, o mesmo texto sem o
   convite ao toque e sem botão.
6. **Quem recebe:** toda revenda autorizada na tela Parceiras, com WhatsApp de envio e sem "não
   enviar". O convite antigo deixa de ser usado para revenda. O AxiaMarketing passa a mandar
   `aceite_cadastro = true` nessas linhas (#1621): a autorização que o sistema já tem.
7. **Uma chave**, `material.personalizado`, que nasce desligada. Desligada, o pedido que pede o modelo
   novo sai pelo convite de hoje.
8. **Envio em massa em arte única** fica registrado como regra do dono; o envio `direta` já é assim.

O toque em "Receber as demais" grava um aceite em `consentimentos`, como o "Quero receber". Fica
assim de propósito: é a mesma carga, e o aceite registrado dá a essa revenda o caminho da janela
aberta nos envios seguintes.

## Escopo desta etapa

**Dentro**

- AxiaAtende: a migração dos dois modelos, do uso, do botão, da fonte `quem_atende` e da chave; o
  envio (`receber_pedido`, `mandar_lotes`, `_mensagem`, `_mandar_um`, a soltura por texto e pela
  mensagem seguinte); `modelos_meta` (o botão e o exemplo); a tela Envios; os testes; o manual.
- AxiaMarketing (#1621): o pacote e a peça da revenda pedem o modelo novo e mandam o aceite; os
  textos da aprovação e os manuais deixam de falar em convite para a revenda.
- A prova no número do dono antes de qualquer revenda.

**Fora**

- O convite à lista do comprador (`abertura_do_canal`, `_convite_a_lista`), que é envio em massa com
  mais de uma arte: continua como está. Trazê-lo para a regra da arte única é decisão à parte.
- O carrossel e a mensagem paga por arte: descartados nesta etapa.
- O botão "mais tarde" com agenda: descartado pelo dono.
- Reenvio do que a Meta barrar por limite (131049): a linha fica `falhou`, como hoje.
- Qualquer mudança no consentimento, na recusa, nos lotes, no teto ou no resumo ao representante.

## Impacto em produção

- AxiaAtende: uma migração (cadastro e chave, nada muda com a chave desligada) e restart do
  `axiaatende-recepcionista` e do `axiaatende-backend` (as telas).
- AxiaMarketing: restart do `axiamarketing-backend` e do `axiamarketing-publicador`.
- Meta: dois modelos novos propostos pelo dono, em janela elevada (`python -m backend.modelos_meta
  --propor --so <nome> --imagem <arte>`). Nada no número, nada editado nem apagado.
- A ordem: o AxiaAtende primeiro (o cadastro do modelo tem de existir quando o AxiaMarketing o pedir);
  depois o AxiaMarketing; a chave só liga depois de a Meta aprovar e de a prova passar.
- Dado tocado: nenhuma linha existente é alterada.

## ROLLBACK_PLAN

1. **Sem código:** desligar a chave `material.personalizado` (`scripts\material.py desligar`, que o plano
   cria). O pedido volta a sair pelo convite `pecas_da_revenda`, na hora, sem restart.
2. **O AxiaMarketing:** reverter o commit do #1621 e reiniciar; o pedido volta a pedir
   `pecas_da_revenda` e a não mandar o aceite.
3. **O AxiaAtende:** reverter o commit e reiniciar. A migração tem `_VOLTA.sql`: apaga os dois
   modelos e a chave e devolve as três constraints à lista de antes. Só roda se nenhum envio usou os
   modelos novos; se usou, os modelos ficam inativos (`ativo = false`) e a linha do envio permanece.
4. Os modelos aprovados na Meta ficam lá, sem uso. Não se apaga modelo na Meta.
5. O que já foi entregue a uma revenda não se desfaz.

## Manual de uso

**Para que serve.** A revenda autorizada recebe o material com a marca dela sem precisar aceitar
convite: a primeira arte chega pronta na mensagem, e as outras num toque.

**Quem usa e quando.** O dono, quando aprova no AxiaMarketing uma peça ou um pacote com versão da
revenda. A revenda, quando a mensagem chega. O representante, que é citado na mensagem e recebe o
resumo do lote.

**O caminho comum.**
1. O dono aprova o material no AxiaMarketing, como hoje.
2. Na janela do envio (dias úteis, 9h30 às 17h), a revenda recebe uma mensagem com a primeira arte e
   o botão "Receber as demais".
3. Ela toca, ou escreve qualquer coisa, e as outras artes chegam em seguida.
4. Na tela Envios, a linha mostra quantas artes saíram do total.

**O que significa cada sinal.**
- **1 de N** na coluna das artes, sem resposta: a primeira arte chegou na mensagem paga e a revenda
  ainda não reagiu. Não é falha.
- **N de N**: tudo entregue.
- **Sem convite** (o sinal do #1267): a janela já estava aberta e tudo saiu de graça.
- **Falhou**, com o erro 131049: a Meta barrou a mensagem pelo limite de marketing daquela pessoa.
  Nada foi cobrado e nada sai de novo sozinho.
- **Convidado**, com o modelo antigo: a chave estava desligada na hora do envio.

**O que NÃO faz.**
- Não manda todas as artes de uma vez sem a revenda reagir: só a primeira.
- Não tem botão para a revenda parar de receber: isso é a tela Parceiras, com o dono.
- Não reenvia sozinho o que a Meta barrou.
- Não vale para o envio em massa a clientes e compradores, que continua em arte única.

O manual de hoje (`docs/manuais/envios.md`) diz que o material vai por convite e que as imagens só
saem depois do "Quero receber": passa a dizer errado para a revenda, e o plano o corrige.

## Próximo passo

`/writing-plans`: um plano para o AxiaAtende (#1620) e um para o AxiaMarketing (#1621), escritos na
sessão do desenho; a execução é em sessão própria.
