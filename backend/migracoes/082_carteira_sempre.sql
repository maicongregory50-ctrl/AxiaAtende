-- #2129 (01/12/2026) -- o cliente do cadastro fala sempre com a OlivIA. Spec e plano:
-- docs/specs/2026-12-01-o-cliente-do-cadastro-fala-sempre-com-a-olivia*.md (D1 a D12).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

-- A conversa da carteira passa a nascer tambem para quem NAO veio pelo boletim (origem 'cadastro'): sem linha
-- de envio, com o cadastro e quem cuida dele gravados na propria linha de interesse. Escritores: os de sempre
-- (interesse.abrir, anotar, mandar). `numero` e o WhatsApp de quem conversou (a conversa "velha" se acha por ele).
ALTER TABLE atendimento.interesses ALTER COLUMN destinatario_id DROP NOT NULL;
ALTER TABLE atendimento.interesses ADD COLUMN erp_codigo integer;
ALTER TABLE atendimento.interesses ADD COLUMN cliente_nome text NOT NULL DEFAULT '';
ALTER TABLE atendimento.interesses ADD COLUMN numero text NOT NULL DEFAULT '';
ALTER TABLE atendimento.interesses ADD COLUMN responsavel_nome text NOT NULL DEFAULT '';
ALTER TABLE atendimento.interesses ADD COLUMN responsavel_whatsapp text NOT NULL DEFAULT '';
ALTER TABLE atendimento.interesses ADD COLUMN origem text NOT NULL DEFAULT 'boletim'
    CONSTRAINT interesses_origem CHECK (origem IN ('boletim', 'cadastro'));
ALTER TABLE atendimento.interesses ADD CONSTRAINT interesses_boletim_tem_envio
    CHECK (origem <> 'boletim' OR destinatario_id IS NOT NULL);
CREATE INDEX interesses_numero ON atendimento.interesses (numero) WHERE origem = 'cadastro';

-- D7/D12: quem cuida de cada cadastro, quando o ERP passar a mandar (#2133). Vazio ate la. Escritor: agenda.atualizar.
ALTER TABLE atendimento.agenda ADD COLUMN responsavel_nome text NOT NULL DEFAULT '';
ALTER TABLE atendimento.agenda ADD COLUMN responsavel_whatsapp text NOT NULL DEFAULT '';
ALTER TABLE atendimento.agenda ADD COLUMN responsavel_canal text NOT NULL DEFAULT '';

-- D10: a chave. NASCE DESLIGADA; liga e desliga por scripts/olivia.py ligar-carteira-sempre | desligar-carteira-sempre,
-- sem restart, e so o dono liga. So vale com olivia.atende_carteira ligada e o texto da parceria aprovado.
INSERT INTO atendimento.ajustes (chave, valor) VALUES ('olivia.carteira_sempre', 'false'::jsonb)
ON CONFLICT DO NOTHING;

-- Conferencia dentro da transacao
DO $$
BEGIN
    IF (SELECT count(*) FROM information_schema.columns WHERE table_schema = 'atendimento'
           AND table_name = 'interesses' AND column_name IN ('erp_codigo', 'cliente_nome', 'numero',
               'responsavel_nome', 'responsavel_whatsapp', 'origem')) <> 6 THEN
        RAISE EXCEPTION '082: as colunas novas de atendimento.interesses nao nasceram.';
    END IF;
    IF (SELECT count(*) FROM information_schema.columns WHERE table_schema = 'atendimento'
           AND table_name = 'agenda' AND column_name IN ('responsavel_nome', 'responsavel_whatsapp',
               'responsavel_canal')) <> 3 THEN
        RAISE EXCEPTION '082: as colunas novas de atendimento.agenda nao nasceram.';
    END IF;
    IF (SELECT valor FROM atendimento.ajustes WHERE chave = 'olivia.carteira_sempre') IS DISTINCT FROM 'false'::jsonb THEN
        RAISE EXCEPTION '082: a chave olivia.carteira_sempre nao nasceu desligada.';
    END IF;
END $$;
