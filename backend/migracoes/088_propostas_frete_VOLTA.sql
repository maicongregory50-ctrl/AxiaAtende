-- #2128 etapa 2 -- a VOLTA da 088. ANTES: scripts/olivia.py desligar-proposta-frete, o codigo revertido e os dois
-- processos reiniciados. As propostas saem com a tabela (ficam no backup da vespera); as fichas ja mandadas
-- continuam no WhatsApp do Benedito.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

DROP TABLE atendimento.propostas_frete;
ALTER TABLE atendimento.fretes_liberados DROP COLUMN entregas, DROP COLUMN bags, DROP COLUMN paletes,
    DROP COLUMN granel, DROP COLUMN caminhao;
DELETE FROM atendimento.ajustes WHERE chave = 'olivia.proposta_frete';
DELETE FROM casa.mudancas WHERE nome = '088_propostas_frete.sql';
