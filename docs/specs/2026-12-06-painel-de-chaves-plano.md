# Plano — Painel de chaves do AxiaAtende

**Data:** 2026-12-06
**Chamado:** #2436
**Spec de origem:** `docs/specs/2026-12-06-painel-de-chaves.md` (maquete em `docs/specs/2026-12-06-painel-de-chaves-maquete/`)
**Status:** APROVADO (dono, 06/12/2026: "execução fora")
**Executável pelo agente:** não -- tela nova, com a ficha em português de cada chave para o dono ler, uma variável de ambiente no servidor e a prova final por clique dele; executa-se em sessão, com pessoa.

Lido antes de escrever (06/12/2026): a spec inteira; `backend/rotas_custos.py` (o molde da tela restrita por
login); `backend/rotas_telas.py:588` (o "Segurar tudo", único precedente de chave pela tela); os nove scripts
que gravam ajuste (`scripts\olivia.py` com 16 gravações e 20 recusas; `audio`, `aviso_de_aprovacao`, `boletos`,
`chamado_no_whatsapp`, `cooperante`, `material`, `pendencias`, `roteador`); os sete módulos do backend que
gravam ajuste; o `/saude` do recepcionista (`recepcionista.py:337`); o kit de telas já portado
(`frontend/src/components/ui/Botao.jsx`, `Abas.jsx`, `icones/`). A última migração é a 088.

## Passos

