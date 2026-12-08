-- #2520 -- a VOLTA da 093. ANTES: o codigo revertido e as telas reiniciadas.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

ALTER TABLE atendimento.fretes_andamento DROP COLUMN entregas;
DELETE FROM casa.mudancas WHERE nome = '093_fretes_andamento_entregas.sql';
