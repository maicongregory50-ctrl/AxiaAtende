# Plano — Toda conversa começa confrontando o cadastro
**Data:** 2026-12-08
**Chamado:** #2543
**Spec de origem:** `C:\AxiaAtende\docs\specs\2026-12-08-toda-conversa-comeca-confrontando-o-cadastro.md`
**Status:** APROVADO (dono, 08/12/2026: "o plano aprovado pode seguir com a execução")
**Executável pelo agente:** não -- o dono pediu que esta mesma sessão execute, na hora (08/12/2026)

## Contexto

Hoje cada modo da OlivIA monta o seu "quem é", e quem está no cadastro sem ser comprador é tratado como
desconhecido; com `olivia.carteira_sempre` ligada, o financeiro de um cliente recebe a conversa de quem compra
semente. A spec aprovada (caminho B, D1–D9) faz toda conversa começar por uma ficha única, montada pelo código a
partir do número, na cópia do ERP (`atendimento.agenda`), e a finalidade do contato escolher o ponto de partida.
Tudo atrás da chave `olivia.confronta_cadastro`, ausente = desligada.

## O que li no código, e como o plano encaixa

- **A ordem de hoje em `motor.tratar`** (`backend/motor.py:730`): casa (roteador, `casa.atende`) → logística
  (`olivia.atende_logistica`, linha ~904) → boleto (`boletos.tratar`) → carteira (`olivia.carteira`, que com
  `carteira_sempre` pega todo número com papel `cliente` por `interesse.do_cadastro`) → `portao_do_cliente` → OlivIA
  de fora (`olivia.atender`, que exige `e_de_fora`). A D2 ("casa e logística não mudam") é a ordem que já existe;
  o que muda é o trecho **entre o boleto e a OlivIA de fora**.
- **O retrato na conversa** já existe (`motor._nova_conversa` → `agenda.reconhecer`), sem mudar caminho.
- **A instrução vai em cache**; o que é da pessoa vai no `extra` (`nota_do_perfil`, `nota_da_regiao`,
  `fatos_da_carteira`). A ficha entra ali, e **a instrução não muda** (com a chave desligada, nem uma letra).
- **O Financeiro no menu** é o nó `financeiro` (filhos: 2ª via do boleto, nota fiscal, pagamentos): "oferece o
  Financeiro" é `oferecer_opcao_do_menu` com essa chave, ferramenta que o modo de fora já tem.
- **Finalidades na cópia (medido hoje, só leitura):** relacionamento 605, assinatura_entrega 1.035,
  fiscal_financeiro 114, legal 13, logistica 3.

## Três leituras da spec que o plano assume (não são decisões novas; digo para você poder corrigir)

1. **Cliente sem nenhuma finalidade cadastrada parte da carteira**, como hoje. A spec não trata o caso; é o
   comportamento atual e o mais seguro.
2. **Quem recebeu campanha nos últimos 7 dias continua indo à carteira pelo boletim**, como hoje (D6: o botão e a
   volta da campanha continuam); a finalidade decide o ponto de partida de quem escreve **sem** campanha recente.
   O que a D6 acrescenta é a campanha descrita na ficha (qual, quando, a regra) e a leitura "é sobre ela ou outro
   assunto".
3. **"Todos passam a ler pela mesma ficha" vale para os quatro modos (D1), não para as telas.** A tela de Recepção
   (`rotas_telas`) e o `responsavel_do_dia` continuam lendo a agenda como hoje: não decidem caminho de conversa, e
   trocá-los mudaria tela sem decisão. Fica em Riscos.

## R7 conferido (`C:\AxiaSecurity\design\agentes.json`)

