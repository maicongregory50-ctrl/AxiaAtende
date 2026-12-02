# Plano — Tela de Envios: uma fila só, com filtros de pesquisa, e três guias

**Data:** 2026-12-02
**Chamado:** #2279
**Spec de origem:** docs/specs/2026-12-02-tela-de-envios-uma-fila-so-com-filtros.md
**Status:** APROVADO
**Executável pelo agente:** não — melhoria com tela nova; execução em sessão própria (a spec diz "a execução em outra").

A spec tem `Os fios que encostam` e `O universo medido`; cada fio é passo abaixo ou está em Riscos.
Manual legal: não se aplica (a spec diz por quê). Conformidade com a casa: nenhuma linha "muda" (a faixa
não vai a modelo; o campo no ERP é chamado próprio).

## Três pontos que a spec não fixou, e como o plano os resolve (veja antes de aprovar)

1. **A chave da campanha no filtro e no Suspender é o rótulo curto da D4.** "PROVA · CAM-0009" é uma
   campanha à parte da CAM-0009 (suspender a prova não toca a de verdade). **Todas as avulsas ficam juntas
   em "avulsa"**: "Suspender a avulsa" para todas as avulsas não terminadas. Textos sem código: os 24
   primeiros caracteres, cada um a sua.
2. **"Quando" das linhas que não saíram** (sem aceite, sem responsável…) e do "na fila": a hora da
   aprovação da rajada. "Não entregue": a hora do convite, se houver; senão, a da aprovação.
3. **"Responsável sem WhatsApp"** não existe como valor gravado (o CHECK da 034 tem `sem_whatsapp`,
   `sem_responsavel`, `sem_aceite`, `recusou_antes`, `ja_recebeu`, `teto_do_mes`, `falhou`,
   `nao_e_whatsapp`, `aguardando`, `convidado`). A tela traduz só os valores que existem; a execução lê
   `backend/envio.py` para dizer se `sem_whatsapp` é do cliente ou do responsável e dá o rótulo certo.

## Passos

1. **A migração 086** — `backend/migracoes/086_faixa_na_agenda.sql` e `_VOLTA.sql`: `ALTER TABLE
   atendimento.agenda ADD COLUMN faixa text NOT NULL DEFAULT ''`; a VOLTA tira a coluna. Conferir antes
   que nenhuma sessão paralela já tomou o 086 (`git log`/`ls backend/migracoes`). — verificação:
   `tests/test_migracoes.py` verde num banco de teste próprio (`AXIAATENDE_BANCO_TESTE=axiaatende_teste_2279`).
   — reversão: a `_VOLTA`.

2. **A agenda grava a faixa** (D10) — `backend/agenda.py` (`atualizar`): mais uma coluna no INSERT, com
   `_faixa(l)` aceitando só `A+`, `A`, `A−`/`A-` (normaliza para `A−`) e `Recuperar`; fora disso ou sem o
   campo, vazio. Nada em `interesse`/`olivia`/fatos muda (a faixa não vai à OlivIA). — verificação:
   `tests/test_agenda.py` com e sem o campo e com valor estranho. — reversão: o commit.

3. **O cálculo da linha, num módulo puro** (D4, D5, D6) — novo `backend/fila_envios.py`:
   `campanha_curta(texto) -> (chave, rotulo)` (regex `CAM-\d+`; prefixo "PROVA"; prefixo "avulsa:");
   `situacao(d, envio) -> (codigo, rotulo, quando)` na ordem: resposta `nao_quero` → não quer receber;
   resposta `quero|saber|texto|falar` → voltou; `convidado` → lido/entregue/enviado pelo último carimbo;
   `falhou` → não entregue; `nao_e_whatsapp` → número não é WhatsApp; `aguardando` → na fila, com
   "· suspensa"/"· parada pela nota" pela situação da rajada; os demais → não saiu, com o motivo.
   — verificação: `tests/test_2279_fila_envios.py`, um caso por ramo, e as 11 campanhas reais medidas
   (CAM-000N, PROVA - CAM-000N, avulsa:) como entrada. — reversão: o commit.

