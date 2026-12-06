-- #2436 -- a VOLTA da 089. ANTES: o codigo revertido (backend/chaves.py e quem o chama) e o axiaatende-backend
-- reiniciado. O historico sai com a tabela (fica no backup da vespera); as chaves ficam como estiverem.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

DROP TABLE atendimento.chaves_mudancas;
DELETE FROM casa.mudancas WHERE nome = '089_chaves_mudancas.sql';
