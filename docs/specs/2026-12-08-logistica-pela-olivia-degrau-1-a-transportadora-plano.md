# Plano — Logística pela OlivIA, primeiro trecho: a transportadora
**Data:** 2026-12-08
**Chamado:** #2520 — a metade do AxiaAtende; a do ERP é o #2521, com plano próprio no AxiaGestão
**Spec de origem:** `docs/specs/2026-12-08-logistica-pela-olivia-degrau-1-a-transportadora.md`
**Status:** APROVADO (dono, 08/12/2026, com o caminho A do PDF)
**Executável pelo agente:** não — melhoria de vários módulos do processo exposto, com prova que depende do #2521 no ar e de um contato marcado no ERP

## Leitura da spec (Fase 1)

- **Escopo:** D1 a D13, só no AxiaAtende. O ERP (#2521) fica fora e pode subir depois: com os campos ausentes, a
  agenda grava vazio, ninguém é reconhecido, e nada muda (D2).
- **Os fios que encostam** viram os passos 2 a 11. O vigia das 23:40 e a função do desfecho estão no passo 10. A
  pesquisa das 4h30 não se aplica (a spec diz isso).
- **Medição que falta** (a spec diz "não medido"): quantos números são, ao mesmo tempo, contato de transportadora
  e cliente ou equipe. Vira o passo 1. Não muda decisão: a precedência já está na D3.
- **Conformidade com a casa:** R7 diz "muda", e vira o passo 11 (a frase na política de uso de IA). R2, R3 e R4
  estão conformes, sem passo.
- **Manual legal:** não se aplica, e a spec diz por quê.
- **Lacuna da spec, decidida pelo dono em 08/12/2026 (ver "Decisão do dono: o PDF" no fim):** a D5a diz que o arquivo de nota ou de CT-e
  mandado na conversa não é baixado. A D5a também diz que o boleto de fornecedor segue o caminho do #1952, que
  não muda. Mas `boletos.tratar` (`backend/boletos.py:110`) roda no motor **antes** de qualquer modo da OlivIA.
  Com a chave `boletos.receber` ligada, ele toma e baixa **todo PDF** de quem não é da casa. Para conferir se é
  boleto, ele precisa baixar o arquivo. A transportadora é cadastro com papel fornecedor, então o PDF do CT-e
  que ela mandar seria baixado pelo caminho do boleto. As duas frases da D5a não cabem juntas para o contato de
  logística.

## O contrato com o ERP (o #2521 segue estes nomes)

O plano do #2521 ainda não existe. Para os dois lados não adivinharem, este plano fixa os nomes, e o plano do ERP
os adota. Se o ERP precisar de outro nome, o passo 3 ou o 4 muda junto, no mesmo dia.

- **`GET /atendimento/agenda`:** cada linha ganha `finalidades` (lista de texto: `logistica`,
  `assinatura_entrega` e as outras; vazia ou ausente = nenhuma). `papeis` pode trazer `transportadora`.
- **`GET /logistica/agente/fretes-em-andamento[?com_contato=1]`:** devolve uma lista. Cada item tem:
  - `frete_id`, `transportadora_codigo` (o código do cadastro), `carga` ("carga 189");
  - `direcao`: `coleta` ou `entrega`;
  - `situacao`: `contratado` ou `em_rota`;
  - `rota`, `data` (ISO) e `carga_numeros` (o texto do banner: peso, volumes, caminhão);
  - `outra_ponta`: `{codigo, nome, cidade, endereco}`;
  - `cte`: `{chegou, numero, recebido_em}`;
  - `nota_outra_ponta`: `{chegou, numero, recebido_em}`, ou `null` na entrega;
  - só com `com_contato`: `contato_outra_ponta`, `{nome, celular}` ou `null`.
  - Sem valor, sem chave de acesso, sem arquivo.

## Passos

1. **Medir a precedência (só leitura).**
   - O quê: um script de medição em `C:\SuporteAxia\docs\medicoes\2026-12-08-2520-precedencia.py`, com a saída
     ao lado. Ele lê os contatos com celular dos cadastros de transportadora movimentada (os 19 da medição) e
     cruza com a agenda do atendimento: quantos números já são equipe, representante, cliente ou produtor.
   - Verificação: a contagem fica escrita no plano, nesta linha, antes do passo 5.
   - **Medido em 08/12/2026:** 15 celulares de 14 transportadoras. 10 são só fornecedor na agenda, 5 também são
     clientes, nenhum é da casa. A precedência da D3 (a logística vem antes da carteira) vale para esses 5.
   - Reversão: nenhuma.

2. **A migração `092_logistica.sql`, com `092_logistica_VOLTA.sql`.**
   - O quê: três mudanças no banco do atendimento.
     - `atendimento.agenda.finalidades text[] NOT NULL DEFAULT '{}'`.
     - `atendimento.fretes_andamento`, a cópia: as colunas do contrato, `copiado_em`, e o contato da outra
       ponta em colunas que ficam nulas sem a chave da D5b.
     - `atendimento.fichas_logistica`, no molde de `atendimento.interesses`: conversa, número, cadastro, frete,
       o que a pessoa disse, `destino`, `enviada_em`, `atualizada_em`.
     - A VOLTA tira as três.
   - Verificação: `tests/test_migracoes*` passa. Num banco de teste, a ida e a volta aplicam sem erro.
   - Reversão: a VOLTA, à mão. Mudança aplicada não se edita (`migracoes.py`).

3. **A agenda lê as finalidades e roda de hora em hora (D2).**
   - O quê, em `backend/agenda.py`:
     - `atualizar` grava `finalidades` (ausente = `{}`).
     - `proxima_leitura` passa a ser a próxima hora cheia.
     - `reconhecer` devolve as finalidades no retrato.
   - Também: `backend/main.py` (o laço `ler_o_cadastro` e a docstring), e o texto "às 06:00" em `chaves.py:196`
     e em `responsavel_do_dia.py:13`. O `responsavel_do_dia.seguir` continua depois de cada leitura; ele é
     idempotente (a spec diz isso).
   - Verificação: os testes da agenda passam. Um teste novo cobre dois casos: a linha sem o campo grava `{}`, e
     `proxima_leitura` às 10:20 devolve 11:00.
   - Reversão: reverter o commit. A agenda volta a uma leitura por dia.

4. **O cliente da porta e a cópia dos fretes em andamento (D7).**
   - O quê:
     - `erp.fretes_em_andamento(cfg, token, com_contato=False)`, no molde de `erp.fretes_liberados`.
     - Um módulo `backend/fretes_andamento.py` com:
       - `volta(cfg)`, que troca a cópia numa transação;
       - `ligado(con)`;
       - `do_cadastro(con, codigo)`, os fretes daquela transportadora;
       - `velha(con, agora)`.
     - `com_contato` só é pedido com a chave `olivia.logistica_passa_contato` ligada. Desligada, as colunas do
       contato ficam nulas.
     - Com o ERP fora, a cópia anterior fica, e o erro fica no log.
     - A volta entra no laço de um minuto dos fretes liberados, nas telas.
   - Verificação: testes com o ERP fingido, em quatro casos:
     - a cópia é trocada;
     - o ERP fora mantém a anterior;
     - sem a chave, nenhum telefone é gravado, nem pedido;
     - a lista vazia esvazia a cópia.
   - Reversão: reverter o commit.

5. **O reconhecimento (D1, D3, D4, D10).**
   - O quê: `logistica.quem_e(con, wa)` devolve o contato de logística a partir da agenda. É contato de logística
     o número com a finalidade `logistica` num cadastro de transportadora, fornecedor ou produtor. O retrato
     traz o primeiro nome, o cadastro, a cidade, o papel e os fretes da cópia.
   - A precedência, no `motor.py`:
     1. quem é da casa continua antes;
     2. o modo logística vem depois do que é da casa e da vaga, e **antes** do `atende_carteira` e do portão do
        cliente (o contato de transportadora que também é cliente fica na logística);
     3. o transportador sem cadastro segue como hoje.
   - O modo logística entra **antes** do `boletos.tratar` para o contato de logística (caminho A): nenhum PDF
     dele é baixado, com a chave dos boletos ligada ou não.
   - Verificação: testes da precedência, um por linha da D3 (equipe; transportadora que também é cliente; sem
     cadastro; chave desligada).
   - Reversão: reverter o commit. A chave desligada já devolve o caminho de hoje.

6. **O modo logística: a instrução e os fatos (D4, D5, D5a, D6).**
   - O quê: `olivia.logistica(...)`, no molde de `olivia.carteira`.
   - A instrução diz quem escreve e o que ela não fala:
     - valor;
     - telefone de terceiro;
     - arquivo;
     - frete de outra transportadora;
     - cliente ou produtor que não seja a outra ponta do frete dele.
   - Os fatos entregues ao modelo dependem do contexto (a tabela da D5):
     - **sem frete com ela:** os fretes liberados, como no #2128;
     - **contratado ou em rota:** mais a outra ponta (nome, cidade, endereço) e o estado dos documentos.
   - O que não vai ao modelo, pelo código (D6): nenhum frete de outra transportadora, nenhum telefone.
   - A cópia velha faz o modelo receber "não consigo conferir agora".
   - O documento mandado na conversa recebe a frase da D5a, sem baixar o arquivo (caminho A): "por segurança
     não recebo documento por aqui; confiro pelo sistema". Para o boleto, ela pede que vá ao financeiro.
   - Verificação: testes que conferem o que **entra no modelo**, um por contexto, e que provam a ausência:
     - nenhum `valor`;
     - nenhum telefone;
     - nenhum frete de outra transportadora.
   - Reversão: reverter o commit.

7. **As ferramentas dela (D5, D5b, D8).**
   - **Colher a proposta** no contexto "sem frete": a mesma ferramenta e a mesma chave do #2128
     (`proposta_frete`), sem cópia.
   - **Registrar o que ele trouxe:** grava em `fichas_logistica` com a carga identificada.
   - **O cartão da outra ponta:** só existe com `olivia.logistica_passa_contato` ligada **e** frete contratado ou
     em rota com aquela transportadora. O cartão sai pelo código, depois da frase dela. O número nunca vai ao
     modelo. Sem contato cadastrado na outra ponta, a ferramenta diz isso, e ela leva o pedido a quem cuida de
     fretes.
   - Verificação: testes de quatro casos:
     - com a chave desligada, a ferramenta não aparece na lista dada ao modelo;
     - com a chave ligada e sem frete, também não aparece;
     - com frete em rota, o cartão sai e o texto não tem o número;
     - sem contato, a ficha vai a quem cuida de fretes.
   - Reversão: reverter o commit.

8. **A ficha a quem cuida de fretes (D8).**
   - O quê: o destino de Fretes da tela Destinos recebe a ficha: quem é, a transportadora, a carga, e o que a
     pessoa disse, com as palavras dela.
   - Dentro da janela de 24 h, vai como texto. Fora dela, vai pelo modelo do resumo (`olivia_resumo`, como no
     #1288). Coisa nova sai de novo, marcada "atualizada".
   - Verificação: testes da janela, de fora da janela e da atualização. Sem destino de Fretes configurado, a
     ficha fica gravada sem `enviada_em`, e o vigia a conta.
   - Reversão: reverter o commit.

9. **A trava de fala (D9).**
   - O quê: "avisei", "já passei" e "encaminhei", ditos antes de a ficha ter `enviada_em`, entram na trava, como
     `relatorio_erp.prometeu_sem_envio` na carteira.
   - Verificação: um teste com a frase recusada e outro com a frase aceita depois do envio.
   - Reversão: reverter o commit.

10. **As chaves, a Recepção e o vigia (D12, D13).**
    - **As chaves:** `olivia.atende_logistica` e `olivia.logistica_passa_contato`, as duas ausentes =
      desligadas, com ficha em `backend/chaves.py`. A segunda tem a primeira como pré-requisito.
    - **A Recepção:** `recepcao_linhas.tipo` ganha "transportadora" e "logística", e o assunto ganha
      "logística".
    - **O desfecho:** `desfecho.terminou_bem` aceita a ficha de logística entregue.
    - **O vigia:** `olivia.fechar_dia` conta as conversas de logística e as fichas que não saíram.
    - Verificação:
      - `tests/test_chaves_conferidor.py` passa;
      - o teste que conta as chaves sobe em 2;
      - há testes da Recepção e do resumo.
    - Reversão: reverter o commit.

11. **A frase na política de uso de IA (R7 "muda").**
    - O quê: em `C:\AxiaSecurity\docs\governanca\politica-uso-ia.md`, uma frase: o nome e o endereço da outra
      ponta de um frete contratado, o nome da transportadora e o do contato vão ao modelo no modo logística. O
      telefone não vai.
    - Commit no repositório do AxiaSecurity, citando #2520.
    - Verificação: a política diz o que o sistema passou a mandar.
    - Reversão: reverter o commit.

12. **A bateria.** Os testes novos e a bateria inteira do AxiaAtende, que é serviço exposto e leva migração (ela
    bloqueia a entrega).
    - Verificação: a bateria inteira verde. Uma falha que já existia vai a `reference_achados_sem_chamado`, não
      vira conserto aqui.

13. **O manual `docs/manuais/olivia.md`.** O texto é o da seção "Manual de uso" da spec, publicado como o quarto
    modo dela.
    - Caçar o que ficou falso: "três modos", e "a agenda às 06:00" (aqui e em `docs/manuais/envios.md`, se
      disser).
    - A rota e a tela não mudam: a linha do índice continua a mesma. Conferir que `olivia.md` está no índice.
    - Verificação: alguém de fora segue o caminho comum do manual sem perguntar.
    - Reversão: reverter o commit.

14. **Subir com as chaves desligadas.**
    - O quê:
      - commit com o prefixo `[axiaatende]` e `#2520`, e push;
      - restart pela Porta-Ação, primeiro do `axiaatende-backend` (aplica a migração ao subir e lê a agenda),
        depois do `axiaatende-recepcionista`.
    - Verificação:
      - health 200;
      - `092_logistica` na tabela de migrações;
      - uma linha nova em `atendimento.agenda_leitura`, e a seguinte uma hora depois;
      - as duas chaves desligadas na tela Chaves;
      - quem escreve não percebe diferença.
    - Reversão: o ROLLBACK_PLAN da spec.

15. **A prova, com o #2521 no ar.**
    - Antes de começar, três coisas precisam estar prontas:
      - a agenda trazendo `finalidades` e o papel `transportadora`;
      - a cópia de fretes com ao menos um frete;
      - um contato real marcado como Logística, que não seja da casa.
    - Liga `olivia.atende_logistica` e confere a primeira conversa real na Recepção, em quatro pontos:
      1. o tipo é "transportadora";
      2. ela o tratou pelo nome;
      3. respeitou o contexto do frete;
      4. a ficha chegou a quem cuida de fretes.
    - A segunda chave fica desligada, como a spec decide.
    - Verificação: os quatro pontos.
    - Reversão: desligar a chave, na hora.

16. **Registrar no chamado.**
    - O quê: `comentar 2520` com o trecho no ar e a prova.
    - A entrega (`entregar 2520 --devolucao`) depende de o #2520 fechar com este trecho ou seguir até os
      próximos. Hoje ele é o chamado do projeto inteiro, e os próximos trechos estão em "Fora" da spec. Isso é
      decisão do dono, registrada na hora da entrega.
    - Verificação: o diário do chamado diz o que está no ar e o que falta.
    - Reversão: nenhuma.

## O que mudou na execução (08/12/2026)

- **A migração 092 tem uma coluna a mais:** `atendimento.conversas.logistica`, a marca da conversa do modo
  logística. A Recepção (assunto "logística") e o vigia (as conversas do dia) a leem. Escritor único:
  `olivia._atender`.
- **O modo é um módulo próprio**, `backend/logistica.py`, no molde do modo casa (`casa.py`): a instrução, os
  fatos, as ferramentas, a execução, a fala, a ficha e o cartão. A cópia é `backend/fretes_andamento.py`.
  As ferramentas: `registrar_aviso` (a ficha), `anotar_proposta_frete` (a do #2128, só sem frete com ela) e
  `passar_contato_da_outra_ponta` (só com a segunda chave e com frete dela).
- **D4, a cidade de quem escreve:** a agenda não traz a cidade do cadastro, e o contrato não a pede. Ela sabe
  o nome, o cadastro e o papel. A cidade que ela diz é a da outra ponta do frete.
- **O número que é contato de Logística de duas transportadoras não é reconhecido:** ela não escolhe no chute
  de qual frete falar.
- **O contrato que valeu é o do ERP, não o deste plano.** O #2521 subiu em paralelo (fase741, commits 22ec09e9
  e 603a4231) antes de ler o contrato daqui. A porta devolve `transportadora`, `carga`, `direcao`,
  `situacao` ("contratado" | "em rota"), `origem`/`paradas`/`destino`, `data_frete`, a carga em campos
  (`produtos`, `peso_kg`, `bags`, `paletes`, `granel`, `caminhao`), `outra_ponta` como **lista** de
  `{nome, cidade, endereco, contato_nome, contato_celular}` (o contato só com `com_contato`), e `cte` e `nota`
  como `{numero, recebido_em|recebida_em}` ou **nulo = não chegou**. Sem id do frete: a chave da cópia é o número
  da "carga 189". O atendimento foi ajustado a esse formato (`fretes_andamento._linha`), que é o que a porta
  do ERP declara em `backend/schemas/logistica.py`, `FreteEmAndamento`. A agenda já trazia `finalidades` e
  o papel `transportadora` com os nomes deste plano.
- **Ligar a primeira chave pela tela confere a porta do ERP** (`erp.conferir_andamento`). Sem o #2521 no ar, a
  tela recusa.

## O que só você pode fazer

- **No ERP**, com o #2521 no ar: marcar como Logística o contato de uma transportadora real. A CJS (Jardel) não
  tem contato cadastrado hoje.
- **Ligar a chave** "A OlivIA atende a logística", na tela Chaves, depois da prova do passo 15. A chave "passa o
  contato da outra ponta" fica desligada até você decidir.
- **Dizer se o #2520 fecha com este trecho**, ou se segue aberto até os próximos.

```pos-entrega
dono=marcar um contato de transportadora como Logistica no ERP (com o #2521 no ar) e ligar a chave olivia.atende_logistica na tela Chaves depois da prova
```

O restart não está no bloco: o catálogo do `plano` não aceita os serviços do AxiaAtende (a Porta-Ação os
reinicia, mas o validador do bloco não os lista). O passo 14 o faz pela Porta-Ação.

## Riscos de execução identificados

- **Passo 2, migração interrompida:** ela roda numa transação, com trava (`migracoes.py`). Ou aplica inteira, ou
  não aplica. É seguro ficar parado ali.
- **Passo 3, a agenda de hora em hora:** são 24 leituras por dia, de 1.167 linhas. Uma leitura que falha mantém a
  agenda anterior (já é assim). O `responsavel_do_dia.seguir` roda 24 vezes; é idempotente, e a chave dele tem o
  teto de 40 linhas.
- **Passo 4, a cópia com dado de terceiro em repouso:** o nome e o endereço da outra ponta ficam no banco do
  processo exposto. Hoje são 2 fretes. O telefone só entra com a segunda chave.
- **Passos 5 a 10 com o ERP sem o #2521:** a agenda grava `finalidades` vazia, e ninguém é reconhecido. É o estado
  seguro, e pode durar dias.
- **O contrato com o ERP:** se o #2521 sair com outro nome de campo, o reconhecimento fica mudo, sem erro. A prova
  do passo 15 é o que acusa isso. Por isso ela é passo, e não rodapé.
- **Passo 14, restart:** o recepcionista para por segundos. A Meta reentrega o que chegar nesse intervalo.

## Decisão do dono: o PDF (08/12/2026)

**Escolhido: A.** Nas palavras do dono: *"vamos desligar a recepção dos boletos, e manter o caminho A, os
boletos vão para o DDA em breve"*. A chave `boletos.receber` é desligada na tela Chaves, fora deste plano. Ela
vale também para o boleto de quem é da casa (#2052): desligada, nenhum PDF vai ao ERP pelo WhatsApp. O passo 5
não depende dela: o contato de logística fica fora do caminho do boleto mesmo que a chave volte a ser ligada.

As duas saídas que estavam na mesa:

**O PDF que o contato de logística manda.** A D5a da spec diz duas coisas: (1) o arquivo de nota ou de CT-e
mandado na conversa não é baixado; (2) o boleto em PDF de fornecedor segue o caminho do #1952. Para a
transportadora, que é fornecedor, as duas frases não cabem juntas. O caminho do boleto baixa o PDF para saber se é
boleto.

- **A (recomendado): o contato marcado como Logística não passa pelo caminho do boleto.**
  - Nenhum PDF dele é baixado, e ela diz que confere pelo sistema.
  - Risco: o boleto que esse mesmo número mandar não é guardado no ERP. Ela diz para mandar ao financeiro.
- **B: o caminho do boleto continua primeiro.**
  - O PDF é baixado e lido. Se não for boleto, é descartado, e ela diz que confere pelo sistema.
  - Risco: o CT-e e a nota são baixados, o que a D5a diz que não acontece.

## Linha de abertura da sessão de execução

Leia `C:\AxiaAtende\CLAUDE.md` e `C:\SuporteAxia\docs\PADRAO-TRABALHO.md`. Execute o plano
`C:\AxiaAtende\docs\specs\2026-12-08-logistica-pela-olivia-degrau-1-a-transportadora-plano.md`, com a spec ao lado.
É aplicação de plano aprovado.

Chamado #2520. Todo commit cita `#2520`, e o primeiro ato é `tratar 2520 --status em_andamento` pela skill
`/demanda`.

Não se reabrem:
- as decisões D1 a D13 da spec;
- o contrato com o ERP escrito no plano;
- a decisão do PDF (caminho A) e o desligamento da recepção dos boletos.

O #2521 (ERP) é outra sessão e outro repositório. Aqui só se consome a porta dele.

O que vai para a tela durante a execução está no `PADRAO-TRABALHO.md` §1: decisão do dono, incidente que merece
chamado próprio e passo que depende da mão dele. Conserto de caminho feito dentro do planejado não se narra.

Pare no passo 15 se o #2521 não estiver no ar: o trecho fica no ar com as chaves desligadas, e o chamado recebe um
comentário dizendo isso.
