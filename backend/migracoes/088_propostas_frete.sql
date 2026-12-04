-- #2128 etapa 2 (04/12/2026) -- a OlivIA colhe a proposta do transportador e manda a ficha ao Benedito.
-- Spec e plano: docs/specs/2026-12-04-olivia-colhe-a-proposta-de-frete*.md. A carga em numeros vem do ERP (#2423).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

-- A carga em numeros, na copia dos fretes liberados (as TELAS escrevem; ver_fretes le). Nulas: o ERP sem o #2423.
ALTER TABLE atendimento.fretes_liberados
    ADD COLUMN entregas integer,
    ADD COLUMN bags     integer,
    ADD COLUMN paletes  integer,
    ADD COLUMN granel   boolean NOT NULL DEFAULT false,
    ADD COLUMN caminhao text NOT NULL DEFAULT '';

-- A PROPOSTA. Um escritor so: a ferramenta anotar_proposta_frete do recepcionista (grava e manda a ficha ao destino
-- da folha `fretes`, no molde de atendimento.leads, #1660). Uma por conversa e frete: anotar de novo completa.
-- O valor e o que o transportador PEDE, em texto, como ele disse; ela nunca o repete na fala (filtro de saida).
CREATE TABLE atendimento.propostas_frete (
    id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    conversa_id   bigint NOT NULL REFERENCES atendimento.conversas (id) ON DELETE CASCADE,
    frete_numero  text NOT NULL,
    frete_resumo  text NOT NULL DEFAULT '',     -- a rota e a data, congeladas na hora (a copia muda a cada minuto)
    nome          text NOT NULL DEFAULT '',
    empresa       text NOT NULL DEFAULT '',
    valor_pedido  text NOT NULL DEFAULT '',
    caminhao      text NOT NULL DEFAULT '',
    quando        text NOT NULL DEFAULT '',
    observacao    text NOT NULL DEFAULT '',
    criado_em     timestamptz NOT NULL DEFAULT now(),
    destino_id    bigint,
    enviada_em    timestamptz,
    enviada_como  text NOT NULL DEFAULT '',
    wamid         text NOT NULL DEFAULT '',
    erro          text NOT NULL DEFAULT '',
    CONSTRAINT propostas_frete_uma UNIQUE (conversa_id, frete_numero)
);
CREATE INDEX propostas_frete_criado ON atendimento.propostas_frete (criado_em);

-- A chave. NASCE DESLIGADA; liga e desliga por scripts/olivia.py ligar-proposta-frete | desligar-proposta-frete,
-- sem restart. So vale com olivia.ve_fretes ligada.
INSERT INTO atendimento.ajustes (chave, valor) VALUES ('olivia.proposta_frete', 'false'::jsonb)
ON CONFLICT DO NOTHING;

DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'axiaatende_ro') THEN
        GRANT SELECT ON atendimento.propostas_frete TO axiaatende_ro;
    END IF;
END $$;

DO $$
BEGIN
    IF to_regclass('atendimento.propostas_frete') IS NULL THEN
        RAISE EXCEPTION '088: a tabela atendimento.propostas_frete nao foi criada.';
    END IF;
    IF (SELECT valor FROM atendimento.ajustes WHERE chave = 'olivia.proposta_frete') IS DISTINCT FROM 'false'::jsonb THEN
        RAISE EXCEPTION '088: a chave olivia.proposta_frete nao nasceu desligada.';
    END IF;
END $$;
