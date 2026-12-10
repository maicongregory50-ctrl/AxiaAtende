# Plano — OlivIA atende o produtor que chega pelo anúncio de cooperantes
**Data:** 2026-12-10
**Chamado:** #2594
**Spec de origem:** `docs/specs/2026-12-10-olivia-atende-o-produtor-do-anuncio-de-cooperantes.md`
**Status:** APROVADO (dono, 10/12/2026: "seguir com os planos de execução da 2594")
**Executável pelo agente:** não — melhoria de vários módulos do processo exposto, com tela nova na Chaves (maquete antes) e prova que depende do anúncio publicado na Meta

## Leitura da spec (Fase 1)

- **Escopo:** D1 a D11, só no AxiaAtende, o guia `docs/olivia/cooperante.md`, a linha 85 da base, testes e
  manuais. O AxiaMarketing entregar o número sozinho fica fora.
- **Os fios que encostam** viram os passos 3 a 10. O `cooperante.py` (#1664) não é tocado. O módulo novo se chama
  `backend/multiplicador.py` para não se confundir com ele.
- **Conformidade com a casa:** R7 diz "conforme", e pede conferir a linha `olivia-anonima` em
  `C:\AxiaSecurity\design\agentes.json`. A linha lista cada modo e cada chave da OlivIA, e o modo novo a torna
  incompleta. Por isso ela vira o passo 11.
- **Manual legal:** não se aplica, e a spec diz por quê.
- **Três pontos que a spec deixou ao plano, e o plano decide (são "como", não "o quê"):**
  1. **Onde fica a ficha:** em `atendimento.leads`, que já tem os campos certos. O município vai em
     `municipio`/`uf`, a área em `tamanho` e o que planta em `produto`. A marca `cooperante: anúncio` ou
     `cooperante: assunto` vai em `finalidade`, como fazem as fichas de empresa e de região distante
     (`lead.MARCAS`). Assim, a ficha não pede coluna nova.
  2. **Onde se registra o número do anúncio (D8):** na tela Chaves, grupo OlivIA, como a chave de lista
     `olivia.cooperante_anuncios`. Hoje a tela só liga e desliga (`rotas_chaves.py` tem só `ligar` e `desligar`).
     Por isso ela ganha um editor de valor, só para as duas chaves novas: a lista de números e o destino da
     ficha, este escolhido entre os destinos ativos. **Isso é tela: a maquete em imagem vai ao dono antes do
     código** (passo 9).
  3. **A segunda rede (D2) em quais modos:** a ferramenta entra no modo de fora, inclusive com a nota do
     cadastro do #2543. O modo carteira e o modo casa ficam sem ela. Quem é da casa continua no modo casa, como a
     spec manda. O cliente da carteira que escreve sobre multiplicar no meio de um boletim é caso raro, e ali ela
     segue a carteira. Isso está nos riscos.
- **Migração:** só uma coluna, `atendimento.conversas.cooperante`. É a marca da conversa: as mensagens seguintes
  ficam nela, e a Recepção e o vigia a leem. O número **098**, porque o 097 está em uso, ainda sem commit, pelo
  #1927 (`097_pedido_com_imagem.sql`).

## Passos

1. **Medir antes de mexer (só leitura).**
   - O quê: um script em `C:\SuporteAxia\docs\medicoes\2026-12-10-2594-antes-de-mexer.py`, com a saída ao lado:
     - quantos ajustes `olivia.*` estão ligados hoje (a precedência real);
     - se `OLIVIA_FALA` está ligada, pela saúde da tela Chaves;
     - qual é o destino ativo da DJ (hoje o 2) e se ele tem número de WhatsApp.
   - Verificação: os três números escritos nesta linha antes do passo 3.
   - Reversão: nenhuma.

2. **A migração `098_cooperante.sql`, com `098_cooperante_VOLTA.sql`.**
   - O quê:
     - `atendimento.conversas.cooperante boolean NOT NULL DEFAULT false`;
     - os três ajustes, todos desligados ou vazios:
       - `olivia.atende_cooperante` = false;
       - `olivia.cooperante_destino` = o id do destino da DJ, lido pelo nome "Djeison de Oliveira" e nunca
         escrito à mão; sem o destino, nulo;
       - `olivia.cooperante_anuncios` = `[]`.
     - A VOLTA tira a coluna e os três ajustes.
   - Verificação: `tests/test_migracoes*` passa. A ida e a volta aplicam sem erro num banco de teste.
   - Reversão: a VOLTA, à mão.

3. **O reconhecimento e a precedência (D1, D3).**
   - O quê:
     - `multiplicador.do_anuncio(con, anuncio)`: o número está na lista `olivia.cooperante_anuncios` e não é o
       de uma vaga aberta (a vaga vence);
     - `multiplicador.conversa_dela(con, pessoa, agora)`: a conversa aberta marcada `cooperante`;
     - `multiplicador.atende(con, olivia, e, agora)`: chave ligada, a OlivIA existe, quem escreve não é da casa
       (`internos.e_interno`), e a mensagem traz um anúncio de cooperante ou cai numa conversa marcada.
   - No `motor.tratar`, o degrau entra logo depois de `vaga.tratar`. Fica depois da casa e da vaga e antes de:
     - `pendencias.oferecer`;
     - logística;
     - boletos;
     - `atende_reconhecido`;
     - carteira;
     - portão do cliente;
     - o modo de fora.

     Com isso ele também fica antes da regra 22a, do filtro de fornecedor e da ficha de empresa, que moram no
     modo de fora.
   - Verificação: testes da precedência, um por linha da D3:
     - interno com o anúncio continua na casa;
     - anúncio de vaga continua na vaga;
     - anúncio de cooperante de um cliente do cadastro vai ao cooperante;
     - DDD do MS com o anúncio não ouve a regra 22a;
     - chave desligada segue o caminho de hoje;
     - a segunda mensagem, sem referência, fica na conversa marcada.
   - Reversão: reverter o commit. A chave desligada já devolve o caminho de hoje.

4. **O modo cooperante: a instrução, o guia e os fatos (D4, D5).**
   - O quê:
     - o guia curto `docs/olivia/cooperante.md`, com as quatro promessas do anúncio e a lista do "nunca" da D5;
     - `multiplicador.instrucao(con)`, no molde de `logistica.instrucao`, lendo esse guia. Diz:
       - primeiro, uma pergunta curta que confirma o interesse e pergunta o município;
       - depois a área e se já planta nabo forrageiro ou milheto;
       - cada pergunta uma vez;
       - o nome vem do perfil;
       - a quem perguntar preço, data, padrão, frete ou unidade: "isso é combinado com quem cuida da
         cooperação, conhecendo a área";
     - `multiplicador.fatos(con, estado)`: o nome do perfil, o cadastro (o `quem_e` do #2543, quando houver) e o
       que já foi anotado. O que já foi dito não se pergunta de novo.
     - `olivia._atender` ganha o ramo `estado["cooperante"]`, como o da logística, com a instrução, os fatos e
       as ferramentas próprias.
     - O rascunho de 18/11 continua fora da leitura.
   - Verificação: testes do que **entra no modelo**:
     - o guia vai;
     - o rascunho não vai;
     - o cadastro aparece só quando existe;
     - com a área já anotada, os fatos dizem isso.
   - Reversão: reverter o commit.

5. **As ferramentas e a ficha (D6, D7).**
   - O quê, em `multiplicador.ferramentas`:
     - `anotar_cooperante` (município, UF, área em hectares, o que planta), gravando em `atendimento.leads`
       com a marca da origem;
     - `entregar_ficha`;
     - `encerrar`.
   - As marcas da D6 são calculadas **pelo código**, nunca pelo modelo:
     - "abaixo dos 80 ha do anúncio";
     - "fora da região do anúncio" (UF fora de MS e PR);
     - "conferir o raio de Londrina e Maringá" (PR);
     - "não informou".
   - A ficha vai ao destino de `olivia.cooperante_destino`, no molde de `lead.mandar` e `logistica.mandar`:
     - dentro da janela de 24 h de quem recebe, como texto;
     - fora dela, pelo modelo `olivia_resumo`;
     - mensagem nova depois do envio manda a ficha de novo, marcada "atualizada";
     - sem destino, ou com erro, ela fica gravada sem `enviada_em`.
   - Depois da ficha, sai o cartão de contato da DJ, pelo código e depois da fala dela.
   - Ninguém é recusado: não existe ferramenta de recusa.
   - `lead.MARCAS` e `lead.tipo` ganham "cooperante", e o texto da ficha diz "veio do anúncio de cooperantes"
     ou "pelo assunto".
   - Verificação: testes de cada marca da D6, da janela aberta, da janela fechada, da ficha atualizada, do
     destino ausente e do cartão depois da ficha.
   - Reversão: reverter o commit.

6. **A trava de fala (D9).**
   - O quê: `multiplicador.falar`, no molde de `logistica.falar`. "Já passei", "avisei" e "encaminhei", ditos
     antes de a ficha ter `enviada_em`, são trocados pela frase fixa. Preço e valor (`olivia.frase_permitida`)
     continuam barrados.
   - Verificação: um teste com a frase recusada antes do envio e aceita depois, e um com um valor em R$.
   - Reversão: reverter o commit.

7. **A segunda rede: o assunto (D2) e a linha 85 da base.**
   - O quê:
     - no modo de fora (`olivia.ferramentas`), com a chave ligada, a ferramenta `conversa_de_cooperante`. Ela
       marca a conversa e responde já no modo cooperante, na mesma mensagem;
     - a linha 85 de `docs/olivia/base-da-empresa.md` passa a valer só com a chave desligada. A instrução do
       modo de fora diz, com a chave ligada, "quem quer multiplicar semente, ser cooperante ou viu o anúncio:
       `conversa_de_cooperante`".
   - Verificação:
     - com a chave desligada, a ferramenta não está na lista dada ao modelo;
     - ligada, ela está, e a conversa sai marcada;
     - "quero multiplicar semente" com o modelo fingido escolhendo a ferramenta vai ao modo cooperante, sem
       `SEM_DEMANDA`.
   - Reversão: reverter o commit.

8. **As chaves, a Recepção e o vigia (D10, D11).**
   - **As chaves:** três fichas novas em `backend/chaves.py`:
     - `olivia.atende_cooperante` (liga);
     - `olivia.cooperante_destino` (número);
     - `olivia.cooperante_anuncios` (lista).

     Todas com `nasce_na="098"`. A chave de ligar exige destino preenchido.
   - **A Recepção:** `recepcao_linhas` ganha o assunto e o tipo "cooperante", e o destino é o da ficha.
   - **O desfecho:** `desfecho.terminou_bem` aceita a ficha de cooperante entregue.
   - **O vigia:** `olivia.fechar_dia` conta:
     - as conversas de cooperante, as fichas entregues e as que não saíram;
     - as mensagens com referência de anúncio que não é de vaga nem de cooperante. É o fracasso silencioso
       da spec, e a Recepção mostra essas mensagens.
   - Verificação:
     - `tests/test_chaves_conferidor.py` passa, e o teste que conta as chaves sobe em 3;
     - há testes da Recepção e do resumo, incluindo o anúncio desconhecido.
   - Reversão: reverter o commit.

9. **A tela Chaves edita as duas chaves novas (D8).**
   - **Antes do código:** uma maquete em imagem, pela skill `/telas`, mostrada ao dono. Mostra a lista de
     números de anúncio, com acrescentar e tirar, e o destino escolhido entre os destinos ativos. **Para aqui
     até o "fechado" dele.**
   - O quê:
     - `rotas_chaves.py` ganha `PUT /chaves/{chave}/valor`, só para as chaves com `editavel=True` na ficha, que
       são as duas novas;
     - a gravação passa por `chaves.mudar`, com histórico em `atendimento.chaves_mudancas`;
     - a lista aceita só dígitos (o `source_id` da Meta);
     - um número que já é de uma vaga aberta é recusado, com o nome da vaga;
     - o destino precisa ser um destino ativo;
     - `Chaves.jsx` ganha o editor nas duas linhas.
   - Verificação:
     - testes da rota: recusa chave não editável, recusa texto, recusa número de vaga, grava com histórico;
     - build do frontend numa pasta de rascunho (`reference_vite_build_outdir_rascunho_sem_derrubar_tela`);
     - o conferidor da skill `/telas` passa.
   - Reversão: reverter o commit.

10. **A bateria.** Os testes novos e a bateria inteira do AxiaAtende: o serviço é exposto e leva migração, então
    ela bloqueia a entrega.
    - Verificação: a bateria inteira verde. Uma falha que já existia vai a `reference_achados_sem_chamado`, sem
      conserto aqui.

11. **A linha do agente no AxiaSecurity (R7).**
    - O quê: em `C:\AxiaSecurity\design\agentes.json`, na linha `olivia-anonima`:
      - `faz` ganha o modo cooperante: o que vai ao modelo (município, área, cultura, o nome do perfil e o
        cadastro, a mesma classe 3), as ferramentas e a ficha à DJ;
      - `interruptor` ganha `olivia.atende_cooperante`.
    - Commit no repositório do AxiaSecurity, citando #2594.
    - Verificação: a linha diz o que o sistema passou a fazer, e o conferidor do painel (se houver) passa.
    - Reversão: reverter o commit.

12. **Os manuais.**
    - `docs/manuais/olivia.md` ganha a seção "O produtor do anúncio de cooperantes", com o texto da seção
      "Manual de uso" da spec. A frase que manda quem quer multiplicar a Fornecedores fica condicionada à chave.
    - `docs/manuais/recepcao.md` ganha o tipo "cooperante" e o aviso do anúncio desconhecido.
    - `docs/manuais/chaves.md` ganha as três chaves e o editor de valor.
    - Caçar o que ficou falso: "Fornecedores, sem promessa" e a contagem de modos da OlivIA.
    - A rota e a tela não mudam, e a linha do índice continua a mesma.
    - Verificação:
      - alguém de fora segue o caminho "registrar o número do anúncio e ligar a chave" sem perguntar;
      - `olivia.md`, `recepcao.md` e `chaves.md` estão no `INDICE.md`.
    - Reversão: reverter o commit.

13. **Subir com a chave desligada.**
    - O quê:
      - commit com o prefixo `[axiaatende]` e `#2594`, nomeando os arquivos e por trecho
        (`git add -p`), porque `motor.py` e `chaves.py` têm alterações do #1927 sem commit. Depois, push;
      - build do frontend;
      - restart pela Porta-Ação: primeiro o `axiaatende-backend` (aplica a 098 ao subir), depois o
        `axiaatende-recepcionista`.
    - Verificação:
      - health 200;
      - `098_cooperante` na tabela de migrações;
      - as três chaves na tela Chaves: a de ligar desligada, o destino da DJ preenchido e a lista vazia;
      - quem escreve não percebe diferença.
    - Reversão: o ROLLBACK_PLAN da spec.

14. **A prova, antes do anúncio sair.**
    - O quê: liga `olivia.atende_cooperante` com a lista ainda vazia e prova a segunda rede. Um número de teste,
      que não é da casa, escreve "vi o anúncio, quero multiplicar semente". Confere na Recepção:
      1. o tipo é "cooperante";
      2. a primeira fala é curta e pergunta o município;
      3. nenhuma pergunta repetida;
      4. a ficha chegou à DJ com as marcas certas;
      5. o cartão da DJ chegou depois.
    - O número do anúncio só existe depois de publicado. O teste pelo anúncio é a primeira conversa real,
      depois de o dono registrar o número.
    - Verificação: os cinco pontos.
    - Reversão: desligar a chave, na hora.

15. **Registrar no chamado e devolver.**
    - O quê: `comentar 2594` com o que está no ar e a prova. Depois, `entregar 2594 --devolucao`, com o
      parágrafo para a DJ que a spec pede (o que a ficha traz e o que a OlivIA promete: as quatro linhas do
      anúncio e nada além).
    - Quando: só com o "pode devolver" do dono.
    - Verificação: o diário do chamado diz o que está no ar e o que falta (registrar o número do anúncio).
    - Reversão: reabrir.

## O que mudou na execução (10/12/2026)

**Decisão do dono, com os passos 1 a 8 já feitos** (commit `020948b`): *"essa troca de informação de número de
anúncio precisa ser automatizada entre Atende e Marketing"*. A D8 da spec foi reescrita, e com ela:

- **O passo 9 sai.** Não há editor na tela Chaves, nem a lista `olivia.cooperante_anuncios`, nem a maquete. O
  destino da ficha continua sendo um ajuste, só para leitura na tela, e nasce na DJ.
- **A migração 098 muda antes de ser aplicada:** no lugar do ajuste da lista, a tabela `atendimento.anuncios`
  (o número da Meta, o código ANU, o atendimento, o estado e quando chegou).
- **Entra o passo 9b, no Atende:** a porta `POST /pedido/anuncio` (chave `X-Axiaatende-Chave`, idempotente pelo
  número da Meta), e `multiplicador` lê a tabela.
- **Entra o passo 9c, no AxiaMarketing:**
  - a migração `063_anuncio_leva_ao_atendimento.sql` acrescenta `acervo.anuncios.atendimento` ('' ou
    `cooperante`), `atende_avisado` (o último estado confirmado pelo Atende) e `atende_erro`, e marca o ANU-0001;
  - `anuncios.propor` aceita `atendimento`, só no anúncio novo com o botão de WhatsApp;
  - o passo do publicador (`anuncios_passo.rodar`) ganha a volta "avisar o Atende" para o anúncio com número da
    Meta e com atendimento cujo estado ainda não foi confirmado.
  - Testes no Marketing. Commit no repositório do Marketing, citando `#2594`.
- **O restart do Marketing:** `axiamarketing-publicador` e `axiamarketing-backend` juntos (#1291), depois da
  migração 063.

## O que só você pode fazer

- **Ligar a chave** "A OlivIA atende o produtor do anúncio de cooperantes" na tela Chaves, depois da prova do
  passo 14.
- **Publicar o ANU-0001 só depois de a chave estar ligada.** O número vai sozinho do Marketing ao Atende quando a
  Meta cria o anúncio; antes de a chave estar ligada, quem tocar ouve que não há demanda.
- **Dizer "pode devolver"** para a devolução do passo 15.

```pos-entrega
dono=ligar olivia.atende_cooperante na tela Chaves depois da prova; publicar o ANU-0001 so com a chave ligada
```

O restart não está no bloco: o catálogo do `plano` não aceita os serviços do AxiaAtende. O passo 13 o faz pela
Porta-Ação, como no #2520.

## Riscos de execução identificados

- **Passo 2, migração interrompida:** ela roda numa transação, com trava (`migracoes.py`). Ou aplica inteira ou
  não aplica, e é seguro ficar parado ali.
- **O #1927 com alterações sem commit em `motor.py` e `chaves.py`:**
  - o commit desta etapa vai por trecho (`git add -p`), sem levar o que é do outro chamado;
  - se o #1927 commitar antes, o trecho se rebaseia sem conflito, porque os pontos de inserção são outros;
  - a 097 é dele, por isso esta é a 098.
- **A spec do #2594 foi escrita em outra sessão:** se ela ainda estiver aberta no mesmo chamado, as duas
  escrevem nos mesmos arquivos. A execução começa conferindo o `documentos 2594` e o `git log`.
- **Passo 3, a precedência:** o degrau novo fica antes de `pendencias.oferecer`. Quem tem chamado esperando e
  chega pelo anúncio vai ao cooperante, o que é raro (o chamado é de quem é da casa ou cliente com chamado).
  A pessoa da casa nunca entra, porque `internos.e_interno` vem antes.
- **Passo 7, a segunda rede só no modo de fora:** o cliente da carteira, no meio de um boletim, que escreve
  "quero multiplicar" segue na carteira. Fica no vigia se aparecer.
- **O anúncio publicado com a lista vazia:** é o fracasso silencioso da spec. O vigia do passo 8 o conta, e a
  segunda rede (D2) pega quem escreve sobre o assunto. A frase pronta do botão, sozinha, cairia no modo de fora.
- **`OLIVIA_FALA` desligada:** sem o objeto `olivia`, o modo não existe e nada muda. O passo 1 mede isso.
- **Passo 13, restart:** o recepcionista para por segundos, e a Meta reentrega o que chegar nesse intervalo.

## Linha de abertura da sessão de execução

Leia `C:\AxiaAtende\CLAUDE.md` e `C:\SuporteAxia\docs\PADRAO-TRABALHO.md`. Execute o plano
`C:\AxiaAtende\docs\specs\2026-12-10-olivia-atende-o-produtor-do-anuncio-de-cooperantes-plano.md`, com a spec ao
lado. É aplicação de plano aprovado.

Chamado #2594. Todo commit cita `#2594`, e o primeiro ato é `tratar 2594 --status em_andamento` pela skill
`/demanda`. Antes de escrever, confira `documentos 2594` e `git status`: o #1927 tem alterações sem commit em
`motor.py` e `chaves.py`, e o commit vai por trecho.

Não se reabrem:
- as decisões D1 a D11 da spec;
- a ficha em `atendimento.leads`;
- a lista de anúncios na tela Chaves;
- o módulo `backend/multiplicador.py`, sem tocar `cooperante.py`;
- a migração 098.

O que vai para a tela durante a execução está no `PADRAO-TRABALHO.md` §1: decisão do dono, incidente que merece
chamado próprio e passo que depende da mão dele. Conserto de caminho feito dentro do planejado não se narra.

Pare no passo 9 até o dono fechar a maquete. Os passos 3 a 8 não dependem dela. Pare no passo 14 com a chave
ligada só se a prova passar; senão, desligue e comente no chamado.
