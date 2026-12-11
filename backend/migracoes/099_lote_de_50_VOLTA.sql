-- #2600 -- a VOLTA da 099. ANTES: backend/envio.py com LOTE_DO_DIA = 20 e rotas_pedido.py com o padrao 20, e os
-- dois servicos reiniciados. O que se perde: nada; os envios com mais de 20 voltam a 20 por dia.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

UPDATE atendimento.envios SET lote_tamanho = 20 WHERE lote_tamanho > 20;
ALTER TABLE atendimento.envios ALTER COLUMN lote_tamanho SET DEFAULT 20;
ALTER TABLE atendimento.envios DROP CONSTRAINT envios_lote;
ALTER TABLE atendimento.envios ADD CONSTRAINT envios_lote CHECK (lote_tamanho BETWEEN 1 AND 20);
DELETE FROM casa.mudancas WHERE nome = '099_lote_de_50.sql';