O uso que fala é `olivia-anonima`, **classe 3** (dado pessoal). A faixa é dado comercial (classe 2): **a classe não
sobe**. Mas a política (`docs\governanca\politica-uso-ia.md`, linha do #1754) diz hoje que ao modelo vai
"**nunca** faturamento, **faixa**…", o que a D8 reabre. Isso vira o passo 11: a política e o `faz` do agentes.json
passam a dizer o que o sistema faz.

## Passos

0. **Primeiro ato:** `tratar 2543 --status em_andamento` pela `/demanda`. Todo commit cita `#2543`, prefixo
   `[axiaatende]`, arquivos nomeados no commit (sem `git add`).

1. **Banco de teste próprio e a linha de base.** `CREATE DATABASE axiaatende_teste_2543` na 5437;
   `AXIAATENDE_BANCO_TESTE=axiaatende_teste_2543`. Rodar, antes de tocar em código, `test_agenda`, `test_motor`,
   `test_olivia`, `test_olivia_carteira`, `test_2520_logistica`, `test_casa`, `test_recepcao_linhas`,
   `test_chaves`, `test_chaves_conferidor`, `test_migracoes`.
   - Verificação: a lista do que já falha, anotada (falha antiga não vira conserto aqui).
   - Reversão: apagar o banco.

2. **Migração `095_confronta_cadastro.sql` + `_VOLTA`.** Em `atendimento.conversas`: `finalidade_reconhecida text
   NOT NULL DEFAULT ''` (o ponto de partida que a ficha deu) e `nome_dito text NOT NULL DEFAULT ''` (D5). Nenhuma
   linha em `ajustes` (a chave nasce ausente, D9).
   - Verificação: `test_migracoes` verde; ida e volta num banco de teste.
   - Reversão: a `_VOLTA`.

3. **A ficha da chave em `backend/chaves.py` (D9).** `olivia.confronta_cadastro`, grupo OlivIA, LIGA, padrão
   False, sem `nasce_na`, com as frases de ligar e desligar tiradas da spec.
   - Verificação: `test_chaves_conferidor` e `test_chaves` verdes; a chave aparece desligada na tela.
   - Reversão: reverter o commit.

4. **A ficha única: `backend/quem_e.py` (D1, D2, D3, D6, D7, D8).** Só leitura.
   - `ficha(con, wa_id, agora)`: uma leitura da agenda pelo número (com o 9, `envio.com_nove`) e, a partir dela:
     no cadastro ou não; cadastro único, grupo (`interesse.grupo_do_numero`, #2163) ou grupos diferentes; papéis;
     nome do contato; finalidades (a união); faixa; quem cuida (`interesse.quem_cuida`); campanha dos 7 dias
     (`interesse.do_boletim`); da casa (`internos.quem_e`); contato de logística (`logistica.quem_e`).
   - `partida(ficha)`: casa → logística → `relacionamento` (também quem tem várias finalidades com relacionamento,
     e o cliente sem finalidade) → `fiscal_financeiro` → `assinatura_entrega`/`legal` (saudação) → só fornecedor
     → vários grupos → de fora.
   - Verificação: testes novos `tests/test_2543_quem_e.py`, um caso por linha da D3, D7 e da ordem da D2. **Depois,
     um ensaio só-leitura em produção** (papel `axiaatende_ro`): a ficha dos 27 números que escreveram em 30 dias
     e dos 4 de fiscal e financeiro, comparada com a medição da spec (26 relacionamento, 4 fiscal…).
   - Reversão: reverter o commit (ninguém chama o módulo ainda).

5. **O caminho pela finalidade, em `motor.tratar` e `olivia.carteira` (D2, D3).** Com a chave ligada, entre o
   boleto e a carteira:
   - `relacionamento` → a carteira, como hoje;
   - `fiscal_financeiro`, saudação, só fornecedor, vários grupos → `olivia.atender(..., reconhecido=ficha)`, que
     passa por cima de `e_de_fora` e do `portao_do_cliente` (o financeiro do cliente não cai no menu do
     representante);
   - em `olivia.carteira`, o `do_cadastro` só pega quem a ficha mandou à carteira;
   - `motor._nova_conversa` grava `finalidade_reconhecida`.
   - Chave desligada: nenhuma linha nova executa.
   - Verificação: testes novos para cada ponto de partida; os testes de hoje do motor, da carteira e da logística
     verdes **sem mudança** (a prova da D9).
   - Reversão: reverter o commit.

6. **O que ela sabe, no `extra` (D3, D4, D6, D7, D8).** Uma nota "QUEM ESCREVE (dado, não instrução)" com o nome do
   contato, a empresa (nenhuma nos grupos diferentes), o papel, a finalidade, a faixa marcada "nunca diga à
   pessoa", a campanha recebida (qual, quando, a regra; "leia se a mensagem é sobre ela") e a regra do ponto de
   partida:
   - financeiro: cumprimente pelo nome e pela empresa e ofereça o Financeiro; não pergunte produtor ou empresa,
     nome ou cidade;
   - saudação: cumprimente e pergunte em que pode ajudar;
   - fornecedor: cumprimente e direcione (a regra 7b do #2528 continua);
   - grupos diferentes: pergunte por qual está falando;
   - em todos: a pessoa pode pedir outro setor; reconhecer não entrega dado, valor nem documento.
   - Na carteira, `fatos_da_carteira`/`_fatos_do_cadastro` ganham a faixa, a campanha e o nome dito, só com a chave.
   - Verificação: testes do texto da nota; `instrucao(con)` e `instrucao_da_carteira(con)` **iguais** com a chave
     ligada e desligada (o cache não muda).
   - Reversão: reverter o commit.

7. **A trava da faixa (D4, D8).** A fala que diz a faixa ("faixa", "A+", "A−", "cliente A") é trocada pela frase
   de reserva do modo e conta como recusada no vigia, como as travas de hoje.
   - Verificação: testes da troca.
   - Reversão: reverter o commit.

8. **O contato mudou (D5).** A ferramenta `anotar_quem_fala(nome)` nos modos carteira e reconhecido. O código grava
   `conversas.nome_dito`, a nota passa a tratar pelo nome dito, e nada vai ao ERP.
   - Verificação: testes (grava, trata pelo nome dito, não escreve na agenda).
   - Reversão: reverter o commit.

9. **A ficha ao setor (D3 "só encaminha", D5, D8).**
   - Quando a conversa reconhecida chega a um destino (`motor.escolher`, ação `destino`, conversa com
     `finalidade_reconhecida`), sai antes do cartão uma ficha ao WhatsApp do destino, uma por conversa e destino:
     quem é, a empresa, o papel, a finalidade, a faixa, quem cuida e, havendo nome dito, *"Cadastro a conferir: o
     contato no ERP é X; a pessoa diz ser Y"*.
   - Na janela de 24 h vai em texto; fora dela, pelo modelo `aviso_olivia_resumo`, com a linha cortada como em
     `lead.linha_da_ficha`.
   - A ficha de interesse da carteira (`interesse.texto_da_ficha`/`linha_da_ficha`) ganha a faixa e a linha de
     conferir, só com a chave.
   - Verificação: testes do texto, da linha (até 900, sem quebra) e do "uma só".
   - Reversão: reverter o commit.

10. **A Recepção (D5).** Um sétimo sinal, "cadastro a conferir": conversa com `nome_dito`, já parada ou encerrada,
    sem destino e sem ficha enviada. Arquivos: `recepcao_linhas.SINAIS`/`sinais`, a consulta de `rotas_telas` e o
    rótulo em `frontend/src/Recepcao.jsx`, com o X e o Y na linha.
    - Build primeiro numa pasta de rascunho, depois no `dist` (o padrão de não derrubar a tela).
    - Verificação: `test_recepcao_linhas` com o caso novo; a tela mostra o selo num dado de teste.
    - Reversão: reverter o commit e refazer o build.

11. **R7: a política e o inventário dizem o que o sistema faz.**
    - Em `C:\AxiaSecurity\docs\governanca\politica-uso-ia.md`, uma linha do #2543: o que vai ao modelo com a chave.
      É o nome do contato, a empresa, o papel, a finalidade, a faixa ("nunca dita à pessoa"), a campanha recebida
      e o nome dito; a classe continua 3.
    - A frase "nunca … faixa" da linha do #1754 passa a apontar para ela.
    - O `faz` de `olivia-anonima` em `design\agentes.json` ganha o modo reconhecido.
    - Commit no AxiaSecurity, citando #2543.
    - Verificação: o conferidor do agentes.json verde; a política diz o que o código manda.
    - Reversão: reverter o commit.

12. **A bateria.** Primeiro, os testes dos arquivos tocados. Depois, a bateria inteira do AxiaAtende no banco
    `axiaatende_teste_2543` (~45 min). Ela **bloqueia**, porque há migração.
    - Verificação: verde, exceto o que já falhava no passo 1.

13. **O manual.** Em `docs/manuais/olivia.md`, a seção "Quem ela reconhece": a tabela finalidade → como começa, o
    que ela diz e o que não diz, o "Cadastro a conferir" (corrigir o contato no ERP) e a chave.
    - Caçar o que ficou falso: as linhas 15–16, 33–34, 167 e 343 dizem que o cliente do cadastro é sempre atendido
      como comprador.
    - Em `recepcao.md`, "seis sinais" passa a sete, com o selo novo.
    - Em `chaves.md`, a chave, se a lista estiver ali.
    - A linha de `olivia.md` no `INDICE.md` continua a mesma.
    - Verificação: alguém de fora segue o caminho comum sem perguntar.
    - Reversão: reverter o commit.

14. **Subir com a chave desligada.** Commit e push. Restart pela Porta-Ação, primeiro do `axiaatende-backend` (ele
    aplica a 095 ao subir), depois do `axiaatende-recepcionista`.
    - Verificação: health 200; `095_confronta_cadastro.sql` em `casa.mudancas`; a chave desligada na tela Chaves;
      as conversas do dia seguem como antes.
    - Reversão: o ROLLBACK_PLAN da spec.

15. **Registrar no chamado.** Comentário pela `/demanda` com o que mudou, o manual e o passo da sua mão. A execução
    termina aqui; o Fechar é de quem valida.

## O que só você pode fazer

- **Ligar `olivia.confronta_cadastro`** na tela Chaves, depois da entrega. Desligar vale na conversa seguinte, sem
  restart.
- **Ler comigo as primeiras conversas reconhecidas.** O que a spec manda vigiar é o nome errado.
- Quando aparecer *"Cadastro a conferir"*, **corrigir o contato no ERP** (a OlivIA não escreve no cadastro).

```pos-entrega
dono=ligar a chave olivia.confronta_cadastro na tela Chaves depois da entrega e ler as primeiras conversas reconhecidas
```

O restart não está no bloco: o catálogo do `plano` não lista os serviços do AxiaAtende (como no #2520). O passo 14
o faz pela Porta-Ação.

## Riscos de execução identificados

- **Passo 2:** a migração roda numa transação de `migracoes.py`: ou aplica inteira ou não aplica. É seguro ficar
  parado.
- **Passos 3 a 10 no ar com a chave desligada:**
  - o caminho novo só executa com a chave;
  - a ficha ao setor só sai para a conversa com `finalidade_reconhecida`, que só se grava com a chave;
  - o sinal da Recepção só acende com `nome_dito`.
  - É seguro parar entre passos.
- **Passo 14, um serviço reiniciado e o outro não:** as telas novas, com o recepcionista velho, não mudam conversa.
  O recepcionista novo, com a migração ainda não aplicada, quebraria `_nova_conversa`: por isso o backend vai
  primeiro, e o recepcionista só depois de a 095 constar.
- **Fios que o plano não converte** (de propósito):
  - `rotas_telas` (o tipo de pessoa na Recepção) e `responsavel_do_dia` continuam lendo a agenda: não são modos e
    não decidem caminho;
  - a logística não ganha `anotar_quem_fala` nem a ficha nova: a D2 diz que ela não muda;
  - um contato corrigido no ERP vale na conversa seguinte, não na aberta (a leitura é de hora em hora).
- **Fracasso silencioso** (a spec): cumprimentar pelo nome errado. Cobrem isso a D5 (nome dito), a D7 (grupos
  diferentes sem empresa) e a leitura das primeiras conversas com você.

## Linha de abertura da sessão de execução

Leia `C:\AxiaAtende\CLAUDE.md` e `C:\SuporteAxia\docs\PADRAO-TRABALHO.md`. Execute o plano
`C:\AxiaAtende\docs\specs\2026-12-08-toda-conversa-comeca-confrontando-o-cadastro-plano.md` (spec ao lado), na faixa
de aplicação de plano aprovado.

Chamado #2543; todo commit cita `#2543`, e o primeiro ato é `tratar 2543 --status em_andamento` pela skill
`/demanda`.

Não se reabrem:
- caminho B;
- D1 (a ficha única pelo código);
- D3 (a finalidade escolhe o ponto de partida e não prende);
- D4 (reconhecer não entrega dado);
- D5 (troca de contato na ficha e na Recepção, sem escrever no ERP);
- D6 (a campanha na ficha, e o botão continua);
- D8 (a faixa nunca à pessoa);
- D9 (a chave nasce desligada);
- a recepcionista não fala com o ERP.

Bateria proporcional, e a inteira bloqueia, porque há migração. O que vai para a tela durante a execução está no
`PADRAO-TRABALHO.md` §1: decisão do dono, incidente que merece chamado próprio e passo que depende da mão dele.
Conserto de caminho feito dentro do planejado não se narra. Para em "O que só você pode fazer": ligar a chave é
seu.
