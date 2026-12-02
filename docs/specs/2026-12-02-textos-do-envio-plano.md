# Plano — A OlivIA lê o boletim e a parceria do envio (metade do AxiaAtende do #2169)
**Data:** 2026-12-02
**Chamado:** #2264 (par do #2169, AxiaMarketing)
**Spec de origem:** C:\AxiaMarketing\docs\specs\2026-12-02-texto-do-boletim-chega-a-olivia.md
**Status:** APROVADO
**Executável pelo agente:** não -- executado na sessão do #2169, com o dono, em 02/12/2026

## Passos

O plano é o do #2169 (`C:\AxiaMarketing\docs\specs\2026-12-02-texto-do-boletim-chega-a-olivia-plano.md`),
passos 3 a 6 e 16 a 19, que cabem a este projeto:

3. Migração 085 (`backend/migracoes/085_textos_do_envio.sql` + `_VOLTA`): textos por envio, ondas previstas
   e clientes, versões da parceria, chave `olivia.textos_do_envio` desligada.
4. A porta (`backend/rotas_pedido.py`, `backend/envio.py`, `backend/textos_do_envio.py`): o pedido com
   `boletim_texto` e `parceria_texto`; `POST /pedido/onda`, `/pedido/onda/retirar`, `/pedido/parceria`;
   `GET /pedido/onda/{ref}`.
5. A OlivIA (`backend/interesse.py`, `backend/olivia.py`, `scripts/olivia.py`, `backend/recepcionista.py`):
   casos A, B e C; o toque sem parceria não repete o bloco; `ligar/desligar-textos-do-envio` e `fatos`.
6. Bateria (`tests/test_2169_textos_do_envio.py` e as da carteira).
16. Manual `docs/manuais/olivia.md` (8a-2 e §6), `INDICE.md`, `PROJETO.md`, cabeçalho de `docs/olivia/*.md`.
17. Restart pela Porta-Ação (`axiaatende-backend`, `axiaatende-recepcionista`).
19. Prova com `fatos` (A e C) e a chave ligada pelo dono.

Feito em 02/12/2026: commit b54d2db; restart às 15:09; chave ligada às 15:15.
