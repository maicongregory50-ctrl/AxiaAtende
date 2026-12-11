-- #2600 (10/12/2026) -- o lote do dia dos envios a clientes sobe de 20 para 50 (dono: a nota do numero esta boa
-- e os envios sao so a cliente de carteira). O mesmo numero esta em backend/envio.py (LOTE_DO_DIA).
-- Muda a regra da coluna, o padrao, e os envios que ainda estao na fila (ativo ou parado pela nota) com 20.
-- Os concluidos ficam como estao. Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

ALTER TABLE atendimento.envios DROP CONSTRAINT envios_lote;
ALTER TABLE atendimento.envios ADD CONSTRAINT envios_lote CHECK (lote_tamanho BETWEEN 1 AND 50);
ALTER TABLE atendimento.envios ALTER COLUMN lote_tamanho SET DEFAULT 50;
UPDATE atendimento.envios SET lote_tamanho = 50
 WHERE situacao IN ('ativo', 'parado_nota') AND lote_tamanho = 20;
