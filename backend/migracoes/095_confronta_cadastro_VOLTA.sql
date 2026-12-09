-- #2543 -- a VOLTA da 095. ANTES: a chave olivia.confronta_cadastro desligada (ou ausente) e o codigo da etapa
-- revertido, com os dois servicos reiniciados. O que se perde: o ponto de partida e o nome dito das conversas.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

ALTER TABLE atendimento.conversas DROP COLUMN nome_dito;
ALTER TABLE atendimento.conversas DROP COLUMN finalidade_reconhecida;
DELETE FROM casa.mudancas WHERE nome = '095_confronta_cadastro.sql';
