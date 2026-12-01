-- #2129 -- a VOLTA da 082. ANTES: a chave desligada (scripts/olivia.py desligar-carteira-sempre), o codigo revertido
-- e os dois processos reiniciados. RECUSA se houver interesse sem linha de envio (as conversas do cadastro): elas
-- nao cabem no formato antigo -- apague-as antes, de proposito (as fichas ja mandadas ficam no WhatsApp de quem
-- recebeu). O responsavel que a agenda trouxe some com as colunas e volta na proxima leitura depois da ida.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM atendimento.interesses WHERE destinatario_id IS NULL) THEN
        RAISE EXCEPTION 'VOLTA da 082: ha interesses sem linha de envio (conversas do cadastro); apague-os antes.';
    END IF;
END $$;

DROP INDEX atendimento.interesses_numero;
ALTER TABLE atendimento.interesses DROP CONSTRAINT interesses_boletim_tem_envio;
ALTER TABLE atendimento.interesses DROP COLUMN origem;
ALTER TABLE atendimento.interesses DROP COLUMN responsavel_whatsapp;
ALTER TABLE atendimento.interesses DROP COLUMN responsavel_nome;
ALTER TABLE atendimento.interesses DROP COLUMN numero;
ALTER TABLE atendimento.interesses DROP COLUMN cliente_nome;
ALTER TABLE atendimento.interesses DROP COLUMN erp_codigo;
ALTER TABLE atendimento.interesses ALTER COLUMN destinatario_id SET NOT NULL;
ALTER TABLE atendimento.agenda DROP COLUMN responsavel_canal;
ALTER TABLE atendimento.agenda DROP COLUMN responsavel_whatsapp;
ALTER TABLE atendimento.agenda DROP COLUMN responsavel_nome;
DELETE FROM atendimento.ajustes WHERE chave = 'olivia.carteira_sempre';
DELETE FROM casa.mudancas WHERE nome = '082_carteira_sempre.sql';