4. **A rota da fila** (D2, D3, D10, D11, D12) — `backend/rotas_telas.py`: `GET /envios/fila`, declarada
   **antes** de `GET /envios/{envio_id}`; uma consulta: destinatários das rajadas com `aprovado_em` nos
   últimos 180 dias, join na rajada, faixa por `codigo` e comprador por `(numero = whatsapp, codigo =
   erp_codigo)` na agenda (`contato_nome`, vazio se não houver). Devolve as linhas já com campanha
   (chave, rótulo, nome inteiro, tipo, peça), cliente, código, faixa, comprador, cidade/UF, responsável,
   situação (código e rótulo), quando, se foi convidado (para o custo), e o `PRECO_CONVITE`. A rota
   `GET /envios` continua servindo Equipes e Chamados e o estado do Segurar tudo; `GET /envios/{id}`
   fica (não quebra nada; sai quando a tela antiga sair de vez). — verificação: teste em
   `tests/test_telas.py` com duas rajadas da mesma campanha, uma linha de cada situação, faixa e
   comprador presentes e ausentes, e uma rajada de 181 dias que não aparece. — reversão: o commit.

5. **Suspender e religar por campanha** (D9) — `backend/segurar.py`: `suspender_campanha(con, chave,
   por, agora)` e `religar_campanha(...)`, reusando o mesmo UPDATE de hoje sobre as rajadas cujo
   `campanha_curta` dá a chave (ativas e paradas → suspenso; suspensas e paradas → ativo; o religar
   recusa com o Segurar tudo ligado, como o de uma rajada). Rotas `POST /envios/campanha/suspender` e
   `/religar` com `{"campanha": chave}`; devolvem quantas rajadas mudaram; nenhuma → 422. As rotas por
   rajada ficam. — verificação: teste do laço (rajada suspensa por campanha não manda convite), do
   Segurar tudo (soltar não religa o que a campanha suspendeu, `suspenso_por` = login) e do religar
   recusado com o Segurar ligado; `tests/test_1169_segurar_envio.py` verde. — reversão: o commit.

6. **A tela** (D1, D3, D4, D7, D8, D9) — `frontend/src/Envios.jsx` (reescrito; extrair a guia Clientes
   num arquivo próprio se passar de ~300 linhas): três guias, a aberta lembrada em `localStorage`;
   Equipes e Chamados com as tabelas de hoje sem mudar coluna; Clientes com os filtros no padrão da casa
   (MultiSelect compacto, filtro nunca ocupa linha inteira), contagem ao lado de cada opção, busca em
   cliente/código/comprador, ordenação por título, cartões do filtrado (enviados, entregues, lidos,
   voltaram, não querem receber, não entregues, na fila, custo), título da campanha com nome, tipo e peça,
   e o botão "Suspender a X"/"Religar a X" só com uma campanha no filtro e rajada não terminada nela.
   Segurar tudo fica como está. — verificação: `vite build` num outdir de rascunho (não derruba a tela no
   ar), depois o build real; a tela aberta pelo navegador contra o banco de produção, conferindo os
   números da spec (449 linhas antes do corte de 180 dias, 11 campanhas, 39 voltou). — reversão: o commit
   e rebuild.

7. **A bateria** — os testes do que mudou sempre; a inteira em segundo plano, no banco próprio. —
   verificação: verde, ou a falha alheia conferida em `reference_achados_sem_chamado`. — reversão: nada.

