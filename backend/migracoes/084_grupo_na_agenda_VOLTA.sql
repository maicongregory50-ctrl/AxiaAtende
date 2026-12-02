-- #2163 -- a VOLTA da 084. ANTES: a chave desligada (scripts/olivia.py desligar-grupo), o codigo revertido e os
-- dois processos reiniciados. O pedido em `fora_do_cadastro` vira `falhou` (o estado sai do CHECK); a agenda e
-- relida do ERP todo dia, entao as colunas nao levam dado proprio.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

UPDATE atendimento.relatorios_pedidos SET estado = 'falhou' WHERE estado = 'fora_do_cadastro';
ALTER TABLE atendimento.relatorios_pedidos DROP CONSTRAINT relatorios_pedidos_estado;
ALTER TABLE atendimento.relatorios_pedidos ADD CONSTRAINT relatorios_pedidos_estado
    CHECK (estado IN ('pedido', 'pronto', 'enviado', 'sem_compra', 'falhou', 'expirou'));
ALTER TABLE atendimento.agenda DROP COLUMN grupo, DROP COLUMN grupo_nome, DROP COLUMN grupo_unidades,
    DROP COLUMN ativo;
DELETE FROM atendimento.ajustes WHERE chave = 'olivia.reconhece_grupo';
DELETE FROM casa.mudancas WHERE nome = '084_grupo_na_agenda.sql';
