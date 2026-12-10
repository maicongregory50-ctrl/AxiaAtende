-- #2594 -- a VOLTA da 098. ANTES: a chave olivia.atende_cooperante desligada, o codigo revertido e os dois processos
-- reiniciados. As fichas de cooperante ja entregues ficam em atendimento.leads (marca "cooperante" em finalidade).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

DROP TABLE atendimento.anuncios;
ALTER TABLE atendimento.conversas DROP COLUMN cooperante;
DELETE FROM atendimento.ajustes
 WHERE chave IN ('olivia.atende_cooperante', 'olivia.cooperante_destino');
DELETE FROM casa.mudancas WHERE nome = '098_cooperante.sql';