8. **O manual** — `docs/manuais/envios.md`: as cinco partes da seção "Manual de uso" da spec, e caçar o
   que ficou falso: a caixa de escolha do envio, o quadro com Suspender/Religar, as colunas Enviado,
   Entregue, Lido, Resposta e Imagens, os avisos e chamados "no pé da página" (viram guias Equipes e
   Chamados; as seções 4.1 e 4.2 ficam, com a frase de onde ficam corrigida), e conferir as seções 4b,
   4c e 4d contra a tela nova. O `docs/manuais/INDICE.md` do AxiaAtende tem formato próprio (arquivo |
   descrição): a linha existe; corrigir "suspender e religar um envio" para "por campanha" e
   acrescentar "uma fila só, com filtros". — verificação: alguém de fora faz o caminho comum (CAM-0008,
   A−, na fila) lendo só o manual. — reversão: o commit.

9. **Commit, push e restart** — commit `[axiaatende] #2279` listando os arquivos, push; build do
   frontend; reiniciar `axiaatende-backend` pela Porta-Ação (a 086 entra ao subir; o recepcionista não
   muda e não reinicia). — verificação: `/saude` das telas com `086_faixa_na_agenda.sql`; a tela abre nas
   três guias; a leitura da agenda seguinte grava sem erro (`agenda_leitura.erro` vazio). — reversão: a
   do ROLLBACK_PLAN.

10. **A entrega** — `entregar 2279 --devolucao`, para o dono: o que mudou, o manual, e o pré-requisito:
    **a faixa só aparece depois do chamado do AxiaGestão que manda o campo na agenda**; até lá a coluna
    e o filtro ficam vazios. Abrir esse chamado (AxiaGestão: `faixa` na `GET /atendimento/agenda`) e o
    do AxiaMarketing (não mandar ao envio quem não tem aceite, D13) se ainda não existirem. —
    verificação: o dono filtra a CAM-0008 lendo só a devolução. — reversão: reabrir.

## O que só você pode fazer

Nada de mão: a migração entra ao subir e o restart é pela Porta-Ação. O que depende de você é **aprovar
os dois chamados irmãos** (faixa no ERP e aceite no Marketing) e, depois da entrega, o Fechar.

## Riscos de execução identificados

- **Passo 9 interrompido entre o build e o restart:** a tela nova chama `/envios/fila`, que o backend
  velho não tem → a guia Clientes mostra erro; Equipes e Chamados seguem. Não ficar parado ali: buildar
  e reiniciar em seguida.
- **Suspender por campanha no meio de um lote:** o UPDATE é um só, numa transação; o laço lê a
  situação a cada minuto e o convite já enviado não volta. Mesmo estado do suspender de hoje.
- **Segurar tudo ligado durante "Religar a X":** recusado com a mesma frase de hoje; nada muda.
- **"Suspender a avulsa"** pega todas as avulsas não terminadas (ponto 1 acima). Hoje são 3.
- **Faixa sem o ERP:** coluna vazia; não quebra nada (D10).
- **Tempo da rota:** ~450 linhas hoje, ~1.500 em seis meses; consulta única com join na agenda por
  chave primária. Não medido com volume maior; paginação está fora (D12).
- **Rota `/envios/fila` × `/envios/{envio_id}`:** se declarada depois, o FastAPI tenta converter "fila"
  em int e devolve 422; o teste do passo 4 pega.

## Linha de abertura da sessão de execução

Leia `C:\AxiaAtende\CLAUDE.md` e `C:\SuporteAxia\docs\PADRAO-TRABALHO.md`; execute o plano aprovado
`C:\AxiaAtende\docs\specs\2026-12-02-tela-de-envios-uma-fila-so-com-filtros-plano.md` (a spec está ao
lado) — faixa: aplicação de plano aprovado. Chamado #2279; todo commit cita `#2279`, e o primeiro ato é
`tratar 2279 --status em_andamento` pela skill `/demanda`. Não se reabrem D1 a D13 nem os três pontos
do topo do plano (chave da campanha pelo rótulo curto, avulsas juntas; Quando das linhas que não saíram;
rótulo só dos valores gravados). O que vai para a tela durante a execução está no `PADRAO-TRABALHO.md`
§1: decisão do dono, incidente que merece chamado próprio, e passo que depende da mão dele. Conserto de
caminho feito dentro do planejado não se narra. Parar no passo 10, com a devolução feita.
