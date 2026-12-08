# Plano — O responsável do envio segue o ERP, sozinho (o caminho B do #1285)

**Data:** 2026-12-08
**Chamado:** #1288
**Spec de origem:** `docs/specs/2026-11-09-o-responsavel-que-muda-no-erp.md` (Decisão, caminho B, com condição)
**Status:** APROVADO (dono, 08/12/2026: "vamos fazer, fica pronto antes de vermos novo erro")
**Executável pelo agente:** não -- executado em sessão, com o dono no teclado (08/12/2026), e a chave que liga o comportamento é dele, pela tela.

A condição da spec (segunda saída de representante até 09/05/2027) **não aconteceu**: o dono decidiu fazer
antes. Medido em 07/12/2026 (banco do AxiaAtende, leitura): nas 240 linhas de envio dos últimos 30 dias,
nenhuma diverge do responsável de hoje.

**O que mudou em relação ao caminho B da spec, e por quê.** A spec previa um laço de relógio próprio, uma rota
nova no ERP e a regra do dono fora do Marketing. Nada disso é preciso desde o #2133: a agenda que as telas leem
do ERP (ao subir e às 06:00) já traz quem cuida de cada cadastro, e bate com o que o Marketing grava (zero
divergência na medição). O caminho B virou um passo depois dessa leitura.

## Passos (registro do que foi feito, commit a167ec3)

1. `backend/responsavel_do_dia.py`: o miolo do script do #1285 (o recorte, `planejar`, `gravar` com o "antes",
   `desfazer`) passa a morar no backend; o script importa de lá e continua valendo. — verificação: os testes do
   #1285 passam sem mudar. — reversão: reverter o commit.
2. `da_agenda` e `seguir`: os responsáveis de hoje pela agenda; a rodada com as travas (só o WhatsApp decide; a
   linha `sem_responsavel` não é religada; teto de 40 linhas; o "antes" em arquivo na pasta de logs das telas;
   aviso ao dono quando troca e quando bate no teto). — verificação: `tests/test_1288_responsavel_segue_erp.py`,
   oito casos. — reversão: reverter o commit.
3. `backend/main.py`: `seguir` roda logo depois de a agenda ser lida com sucesso; nunca derruba a leitura.
4. A chave `envio.responsavel_segue_erp`, **ausente = desligada**, com a ficha em `backend/chaves.py` (grupo
   Envios e material): liga e desliga pela tela Chaves. — verificação: o conferidor de chaves passa; o teste
   que conta as chaves passa a 34.
5. Manual `docs/manuais/envios.md`, §4c e "O que NÃO faz". O índice não muda (a tela e a rota são as mesmas).
6. Restart do `axiaatende-backend` pela Porta-Ação (08/12, 09:22, health 200). Sem migração.

## O que só você pode fazer

Ligar a chave **"O responsável do envio segue o ERP"** na tela Chaves, quando quiser. Desligada, nada muda.

```pos-entrega
reiniciar=axiaatende-backend
dono=ligar a chave na tela Chaves, quando quiser
```

## Riscos de execução identificados

- **Agenda errada num dia:** o teto de 40 linhas segura a gravação e avisa o dono.
- **O aviso ao dono usa o modelo do resumo da OlivIA** (`olivia_resumo`): fora da janela de 24 h dele, o texto
  chega dentro desse modelo. Não há modelo próprio para este aviso.
- **A primeira troca de verdade ainda não aconteceu:** hoje não há divergência, então o caminho só foi provado
  em teste. A primeira vez que ele gravar em produção vale conferir o aviso e o arquivo do "antes".

## Linha de abertura da sessão de execução

Não há sessão de execução: o plano foi executado na sessão em que foi escrito. Para a sessão que for conferir
a primeira troca real: leia `C:\AxiaAtende\CLAUDE.md`, este arquivo e `docs/manuais/envios.md` §4c; chamado
#1288; o "antes" fica na pasta de logs do serviço das telas (`responsavel-antes-AAAAMMDD-HHMMSS.csv`) e desfaz
com `scripts\reatribuir_responsavel.py --desfazer <arquivo> --gravar`.
