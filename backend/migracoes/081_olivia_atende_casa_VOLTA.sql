-- #2052 -- a VOLTA da 081. ANTES: o codigo revertido e os dois processos reiniciados. As linhas da casa que ja
-- estao no transito ficam (perdem so a marca). Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

ALTER TABLE atendimento.boletos_transito DROP COLUMN da_casa;
ALTER TABLE atendimento.boletos_transito DROP COLUMN tipo;
DELETE FROM atendimento.ajustes WHERE chave = 'olivia.atende_casa';
DELETE FROM casa.mudancas WHERE nome = '081_olivia_atende_casa.sql';
