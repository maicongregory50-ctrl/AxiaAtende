-- #2147 -- a VOLTA da 083. ANTES: a chave desligada (scripts/olivia.py desligar-relatorio), o codigo revertido, os
-- dois processos reiniciados e os arquivos de envios_pasta\relatorios apagados (tem valores de cliente). Os
-- pedidos saem com a tabela (ficam no backup da vespera); o PDF que o cliente ja recebeu nao se desfaz.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

DROP TABLE atendimento.relatorios_pedidos;
ALTER TABLE atendimento.interesses DROP COLUMN relatorio;
DELETE FROM atendimento.ajustes WHERE chave = 'olivia.envia_relatorio';
DELETE FROM casa.mudancas WHERE nome = '083_relatorio_de_produtos.sql';
