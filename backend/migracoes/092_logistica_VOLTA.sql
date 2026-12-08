-- #2520 -- a VOLTA da 092. ANTES: as chaves olivia.atende_logistica e olivia.logistica_passa_contato desligadas, o
-- codigo revertido e os dois processos reiniciados. As fichas de logistica ja entregues se perdem aqui (as mensagens
-- a quem cuida de fretes ficam no WhatsApp dele).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

DROP TABLE atendimento.fichas_logistica;
DROP TABLE atendimento.fretes_andamento;
ALTER TABLE atendimento.agenda DROP COLUMN finalidades;
ALTER TABLE atendimento.conversas DROP COLUMN logistica;
DELETE FROM atendimento.ajustes
 WHERE chave IN ('olivia.atende_logistica', 'olivia.logistica_passa_contato', 'fretes_andamento.copiado_em');
DELETE FROM casa.mudancas WHERE nome = '092_logistica.sql';
