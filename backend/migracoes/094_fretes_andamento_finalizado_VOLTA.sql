-- #2520 -- a VOLTA da 094. ANTES: o codigo revertido e as telas reiniciadas (a copia e refeita a cada minuto).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

DELETE FROM atendimento.fretes_andamento WHERE situacao = 'finalizado';
ALTER TABLE atendimento.fretes_andamento DROP COLUMN finalizado_em;
ALTER TABLE atendimento.fretes_andamento DROP CONSTRAINT fretes_andamento_situacao_check;
ALTER TABLE atendimento.fretes_andamento ADD CONSTRAINT fretes_andamento_situacao_check
    CHECK (situacao IN ('contratado', 'em_rota'));
DELETE FROM casa.mudancas WHERE nome = '094_fretes_andamento_finalizado.sql';
