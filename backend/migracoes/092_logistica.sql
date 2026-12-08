-- #2520 (08/12/2026) -- a logistica pela OlivIA, primeiro trecho: o contato de logistica reconhecido, e a
-- transportadora atendida pelo contexto do frete. Spec e plano: docs/specs/2026-12-08-logistica-pela-olivia-degrau-1*.md.
-- A metade do ERP e o #2521 (a finalidade Logistica, a agenda com as finalidades, a porta dos fretes em andamento).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

-- D2: as finalidades de cada contato, como o ERP as manda na agenda. Vazia: o ERP sem o #2521, ou o numero que vem
-- so dos campos de WhatsApp da ficha. Escritor unico: agenda.atualizar (troca a tabela inteira).
ALTER TABLE atendimento.agenda ADD COLUMN finalidades text[] NOT NULL DEFAULT '{}';

-- D13: a conversa que a OlivIA atendeu no modo logistica (a Recepcao mostra o assunto "logistica"; o vigia das
-- 23:40 a conta). Escritor unico: olivia._atender, quando o modo e o de logistica.
ALTER TABLE atendimento.conversas ADD COLUMN logistica boolean NOT NULL DEFAULT false;

-- D7: a COPIA dos fretes contratados e em rota, por transportadora. Um escritor so: as TELAS
-- (fretes_andamento.volta), que trocam a lista inteira numa transacao a cada minuto. Leitor: o recepcionista, no
-- modo logistica. SEM VALOR e sem documento; o contato da outra ponta so com a chave olivia.logistica_passa_contato.
CREATE TABLE atendimento.fretes_andamento (
    frete_id              integer PRIMARY KEY,           -- o id do frete no ERP (nao vai ao modelo)
    transportadora_codigo integer NOT NULL,              -- o codigo do cadastro da transportadora no ERP
    carga                 text NOT NULL DEFAULT '',      -- "carga 189"
    direcao               text NOT NULL CHECK (direcao IN ('coleta', 'entrega')),
    situacao              text NOT NULL CHECK (situacao IN ('contratado', 'em_rota')),
    rota                  text NOT NULL DEFAULT '',
    data                  date,
    carga_numeros         text NOT NULL DEFAULT '',      -- o texto do banner: peso, volumes, caminhao
    outra_codigo          integer,
    outra_nome            text NOT NULL DEFAULT '',
    outra_cidade          text NOT NULL DEFAULT '',
    outra_endereco        text NOT NULL DEFAULT '',
    cte_chegou            boolean NOT NULL DEFAULT false,
    cte_numero            text NOT NULL DEFAULT '',
    cte_recebido_em       timestamptz,
    nota_chegou           boolean,                       -- NULL: entrega (nao ha nota da outra ponta a esperar)
    nota_numero           text NOT NULL DEFAULT '',
    nota_recebido_em      timestamptz,
    contato_nome          text,                          -- D5b: so com a segunda chave ligada
    contato_celular       text,
    copiado_em            timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX fretes_andamento_transportadora ON atendimento.fretes_andamento (transportadora_codigo);

-- Quando a copia deu certo pela ultima vez. Copia com mais de 10 min: "nao consigo conferir agora".
INSERT INTO atendimento.ajustes (chave, valor) VALUES ('fretes_andamento.copiado_em', 'null'::jsonb)
ON CONFLICT DO NOTHING;

-- D8: a FICHA DE LOGISTICA, uma por conversa e frete (ou sem frete), no molde de atendimento.interesses.
-- `enviada_em` preenchida = a ficha saiu a quem cuida de fretes; e por ela que a fala "avisei" e permitida (D9).
-- Escritor unico: o recepcionista (logistica.executar).
CREATE TABLE atendimento.fichas_logistica (
    id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    conversa_id     bigint NOT NULL REFERENCES atendimento.conversas (id) ON DELETE CASCADE,
    numero          text NOT NULL DEFAULT '',
    cadastro_codigo integer,
    cadastro_nome   text NOT NULL DEFAULT '',
    contato_nome    text NOT NULL DEFAULT '',
    frete_id        integer,
    carga           text NOT NULL DEFAULT '',
    assunto         text NOT NULL DEFAULT '',
    texto           text NOT NULL DEFAULT '',     -- o que a pessoa disse, com as palavras dela
    criado_em       timestamptz NOT NULL DEFAULT now(),
    atualizada_em   timestamptz,
    enviada_em      timestamptz,
    enviada_como    text CONSTRAINT fichas_logistica_como CHECK (enviada_como IN ('texto', 'modelo')),
    destino_id      bigint,
    wamid           text,
    erro            text NOT NULL DEFAULT '',
    CONSTRAINT fichas_logistica_enviada CHECK ((enviada_em IS NULL) = (enviada_como IS NULL))
);
CREATE UNIQUE INDEX fichas_logistica_uma ON atendimento.fichas_logistica (conversa_id, coalesce(frete_id, 0));
CREATE INDEX fichas_logistica_criado_em ON atendimento.fichas_logistica (criado_em);

-- D12: as duas chaves NASCEM DESLIGADAS; ligam e desligam pela tela Chaves (chaves.mudar).
INSERT INTO atendimento.ajustes (chave, valor) VALUES ('olivia.atende_logistica', 'false'::jsonb)
ON CONFLICT DO NOTHING;
INSERT INTO atendimento.ajustes (chave, valor) VALUES ('olivia.logistica_passa_contato', 'false'::jsonb)
ON CONFLICT DO NOTHING;

DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'axiaatende_ro') THEN
        GRANT SELECT ON atendimento.fretes_andamento, atendimento.fichas_logistica TO axiaatende_ro;
    END IF;
END $$;

DO $$
BEGIN
    IF to_regclass('atendimento.fretes_andamento') IS NULL OR to_regclass('atendimento.fichas_logistica') IS NULL THEN
        RAISE EXCEPTION '092: as tabelas da logistica nao foram criadas.';
    END IF;
    IF (SELECT valor FROM atendimento.ajustes WHERE chave = 'olivia.atende_logistica') IS DISTINCT FROM 'false'::jsonb
       OR (SELECT valor FROM atendimento.ajustes WHERE chave = 'olivia.logistica_passa_contato') IS DISTINCT FROM 'false'::jsonb THEN
        RAISE EXCEPTION '092: as chaves da logistica nao nasceram desligadas.';
    END IF;
END $$;
