-- #2128 (04/12/2026) -- a OlivIA le os fretes que a Logistica liberou para carga no ERP (#2416).
-- Spec e plano: docs/specs/2026-12-04-olivia-le-os-fretes-liberados*.md. A porta do ERP: GET
-- /logistica/agente/fretes-liberados (atividade LOG.OFR, fase720 do AxiaGestao).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

-- A COPIA. Um escritor so: as TELAS (fretes_erp.volta), que trocam a lista inteira numa transacao a cada
-- minuto. Um leitor so: a ferramenta ver_fretes do recepcionista. O recepcionista nao le o ERP (#971): le isto.
-- `valor_antt` e copiado para o degrau seguinte, mas NAO vai ao modelo na etapa 1 (decisao do dono, 04/12).
CREATE TABLE atendimento.fretes_liberados (
    numero        text PRIMARY KEY,                 -- o numero do frete no ERP (nao vai ao modelo)
    origem        text NOT NULL DEFAULT '',
    paradas       text[] NOT NULL DEFAULT '{}',
    destino       text NOT NULL DEFAULT '',
    data_frete    date,
    distancia_km  numeric,
    produtos      text[] NOT NULL DEFAULT '{}',
    peso_kg       numeric,
    valor_antt    numeric(12,2),
    liberado_em   timestamptz NOT NULL,
    copiado_em    timestamptz NOT NULL DEFAULT now()
);

-- A chave. NASCE DESLIGADA; liga e desliga por scripts/olivia.py ligar-fretes | desligar-fretes, sem restart.
-- Ligar confere antes a porta do ERP. Desligada: a copia para e a ferramenta some.
INSERT INTO atendimento.ajustes (chave, valor) VALUES ('olivia.ve_fretes', 'false'::jsonb)
ON CONFLICT DO NOTHING;
-- Quando a copia deu certo pela ultima vez (atualizado_em). A ferramenta nao usa copia com mais de 10 min.
INSERT INTO atendimento.ajustes (chave, valor) VALUES ('fretes.copiado_em', 'null'::jsonb)
ON CONFLICT DO NOTHING;

DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'axiaatende_ro') THEN
        GRANT SELECT ON atendimento.fretes_liberados TO axiaatende_ro;
    END IF;
END $$;

DO $$
BEGIN
    IF to_regclass('atendimento.fretes_liberados') IS NULL THEN
        RAISE EXCEPTION '087: a tabela atendimento.fretes_liberados nao foi criada.';
    END IF;
    IF (SELECT valor FROM atendimento.ajustes WHERE chave = 'olivia.ve_fretes') IS DISTINCT FROM 'false'::jsonb THEN
        RAISE EXCEPTION '087: a chave olivia.ve_fretes nao nasceu desligada.';
    END IF;
END $$;
