-- #2169 / #2264 (02/12/2026) -- o texto do boletim e o da parceria chegam a OlivIA pelo pedido do Marketing,
-- congelados na aprovacao da Agenda. Spec e plano (desenho unico, no AxiaMarketing):
-- C:\AxiaMarketing\docs\specs\2026-12-02-texto-do-boletim-chega-a-olivia*.md (D1 a D6, passo 3).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

-- Caso A: o que a peca daquele envio diz (as paginas) e a parceria daquela onda. Escritores: envio.receber_pedido
-- (o disparo), rotas_pedido /pedido/onda (o backfill de envio que nasceu sem texto) e /pedido/parceria (D6).
-- Vazio = o Marketing nao mandou: com a chave ligada, a OlivIA trata o cliente como C.
ALTER TABLE atendimento.envios ADD COLUMN boletim_texto text NOT NULL DEFAULT '';
ALTER TABLE atendimento.envios ADD COLUMN parceria_texto text NOT NULL DEFAULT '';

-- Caso B: a onda aprovada na Agenda que ainda nao saiu, com a lista PREVISTA (o ERP recalcula ate o disparo; por
-- isso a OlivIA nao promete o envio). `pedido_ref` e o codigo da publicacao, o mesmo do pedido de envio.
-- Escritores: /pedido/onda (aprovar), /pedido/onda/retirar, envio.receber_pedido (envio_id no disparo).
CREATE TABLE atendimento.ondas_previstas (
    pedido_ref     text PRIMARY KEY,
    peca           text NOT NULL DEFAULT '',
    boletim_texto  text NOT NULL DEFAULT '',
    parceria_texto text NOT NULL DEFAULT '',
    aprovado_em    timestamptz,
    recebida_em    timestamptz NOT NULL DEFAULT now(),
    retirada_em    timestamptz,
    envio_id       integer REFERENCES atendimento.envios (id)
);
CREATE TABLE atendimento.ondas_previstas_clientes (
    pedido_ref text NOT NULL REFERENCES atendimento.ondas_previstas (pedido_ref) ON DELETE CASCADE,
    whatsapp   text NOT NULL,
    erp_codigo integer,
    PRIMARY KEY (pedido_ref, whatsapp)
);
CREATE INDEX ondas_previstas_clientes_whatsapp ON atendimento.ondas_previstas_clientes (whatsapp);

-- D6: so a parceria se corrige depois do envio; cada versao fica. Escritores: /pedido/onda e /pedido/parceria.
CREATE TABLE atendimento.parceria_versoes (
    id         serial PRIMARY KEY,
    pedido_ref text NOT NULL,
    texto      text NOT NULL,
    por        text NOT NULL DEFAULT '',
    em         timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX parceria_versoes_ref ON atendimento.parceria_versoes (pedido_ref, id);

-- A chave. NASCE DESLIGADA: desligada, a OlivIA le docs/olivia/boletim-de-safra.md e parceria-da-carteira.md
-- como antes. Liga e desliga por scripts/olivia.py ligar-textos-do-envio | desligar-textos-do-envio, sem restart.
INSERT INTO atendimento.ajustes (chave, valor) VALUES ('olivia.textos_do_envio', 'false'::jsonb)
ON CONFLICT DO NOTHING;

DO $$
BEGIN
    IF (SELECT count(*) FROM information_schema.columns WHERE table_schema = 'atendimento'
           AND table_name = 'envios' AND column_name IN ('boletim_texto', 'parceria_texto')) <> 2 THEN
        RAISE EXCEPTION '085: as colunas novas de atendimento.envios nao nasceram.';
    END IF;
    IF (SELECT valor FROM atendimento.ajustes WHERE chave = 'olivia.textos_do_envio') IS DISTINCT FROM 'false'::jsonb THEN
        RAISE EXCEPTION '085: a chave olivia.textos_do_envio nao nasceu desligada.';
    END IF;
END $$;
