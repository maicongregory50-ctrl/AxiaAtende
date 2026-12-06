# Painel de chaves do AxiaAtende

**Data:** 2026-12-06
**Chamado:** #2436 (a versão do atendimento do #2415)
**Status:** APROVADO

## Contexto

O dono, em 04/12/2026 (#2415): *"Precisamos a lista de chaves em funcionamento em um painel de controle do
sistema."* E em 06/12/2026: *"vamos rodar a versão em axiaatende, depois levamos aos demais projetos."*

O que motivou, nesta mesma semana: o dono precisou de uma janela elevada no servidor para subir a espera
da rajada de 5 para 8 segundos; a sessão que calibrava a OlivIA não conseguiu virar chave nenhuma; e três
chaves novas nasceram sem linha no banco, valendo "ligada" só pelo código.

Hoje (medido em 06/12/2026, banco de produção em leitura e código):

- as chaves moram em `atendimento.ajustes` (`chave`, `valor`, `atualizado_em`), lidas a cada uso por
  `motor._ajuste`: mudar vale na hora, sem restart;
- ver ou mudar é por script no servidor, em janela elevada (`scripts\olivia.py` e outros);
- nenhuma tela mostra as chaves. O único precedente de chave mudada pela tela é o "Segurar tudo" dos
  Envios (`PUT /ajustes/segurar-envio`, `rotas_telas.py:588`);
- a tabela não guarda quem mudou, o valor anterior nem para que a chave serve. A explicação está no
  manual da OlivIA e em comentários do código;
- alguns scripts recusam ligar sem o pré-requisito (a carteira sem o texto aprovado, o relatório sem a
  porta do ERP, o modo casa sem `interno.ligado`);
- a tela Custos já é restrita a logins nomeados (`AXIAATENDE_CUSTOS_LOGINS`, `rotas_custos.py:164`).

## Os fios que encostam

**O que a etapa escreve, e quem mais escreve ali**

- `atendimento.ajustes`: a tela passa a escrever o valor das chaves de liga/desliga. Escrevem hoje os
  scripts (`scripts\olivia.py` e os de cada assunto), o "Segurar tudo" (`envio.segurar`), o vigia da
  OlivIA (`olivia.vigia_dia`), o cursor das pendências (`pendencias.cursor`) e as marcas de aviso
  (`pendencias.antivirus_*`). **Quem lê para decidir:** todo o recepcionista (`motor._ajuste`, a cada
  mensagem), o envio em lote e as telas. A tela só escreve em chave de liga/desliga que esteja na lista
  do código; cursor, marca e texto ficam fora do alcance dela.
- Uma tabela **nova** de histórico das mudanças. Escrevem a tela e, daqui para a frente, os scripts.
- Nada mais. O recepcionista não ganha escrita nenhuma.

**Quem volta depois**

- O recepcionista, a cada mensagem: lê a chave e muda de comportamento na hora. É o efeito desejado, e é
  por isso que a tela confirma antes.
- O `/saude` dos dois serviços, que publica parte das chaves: continua lendo do mesmo lugar.
- Os scripts, que continuam valendo: tela e script gravam pelo mesmo caminho e aparecem no mesmo
  histórico.

## O universo medido

Banco de produção do AxiaAtende, leitura `axiaatende_ro`, e o código em `backend\`, 06/12/2026.

| O quê | Quanto |
|---|---|
| Linhas em `atendimento.ajustes` | 65 |
| De liga/desliga (valor verdadeiro ou falso) | 29: 27 ligadas, 2 desligadas |
| Números (esperas, tetos, horas, cursores) | 16 |
| Textos, listas e objetos | 20 |
| Chaves de liga/desliga lidas pelo código e **ausentes** do banco (valem o padrão: ligadas) | 3: `olivia.ficha_de_empresa`, `olivia.filtra_fornecedor`, `olivia.sonda_distante` |
| Chaves de ambiente dos serviços, de liga/desliga | 3 conhecidas: a voz da OlivIA, o porteiro, o termo de reprovação |
| Chaves que o código nomeia / linhas do banco sem nome no código | 56 / 18 |
| Colunas que guardam quem mudou ou o valor anterior | 0 |

Não medido: quais dos 16 números e 20 textos são configuração e quais são estado interno (cursor, marca
de aviso, data do vigia); é passo do plano, e decide o que aparece em "Números e textos". As chaves de
ambiente não foram lidas (a sessão não lê `.env`): a lista de três vem do manual e do código.

## Conformidade com o Manual legal

não se aplica: tela de operação do atendimento, sem regra tributária.

## Conformidade com a casa

- **R2 — conforme.** Trecho lido (`C:\AxiaSecurity\RESPONSABILIDADES.md`, R2): *"Todo dado vivo tem cópia
  verificada, em disco e fora, e a restauração foi ensaiada"*. A tabela de histórico nasce no banco do
  atendimento, que já está nas rotinas de backup do PostgreSQL; nenhum arquivo novo fora do banco.
- **R3 — não se aplica:** nenhum segredo novo; as chaves de ambiente aparecem só como ligada ou desligada,
  lidas do `/saude`, nunca o arquivo.
- **R4, R7, R9 — não se aplicam:** nenhuma porta, serviço, agente ou chamada a modelo novos.
- O `PROJETO.md` do AxiaGestão e o #2415 foram os encostados: a versão do ERP é outro chamado; esta spec
  é o molde.

## Decisão

- **D1. Uma tela nova, "Chaves"**, no menu lateral depois de Custos. Só existe para os logins liberados
  no servidor (uma lista própria, `AXIAATENDE_CHAVES_LOGINS`, no molde da de Custos); para os outros, a
  tela e as rotas não existem.
- **D2. A lista única das chaves mora no código.** Um arquivo com uma ficha por chave: o nome técnico, o
  nome em português, o que faz (uma frase), o grupo, o tipo (liga/desliga, número, texto), o padrão, o
  chamado que a criou, o pré-requisito para ligar (quando há) e o que acontece ao desligar (uma frase,
  usada na confirmação). É a fonte da tela.
- **D3. O conferidor.** Um teste reprova: chave que o código lê e não tem ficha; ficha de chave que
  ninguém lê; linha de liga/desliga no banco sem ficha. É o que impede a tela de ficar desatualizada, e
  o que faz as três chaves "invisíveis" de hoje aparecerem.
- **D4. O que a tela mostra,** como na maquete aprovada
  (`docs\specs\2026-12-06-painel-de-chaves-maquete\chaves.png`):
  - quatro cartões: ligadas, desligadas, mudaram em 7 dias, no servidor (só leitura);
  - filtros na mesma linha: busca pelo nome ou pelo que faz, e botões com contagem (todas, ligadas,
    desligadas, mudaram em 7 dias), com "mostrando X de Y";
  - a tabela agrupada por assunto (OlivIA; Envios e material; Chamados no WhatsApp; Recepção; Campo e
    clientes), com as colunas Chave, O que faz, Estado, Desde, Chamado e o botão;
  - o selo **padrão** na chave que não tem linha no banco e vale o que o código diz;
  - o grupo **No servidor**, só leitura: as chaves de ambiente, com o estado que o `/saude` publica;
  - **Números e textos**, recolhido, só leitura: o valor dos números; dos textos, as primeiras palavras;
  - **Últimas mudanças**: quando, qual chave, de quê para quê, quem e por onde (tela ou script).
- **D5. Ligar e desligar.** Um botão por chave de liga/desliga, com janela de confirmação que diz o que
  muda (a frase da ficha) e que fica registrado. Vale na hora, sem restart. Números e textos não são
  editados nesta tela.
- **D6. A mesma conferência do script.** A chave com pré-requisito é ligada pelo mesmo código que o
  script usa; faltando o pré-requisito, a tela recusa e diz o motivo. Tela e script chamam a mesma
  função: não há dois caminhos para o mesmo efeito.
- **D7. As chaves de emergência ficam fora do botão.** A voz da OlivIA (`OLIVIA_FALA`) e as demais chaves
  de ambiente só mudam no servidor, com arquivo e restart, para não poderem ser religadas por quem está
  do outro lado da rede. A tela mostra o estado e diz "no servidor".
- **D8. O histórico.** Cada mudança grava a chave, o valor anterior, o novo, quem e por onde. Começa a
  valer com a etapa: para trás, a tela mostra só a data de `atualizado_em` e "script". Os scripts passam
  a gravar no mesmo histórico, com "script, no servidor".
- **D9. A chave que nasce sem linha** continua valendo o padrão do código; a primeira mudança pela tela
  cria a linha. A tela nunca apaga linha.
- **D10. Peças e cor.** As peças de botão, ícone e aba do kit da casa já portado para o AxiaAtende
  (#2432), com os tokens `--at-*`. Nenhuma cor nova.

## Lançar manual

não se aplica: a tela não recebe dado de leitor, API nem IA; o que se muda nela é um botão por chave.

## Escopo desta etapa

**Dentro:** D1 a D10: a lista das chaves no código com as fichas de todas as de hoje; o conferidor; a
migração da tabela de histórico (com `_VOLTA`); as rotas de ler, ligar e desligar; a função comum de
gravar, usada pela tela e pelos scripts; a tela; os testes; o manual `docs\manuais\chaves.md` e a linha
no `INDICE.md`.

**Fora:**
- o painel do ERP, do Marketing e do Suporte (#2415 e os chamados de cada um); esta etapa é o molde;
- editar números e textos pela tela;
- mudar as chaves de ambiente pela tela;
- acesso pelo celular (as telas do atendimento só abrem no servidor ou pela VPN);
- reconstruir o histórico de antes da etapa;
- avisar alguém por WhatsApp quando uma chave muda.

## Impacto em produção

- **Serviços:** `axiaatende-backend` (as telas) reinicia e o frontend é rebuildado. O recepcionista
  reinicia só se a função comum de gravar mexer em módulo que ele carrega; nenhuma chave muda de valor
  com a entrega.
- **Dados:** uma migração, a tabela de histórico. Nenhuma linha de `ajustes` muda.
- **Servidor:** uma variável nova no ambiente das telas, com os logins liberados. Sem ela, a tela não
  existe para ninguém.
- **Risco novo:** uma chave do atendimento passa a poder ser virada por um clique de quem está logado e
  liberado. A confirmação, o histórico e a lista de logins são as três travas.

## ROLLBACK_PLAN

1. **Tirar os logins** da variável `AXIAATENDE_CHAVES_LOGINS` e reiniciar o `axiaatende-backend`: a tela
   e as rotas deixam de existir; os scripts continuam.
2. Uma chave virada por engano volta pelo mesmo botão, ou pelo script; o histórico diz o valor anterior.
3. Defeito de código: reverter os commits, rebuildar o frontend e reiniciar.
4. A `_VOLTA` da migração tira a tabela de histórico. As chaves ficam como estiverem.

## Manual de uso

Tela nova: o manual nasce com ela, em `docs\manuais\chaves.md`. O manual da OlivIA (§6, "Como desligar")
passa a dizer que as chaves de liga/desliga também mudam pela tela.

1. **Para que serve.** Ver, numa tela, tudo o que está ligado e desligado no atendimento, para que serve
   cada chave e quem mudou, e ligar ou desligar sem abrir o servidor.
2. **Quem usa e quando.** O dono, no computador: depois de uma entrega, para conferir o que ficou ligado;
   e quando algo der errado, para desligar rápido.
3. **O caminho comum.**
   1. Abra Chaves no menu do AxiaAtende.
   2. Ache a chave pela busca, ou pelo grupo.
   3. Leia o que ela faz e desde quando está assim.
   4. Toque em Desligar (ou Ligar), leia o que muda e confirme.
   5. Confira a linha em Últimas mudanças.
4. **O que significa cada sinal.**
   - **ligada / desligada:** o que vale agora, no próximo atendimento.
   - **padrão:** a chave nunca foi mudada; vale o que o sistema traz de fábrica.
   - **Desde, só com a data e "script":** a mudança é de antes desta tela; não se sabe quem fez.
   - **Desde, com hora e nome:** mudada pela tela, por aquela pessoa.
   - **"no servidor":** não muda por aqui; é chave de emergência, por arquivo e restart.
   - **Botão recusou com um motivo:** falta o pré-requisito (por exemplo, a porta do ERP fora do ar).
   - **Chave que não aparece:** não é do atendimento, ou é número ou texto (abra "Números e textos").
5. **O que a tela NÃO faz.** Não muda número nem texto. Não liga nem desliga a voz da OlivIA. Não reinicia
   serviço. Não mostra as chaves do ERP, do Marketing nem do Suporte. Não diz quem mudou antes de ela
   existir. Não abre no celular.

## Próximo passo

`/writing-plans`, em sessão própria; a execução em outra.
