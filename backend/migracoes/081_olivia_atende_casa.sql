-- #2052: a OlivIA conversa com quem e da casa, e o arquivo de interno e identificado por codigo antes (D10, D11).
-- O transito do #1952 passa a levar tambem o PDF de quem e da casa: `da_casa` e o nome de quem encaminhou (NULL =
-- de fora; os tetos de quantidade valem so para quem e de fora) e `tipo` e o identificador que o reconheceu
-- (nesta etapa, so `boleto`; folha, guia e rescisao entram em etapa propria).
-- Spec: C:\AxiaAtende\docs\specs\2026-11-30-olivia-conversa-com-quem-e-da-casa.md.
--
-- A CHAVE `olivia.atende_casa` NAO NASCE AQUI: ausente vale desligada, e com ela desligada nenhuma mensagem de
-- interno muda de caminho. Liga-se com `python scripts\olivia.py ligar-casa` (so o dono).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

ALTER TABLE atendimento.boletos_transito ADD COLUMN tipo text NOT NULL DEFAULT 'boleto' CHECK (tipo IN ('boleto'));
ALTER TABLE atendimento.boletos_transito ADD COLUMN da_casa text;

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema = 'atendimento'
                      AND table_name = 'boletos_transito' AND column_name = 'da_casa') THEN
        RAISE EXCEPTION '081: a coluna da_casa nao nasceu.';
    END IF;
    IF EXISTS (SELECT 1 FROM atendimento.ajustes WHERE chave = 'olivia.atende_casa') THEN
        RAISE EXCEPTION '081: a chave olivia.atende_casa nao deve nascer aqui (ausente = desligada).';
    END IF;
END $$;
