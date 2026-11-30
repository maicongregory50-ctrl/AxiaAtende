-- #1952 -- a VOLTA da 079: sai a tabela do transito e a chave. ANTES: o codigo revertido e os dois processos
-- reiniciados. O que ja foi ao ERP fica la (axia.boletos_recebidos tem volta propria). As copias que ainda
-- estiverem em <envios_pasta>\boletos_transito ficam no disco: apaga-las e decisao de quem desfaz.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

DROP TABLE atendimento.boletos_transito;
DELETE FROM atendimento.ajustes WHERE chave = 'boletos.receber';
DELETE FROM casa.mudancas WHERE nome = '079_boletos_recebidos.sql';
