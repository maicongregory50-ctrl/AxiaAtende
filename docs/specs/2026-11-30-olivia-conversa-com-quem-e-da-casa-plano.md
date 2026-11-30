# Plano — A OlivIA conversa com quem é da casa, e o arquivo de interno é identificado por código
**Data:** 2026-11-30
**Chamado:** #2052
**Spec de origem:** C:\AxiaAtende\docs\specs\2026-11-30-olivia-conversa-com-quem-e-da-casa.md
**Status:** APROVADO
**Executável pelo agente:** não -- atravessa três repositórios (AxiaAtende, AxiaGestao, AxiaSecurity); executado na sessão do #1952 por decisão do dono (30/11), e entregue junto com ele

## Context

O dono quer que a equipe (Benedito, Fran e quem mais é da casa) encaminhe boleto de fornecedor pelo
WhatsApp da empresa, e que a OlivIA atenda quem é da casa por conversa, sem menu. Hoje o PDF de interno
vira "logo de cliente" (`logos.receber`) e o interno só encontra menu, botões do roteador e "Anotado".
A spec do #2052 (caminho B, D1–D14) foi aprovada às 13:53. Ele mandou planejar e executar aqui e
entregar com o #1952.

## O que a leitura do código confirmou (30/11/2026, somente leitura)