**1. Medir e classificar o que existe (só leitura).** Uma tabela com as 65 linhas de `atendimento.ajustes`,
as 3 chaves ausentes do banco e as chaves de ambiente, dizendo de cada uma: liga/desliga, número de
configuração, texto de configuração ou **estado interno** (cursor, marca de aviso, data do vigia, "segurar
envio"); o grupo; o chamado de origem; e o pré-requisito que o script cobra hoje para ligar. De cada
pré-requisito, dizer se o processo das telas consegue conferi-lo (a porta do ERP: sim, as telas têm o agente;
a aprovação de um modelo na Meta: conferir no código).
— arquivos: `C:\SuporteAxia\docs\medicoes\2026-12-06-2436-chaves-do-atendimento.py` e a saída ao lado.
— verificação: a soma bate com a spec (65 linhas; 29 de liga/desliga; 3 ausentes); toda recusa `RECUSADO` dos
nove scripts está na tabela.
— reversão: nada a desfazer.

**2. A lista única das chaves no código (D2).** `backend/chaves.py`: uma ficha por chave (nome técnico, nome em
português, o que faz, o grupo, o tipo, o padrão, o chamado, a frase "ao desligar" e a frase "ao ligar" da
confirmação, e o pré-requisito, quando há), preenchida com a tabela do passo 1. Funções só de leitura:
`estado(con)` (o valor em vigor de cada chave, com "padrão" quando não há linha) e `ficha(chave)`.
— arquivos: `backend/chaves.py`, `tests/test_chaves.py`.
— verificação: `estado` num banco de teste devolve 32 chaves de liga/desliga, com as 3 ausentes marcadas
"padrão" e ligadas; os valores batem com `motor._ajuste` chave a chave.
— reversão: apagar os dois arquivos.

**3. O conferidor (D3).** Um teste que lê o código de `backend\` e reprova: chave lida por `_ajuste` (literal ou
constante `AJUSTE*`) sem ficha; ficha de chave que ninguém lê; linha de liga/desliga num banco recém-migrado
sem ficha.
— arquivos: `tests/test_chaves_conferidor.py`.
— verificação: passa com a lista completa; **tirando uma ficha de propósito, falha nomeando a chave**; pondo de
volta, passa.
— reversão: apagar o arquivo.

**4. O histórico (D8).** Migração `089_chaves_mudancas.sql` com `_VOLTA`: a tabela das mudanças (a chave, o
valor anterior, o novo, quem, por onde, quando). Nenhuma linha de `ajustes` muda.
— arquivos: `backend/migracoes/089_chaves_mudancas.sql`, `089_chaves_mudancas_VOLTA.sql`, o teste da migração.
— verificação: aplicar, rodar a `_VOLTA` e aplicar de novo num banco de teste; a segunda aplicação não muda nada.
— reversão: a `_VOLTA`.

**5. Um caminho só para gravar (D6, D9).** `chaves.mudar(con, chave, valor, quem, por)`: confere que a chave é
de liga/desliga e está na lista; confere o pré-requisito para ligar; grava o valor (criando a linha, se a
chave valia o padrão); grava a linha do histórico; tudo na mesma transação. Recusa devolve o motivo, sem
levantar erro cru.
— arquivos: `backend/chaves.py`, `tests/test_chaves.py`.
— verificação: testes de ligar, desligar, chave fora da lista, chave que não é liga/desliga, pré-requisito
faltando (recusa com o motivo e **nada gravado**), chave ausente que ganha linha, e o histórico com o valor
anterior certo.
— reversão: reverter o commit do passo.

**6. Os scripts passam pelo mesmo caminho.** `scripts\olivia.py` e os outros oito trocam o `INSERT … ON CONFLICT`
de chave de liga/desliga por `chaves.mudar(…, por="script")`. As recusas saem do script e passam a morar no
pré-requisito da ficha; a mensagem impressa continua a mesma. Os ajustes de número, texto e lista continuam
gravados como hoje (a tela não os edita), mas ganham a linha no histórico.
— arquivos: os nove scripts; os testes de script que já existem.
— verificação: os testes dos scripts passam sem mudar a mensagem esperada; `git grep "INSERT INTO
atendimento.ajustes" scripts` só acha gravação de número, texto ou lista.
— reversão: reverter o commit do passo. É o passo de maior superfície: fica num commit só dele.

**7. As rotas (D1, D4, D5, D7).** `backend/rotas_chaves.py`, só no processo das telas, só para
`cfg.chaves_logins` (variável `AXIAATENDE_CHAVES_LOGINS`, no molde de `custos_logins`): `GET /chaves/permitido`;
`GET /chaves` (os grupos com as chaves, o estado, o "desde", o chamado; as chaves de ambiente lidas do `/saude`
do recepcionista, só leitura; os números e textos de configuração, os textos cortados; as últimas mudanças);
`POST /chaves/{chave}/ligar` e `/desligar`.
— arquivos: `backend/rotas_chaves.py`, `backend/config.py`, `backend/main.py`, `tests/test_telas.py` (ou
`tests/test_rotas_chaves.py`).
— verificação: login fora da lista toma 403 nas três rotas; ligar e desligar gravam o histórico com o login;
pré-requisito faltando responde recusa com o motivo; chave de ambiente e número respondem recusa; o estado
interno (cursor, marca) **não aparece** na resposta; o recepcionista fora do ar deixa o grupo "No servidor"
dizendo "não consegui ler", sem derrubar a tela.
— reversão: reverter o commit; sem a variável de ambiente a rota já não existe para ninguém.

**8. A tela (D4, D5, D10).** `frontend/src/Chaves.jsx` e a entrada no menu de `App.jsx` (só quando
`/chaves/permitido` diz sim), com as peças do kit (`Botao`, `Abas`, `Icone`) e os tokens `--at-*`: os quatro
cartões, a busca e os botões com contagem na mesma linha, a tabela por grupo, o selo "padrão", o grupo "No
servidor", "Números e textos" recolhido, a janela de confirmação com a frase da ficha, e "Últimas mudanças".
— arquivos: `frontend/src/Chaves.jsx`, `App.jsx`, `atende.css`.
— verificação: os três conferidores da casa com `--src C:\AxiaAtende\frontend\src` dão zero em `Chaves.jsx`;
uma foto da tela de desenvolvimento ao lado da maquete aprovada, sem diferença de estrutura; `npm run build`
passa.
— reversão: reverter o commit e rebuildar.

**9. O manual.** `docs/manuais/chaves.md`, com as cinco perguntas da spec, e a linha de três colunas no
`docs/manuais/INDICE.md`. No `docs/manuais/olivia.md` (§6, "Como desligar"), dizer que as chaves de
liga/desliga também mudam pela tela, e caçar as frases que dizem "só por script".
— verificação: quem não desenhou abre o manual e faz o caminho comum sem perguntar; a linha do índice tem a
rota entre crases e nada mais na célula.
— reversão: apagar o arquivo e a linha.

**10. Subir.** Bateria inteira (o passo 6 mexe em nove scripts e num módulo novo que as telas e os scripts
carregam; há migração). Commit citando #2436, build do frontend, restart do `axiaatende-backend` pela
Porta-Ação (a 089 aplica na subida). O recepcionista não reinicia: ele não carrega `chaves.py`.
— verificação: `health 200` no `.out` da porta; a tabela das mudanças existe; `GET /chaves/permitido` responde
"não" (a variável ainda não foi posta).
— reversão: o ROLLBACK_PLAN da spec.

**11. Ligar a tela para o dono e provar.** [mão do dono, ver abaixo] Com o login na variável e o restart, o
dono abre Chaves e confere contra a medição do passo 1: 32 chaves de liga/desliga, 30 ligadas e 2 desligadas
(ou o que estiver no dia), as 3 com "padrão". Liga e desliga uma chave de efeito pequeno, escolhida por ele
na hora, e vê as duas linhas em "Últimas mudanças".
— verificação: os números da tela batem com a medição; as duas mudanças aparecem com o nome dele e a hora;
`scripts\olivia.py mostrar`, no servidor, mostra o mesmo estado.
— reversão: o mesmo botão.

**12. Devolver.** Comentar no #2436 com o que a tela faz e o manual, e no #2415 com o que serve de molde para
o ERP (a lista única, o conferidor, o histórico, o caminho único de gravar). Encerrar o #2436 quando o dono
validar.
— verificação: o dono usa a tela lendo só a devolução.
— reversão: reabrir.

## O que só você pode fazer

1. **Liberar o seu login para a tela** (passo 11), em janela elevada, no arquivo de ambiente do serviço das
   telas (o mesmo onde está `AXIAATENDE_CUSTOS_LOGINS`): acrescentar a linha
   `AXIAATENDE_CHAVES_LOGINS=<o seu login>` e reiniciar o `axiaatende-backend`. A sessão não lê nem edita
   esse arquivo.
2. **A prova por clique** (passo 11): ligar e desligar uma chave na tela.
3. **Ler as fichas** (passo 2): o nome em português e a frase "o que faz" de cada chave são escritos pela
   sessão a partir do manual; você corrige o que estiver errado na própria tela, e a sessão ajusta.

```pos-entrega
reiniciar=axiaatende-backend
dono=por o login em AXIAATENDE_CHAVES_LOGINS no ambiente das telas e reiniciar; a prova por clique na tela
```

## Riscos de execução identificados

- **Passo 6 interrompido no meio:** alguns scripts gravando pelo caminho novo e outros pelo antigo. É seguro
  ficar parado: os dois gravam na mesma tabela, e o que muda é só o histórico. Por isso o passo é um commit só.
- **Pré-requisito que as telas não conseguem conferir** (por exemplo, perguntar à Meta se um modelo está
  aprovado): a chave fica **só pelo script** nesta etapa, e a tela mostra o estado com "ligar no servidor". O
  passo 1 diz quais são; se forem mais de três, levar ao dono antes do passo 7.
- **Estado interno tratado como configuração:** um cursor ou uma marca de aviso aparecendo em "Números e
  textos" confunde. O passo 1 separa, e o teste do passo 7 confere que não aparecem.
- **A frase da confirmação promete o que a chave não faz:** as frases "ao desligar" vêm do manual e do código,
  não de memória; o passo 2 cita a origem de cada uma.
- **O histórico não cobre quem grava por fora:** os sete módulos do backend que gravam ajuste (cursor, marca,
  vigia, segurar) continuam sem histórico. São estado interno, fora do escopo; fica dito no manual.
- **Fio da spec não coberto por passo:** o "Segurar tudo" dos Envios continua gravando pelo caminho dele
  (`segurar.py`), com o próprio registro de quem e quando. A tela Chaves o mostra só para leitura.

## Linha de abertura da sessão de execução

Leia `C:\AxiaAtende\CLAUDE.md` e `C:\SuporteAxia\docs\PADRAO-TRABALHO.md`. Execute o plano
`C:\AxiaAtende\docs\specs\2026-12-06-painel-de-chaves-plano.md` (a spec e a maquete estão ao lado; a maquete
aprovada é `docs\specs\2026-12-06-painel-de-chaves-maquete\chaves.png`). Faixa: aplicação de plano aprovado.
Chamado #2436; todo commit cita `#2436`, e o primeiro ato é `tratar 2436 --status em_andamento` pela skill
`/demanda`. Antes de mexer na tela, carregue a skill `/telas`. Decisões que NÃO se reabrem: a tela liga e
desliga só chave de liga/desliga (números e textos só leitura); a voz da OlivIA e as chaves de ambiente não
mudam pela tela; a lista única das chaves mora no código, com conferidor; tela e script gravam pelo mesmo
caminho; o histórico vale daqui para a frente; só para os logins de `AXIAATENDE_CHAVES_LOGINS`. Outra sessão
pode estar com arquivos do AxiaAtende abertos: commite nomeando os arquivos e não reinicie serviço com
migração alheia sem commit na árvore. Pare em "O que só você pode fazer" (o login no ambiente e a prova por
clique). O que vai para a tela durante a execução está no `PADRAO-TRABALHO.md` §1.
