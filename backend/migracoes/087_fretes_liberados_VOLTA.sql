-- #2128 -- a VOLTA da 087. ANTES: a chave desligada (scripts/olivia.py desligar-fretes), o codigo revertido e os
-- dois processos reiniciados. A copia e so copia: o que vale esta no ERP.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

DROP TABLE atendimento.fretes_liberados;
DELETE FROM atendimento.ajustes WHERE chave IN ('olivia.ve_fretes', 'fretes.copiado_em');
DELETE FROM casa.mudancas WHERE nome = '087_fretes_liberados.sql';