- **Molde do modo:** o modo carteira (#1754) é o padrão a copiar: `olivia.atender(..., carteira=d)` →
  `_atender` escolhe `instrucao_da_carteira` / `ferramentas_da_carteira` / `_executar_da_carteira` /
  `_falar_na_carteira` (`olivia.py:1226-1379`, `1993-2276`). O modo casa entra como `casa=dict(...)` no
  mesmo laço, com ponto de retorno (`con.transaction()` + `_Desfazer`): API fora → `False` → caminho de hoje.
- **`atender` recusa interno** por `e_de_fora` (`olivia.py:1232`) e a conversa na raiz interna
  (`:1237`); o modo casa passa por cima dos dois só quando `casa` vem preenchido.
- **Os quatro pontos (D8) no motor:** (1) `mostrar_menu_interno` em `motor.py:1006`; (2) a dúvida do
  roteador `_duvida`/`_lista` em `roteador.aplicar` (`roteador.py:431-436`); (3) `campo.texto_de_interno`
  em `motor.py:870`; (4) `logos.receber` em `motor.py:855`. O PDF de interno precisa ir ao trânsito ANTES
  do ponto (4): hoje `boletos.tratar` está em `motor.py:878`, depois.
- **Encaminhamentos já existentes que as ferramentas reusam:** `roteador._no_fio` + `registrar` +
  `_aplicado` (assunto aberto, com a correção de 10 min); a inserção em `atendimento.campo_frases` de
  `campo.texto_de_interno` (`campo.py:833-851`); `clientes_do_dia.do_menu` (nó `interna.clientes`);
  `motor.mostrar_menu(..., False)` (o "Menu do cliente", `motor.py:431-434`); `logos.receber`.
- **A volta à corrente** do boleto que não é boleto já existe: `boletos._devolver_a_corrente` (evento
  sintético `wamid:boleto`, `boletos.py:153-163`); `tratar` deixa passar o wamid que já está no trânsito.
- **Fato que mudou desde a spec:** `boletos.receber` está **LIGADA** desde 30/11 11:44 (a spec diz
  ausente). Com o modo casa desligado nada muda; ligado, o PDF de interno vai ao ERP já no primeiro dia.
- **Migração:** a próxima do AxiaAtende é a **081** (a 080 é do #1620). Aplicada pelo próprio serviço ao
  subir; o restart dos dois serviços é pela Porta-Ação (que não confere a árvore: #2053 — conferir
  `git status` de `backend/migracoes` antes de pedir).
- **ERP:** `sinal_telefone` tem CHECK inline da fase695 (`boletos_recebidos_sinal_telefone_check`); a
  fase nova recria com `equipe` e acrescenta `encaminhado_por_nome`. Reservar por
  `scripts/proxima_fase.py boletos_equipe` (sem `-h`: hoje isso reservou a 700 com nome errado).
- **AxiaSecurity:** `docs/governanca/politica-uso-ia.md` (linha do #1520 em 53, do #1754 em 57, do #1952
  em 74); `design/agentes.json` (entradas OlivIA a partir da 93); cartão em
  `docs/governanca/desligamento-testado.md`.

## Passos

**ERP (AxiaGestão)**

1. **Fase do valor `equipe`** — `schema_axia_faseNNN_boletos_equipe.sql` + `_VOLTA.sql`: recria o CHECK
   de `sinal_telefone` com `equipe`; coluna `encaminhado_por_nome text`; bloco `DO $$` com `faseNNN OK`.
   A `_VOLTA` passa `equipe` a `numero_novo` antes de devolver o CHECK e tira a coluna. Ensaiada e
   aplicada pela Porta-Ação (`ensaiar-fase` → `aplicar-fase`, sistema axiagestao), antes do restart da
   8001. — verificação: ensaio VERDE com a linha OK; depois, a coluna existe — reversão: `_VOLTA`.
2. **A rota e o serviço** — `routers/boletos_recebidos.py`: `POST /whatsapp` aceita `encaminhado_por`
   (Form, opcional, até 120 caracteres); `boletos_recebidos_service.receber(..., encaminhado_por=None)`
   grava o nome; `_aplicar_casamento` põe `sinal_telefone='equipe'` quando há nome (sem comparar o número
   do colega com o cadastro). A regra do "sozinho" não muda (D12): o `exato` já não olha o telefone, e
   `sinal_conta` vale igual. — verificação: `test_1952_caixa.py` ganha: boleto da equipe grava `equipe` e
   o nome; liga sozinho pela mesma regra com a autonomia ligada; conta nova da equipe não liga sozinha;
   `test_1952_rotas.py`: o campo é opcional — reversão: reverter o commit.
3. **A linha na caixa** — `BoletosRecebidosPage.jsx`: o selo `equipe` diz "Encaminhado por <nome>, da
   equipe" (o nome vem de `listar`, que passa a devolver `encaminhado_por_nome`). — verificação: build do
   frontend — reversão: reverter o commit.

**AxiaAtende**

4. **Migração 081** — `backend/migracoes/081_olivia_atende_casa.sql` + `_VOLTA`: em
   `atendimento.boletos_transito`, `tipo text` (hoje `boleto`) e `da_casa text` (o nome de quem é da casa,
   NULL = de fora). A chave `olivia.atende_casa` NÃO é inserida (ausente = desligada). — verificação: a
   migração sobe no banco de teste (`AXIAATENDE_BANCO_TESTE` próprio) — reversão: `_VOLTA`.
5. **A chave e o script** — `olivia.atende_casa(con)` (só vale com `interno.ligado`); `scripts/olivia.py
   ligar-casa | desligar-casa` (molde `ligar-carteira`; recusa ligar com `interno.ligado` desligada).
   — verificação: teste do script no banco de teste — reversão: reverter o commit.
6. **O boleto de interno pelo trânsito (D10, D11)** — `boletos.py`: lista `IDENTIFICADORES` com uma
   entrada (`boleto`: PDF, rota `erp.boleto_recebido`, `frase_do_boleto`, quem pode = qualquer um da casa);
   `tratar` aceita interno SÓ com o modo casa ligado, grava `da_casa` = nome (`internos.quem_e`), e os
   tetos de 5/número e 50/dia contam só `da_casa IS NULL` (para a casa, só os 10 MB). No motor, o PDF de
   interno com o modo casa ligado vai a `boletos.tratar` ANTES de `logos.receber`. `levar` manda
   `encaminhado_por` quando `da_casa` (`erp.boleto_recebido` ganha o campo). — verificação:
   `tests/test_boletos.py`: modo casa desligado = interno segue para a logo, byte a byte; ligado = interno
   entra no trânsito sem teto de quantidade; `levar` manda o nome — reversão: reverter o commit.
7. **O modo casa da OlivIA (D9, D13, D14)** — `olivia.py`, no molde da carteira: `casa(con, saida, ia,
   e, agora, envio, ponto, retrato=None)` → `atender(..., casa=...)`; `instrucao_da_casa` (sem dado,
   em cache) e `fatos_da_casa` no `extra` (primeiro nome, papel, piloto, rótulos dos assuntos abertos do
   retrato, o nome do arquivo que espera destino e "o código não reconheceu", a lista do que dá para
   fazer); ferramentas `levar_ao_assunto` (pelo `roteador._no_fio`/`registrar`/`_aplicado`),
   `frase_da_proxima_foto` (a inserção de `campo_frases` de hoje), `abrir_meus_clientes` (só piloto,
   `clientes_do_dia.do_menu`), `ver_menu_do_cliente` (`motor.mostrar_menu`), `destino_do_arquivo`
   (`logo` refaz a Entrada do documento pelo `eventos_meta` e chama `logos.receber`; `nenhum` registra
   `olivia: casa destino nenhum <wamid>`), `encerrar`. Sem `ler_arquivo_recebido` nem leitura de ERP,
   cliente ou chamado. Travas: a fala que diz ter guardado/recebido/anotado/encaminhado sem a ferramenta
   nesta mensagem vira a frase fixa do que de fato aconteceu; `frase_permitida` vale igual. O documento
   que espera destino é o último documento da pessoa em 24 h sem logo gravada, sem boleto confirmado e
   sem "destino nenhum" registrado (derivado, sem tabela). — verificação: testes com IA falsa: cada
   ferramenta faz o ato de hoje; a fala sem ato é trocada; valor e vencimento nunca vão ao `extra`; API
   fora devolve `False` — reversão: reverter o commit.
8. **Os quatro pontos no motor (D8)** — com `olivia.atende_casa` ligada e `internos.e_interno`: (1) no
   lugar de `mostrar_menu_interno` (a saudação com mensagem esperando continua só soltando); (2) em
   `roteador.aplicar`, no lugar de `_duvida`/`_lista`, com o retrato; (3) antes de
   `campo.texto_de_interno`; (4) o documento que não cita chamado: PDF → trânsito (passo 6); o que volta
   do trânsito (não é boleto, não lido, 10 min) e o que não é PDF → ela, no lugar de `logos.receber`.
   Cada ponto: `False` dela → o caminho de hoje. — verificação: testes do motor: chave desligada não muda
   nenhuma resposta (os testes atuais do menu da casa, do roteador, do campo e da logo verdes); cada um
   dos quatro pontos chega a ela; áudio transcrito de interno entra pelos mesmos pontos — reversão:
   reverter o commit.
9. **O vigia** — `fechar_dia` conta as conversas da casa: termina bem a que encaminhou, guardou a frase,
   confirmou boleto (o trânsito com `da_casa` e estado `boleto`) ou disse que não faz aquilo ali; o resto é
   `sem_saida` e vai no resumo. — verificação: teste do vigia — reversão: reverter o commit.

**Casa**

10. **Política, agentes e cartão** — AxiaSecurity: linha nova em `politica-uso-ia.md` ("conversar com
    quem é da casa", o que vai ao modelo, a chave, como desliga) e a emenda da linha do #1952 (o PDF de
    quem é da casa também vai, com o modo casa ligado); `design/agentes.json` (uso novo, Anthropic, classe
    3); `desligamento-testado.md` ganha `desligar-casa`. `PROJETO.md` do AxiaAtende (*Exijo*: o campo
    `encaminhado_por`) e do AxiaGestão (*Ofereço*). Nota datada nas specs reabertas (#1031, #1036, #1238,
    #1520) e na do #1952. — verificação: cada documento diz o que o sistema passou a fazer — reversão:
    reverter os commits.
11. **Manuais** — AxiaAtende: `campo-equipe.md`, `recepcao.md`, `roteador.md`, `olivia.md` (caçar "menu",
    "Anotado", "É sobre", "Recebi a logo" e corrigir para o modo casa ligado), a partir do `## Manual de
    uso` da spec; AxiaGestão: `boletos-recebidos.md` ganha "Encaminhado por <nome>, da equipe". —
    verificação: `python scripts/conferir_indice.py` no AxiaGestão; quem não desenhou executa o caminho
    comum lendo só o manual — reversão: apagar o que entrou.
12. **No ar, tudo desligado, e a prova** — commits e push nos três repositórios; fase pela Porta-Ação;
    build; restart 8001/3001 e, com `git status` limpo em `backend/migracoes`, `axiaatende-backend` e
    `axiaatende-recepcionista` pela Porta-Ação (aplica a 081). Prova com a chave desligada: interno
    escrevendo "menu" recebe o menu da casa de sempre. Ligar `olivia.atende_casa` é do dono; com ela
    ligada, a prova é uma conversa do dono: "oi" sem menu, um PDF de boleto (o da oficina) vira
    "Recebi o boleto de R$ 250,00..." e aparece na caixa como "Encaminhado por …, da equipe", e um PDF que
    não é boleto recebe a pergunta "para que é?". — verificação: as respostas na conversa e a linha na
    caixa — reversão: ROLLBACK_PLAN da spec.
13. **Devolver os dois chamados** — #2052 e #1952 pela `/demanda`, para quem abriu: o que mudou, os
    manuais, a chave que só o dono liga, e o aviso pronto para o Benedito e a Fran. — verificação: o dono
    liga e usa lendo só a devolução — reversão: reabrir.

## O que só você pode fazer

- **Ligar a conversa com a casa**, quando quiser (sem restart):
  `cd C:\AxiaAtende; .\.venv\Scripts\python.exe scripts\olivia.py ligar-casa` (janela elevada, com
  `$env:AXIAATENDE_AMBIENTE='producao'; $env:AXIAATENDE_PROCESSO='recepcionista'`). Desliga com
  `desligar-casa`. A sessão entrega o comando pronto na devolução.
- Mandar o aviso ao Benedito e à Fran (o texto vai pronto na devolução), ou dizer que a sessão mande.

```pos-entrega
reiniciar=axiagestao-backend
reiniciar=axiagestao-frontend
dono=a fase do ERP (sinal equipe) e o restart de axiaatende-backend e axiaatende-recepcionista (aplica a 081) sao feitos pela sessao via Porta-Acao; ligar olivia.atende_casa e do dono
```

## Riscos de execução identificados

- **Passo 1 (fase):** transação única; aditiva para o código velho (o CHECK aceita mais). Aplicar ANTES
  do restart da 8001. Seguro ficar parado depois dela.
- **Passos 6–8 (motor):** é o caminho de toda mensagem de interno. Risco: com a chave desligada, mudar
  uma resposta de hoje. Coberto pelo teste "chave desligada = byte a byte" e pelos testes atuais do menu
  da casa, roteador, campo e logo. Rodar a bateria relevante (a inteira leva ~3 h) com banco de teste
  próprio, sem colidir com o #1620.
- **Passo 12 (restart do AxiaAtende):** aplica toda migração pendente da árvore (#2053): conferir que não
  há migração alheia sem commit; fora do horário de disparo dos boletins.
- **Interrompido entre ERP no ar e AxiaAtende no ar:** o campo `encaminhado_por` existe sem chamador.
  Seguro.
- **`boletos.receber` ligada:** com o modo casa ligado, o PDF de logo de interno espera o veredito do ERP
  (segundos; até 10 min com o ERP fora) antes de chegar a ela. Aceito na spec (D10).
- **Fios da spec não cobertos por passo próprio:** o achado de `interno.ligado` desligada levar o PDF da
  casa à OlivIA de fora (Fora da spec, vai a chamado próprio); a carência do roteador continua a de hoje.

## Linha de abertura da sessão de execução

Executado nesta mesma sessão (decisão do dono, 30/11). Se for retomado em outra: leia
`C:\AxiaAtende\CLAUDE.md`, `C:\AxiaGestao\CLAUDE.md` e o `PADRAO-TRABALHO.md`, e execute
`C:\AxiaAtende\docs\specs\2026-11-30-olivia-conversa-com-quem-e-da-casa-plano.md` (spec ao lado) — faixa:
aplicação de plano aprovado. Chamado #2052; todo commit cita `#2052`, e o primeiro ato é `tratar 2052
--status em_andamento` pela skill `/demanda`. Não se reabrem: D1–D14, inclusive o boleto da equipe anexar
sozinho pela mesma regra (com `sinal_conta`), ela só encaminhar, nenhuma IA abrir arquivo, só o boleto
ligado nesta etapa. O que vai para a tela durante a execução está no `PADRAO-TRABALHO.md` §1: decisão do
dono, incidente que merece chamado próprio, e passo que depende da mão dele; conserto de caminho feito
dentro do planejado não se narra. Pare em "O que só você pode fazer".
