-- #2169 / #2264 -- a VOLTA da 085. ANTES: a chave desligada (scripts/olivia.py desligar-textos-do-envio), o codigo
-- revertido e os dois processos reiniciados. RECUSA com a chave ligada. Os textos guardados por envio somem; a
-- OlivIA volta aos dois arquivos de docs/olivia/.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

DO $$
BEGIN
    IF (SELECT valor FROM atendimento.ajustes WHERE chave = 'olivia.textos_do_envio') = 'true'::jsonb THEN
        RAISE EXCEPTION 'VOLTA da 085: a chave olivia.textos_do_envio esta ligada; desligue-a antes.';
    END IF;
END $$;

DROP TABLE atendimento.parceria_versoes;
DROP TABLE atendimento.ondas_previstas_clientes;
DROP TABLE atendimento.ondas_previstas;
ALTER TABLE atendimento.envios DROP COLUMN parceria_texto;
ALTER TABLE atendimento.envios DROP COLUMN boletim_texto;
DELETE FROM atendimento.ajustes WHERE chave = 'olivia.textos_do_envio';
DELETE FROM casa.mudancas WHERE nome = '085_textos_do_envio.sql';
