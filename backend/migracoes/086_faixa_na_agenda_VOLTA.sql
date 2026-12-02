-- #2279 -- a VOLTA da 086. ANTES: o codigo revertido e as telas reiniciadas. A agenda e relida do ERP todo dia,
-- entao a coluna nao leva dado proprio.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

ALTER TABLE atendimento.agenda DROP COLUMN faixa;
DELETE FROM casa.mudancas WHERE nome = '086_faixa_na_agenda.sql';
