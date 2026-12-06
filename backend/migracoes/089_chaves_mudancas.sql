-- #2436 (06/12/2026) -- o HISTORICO das mudancas de chave (D8). Spec e plano: docs/specs/2026-12-06-painel-de-chaves*.md.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

-- Um escritor so: backend/chaves.py (`mudar`, da tela Chaves e dos scripts; `gravar_valor`, dos scripts que trocam
-- numero, texto ou lista). Vale daqui para a frente: o que mudou antes desta etapa nao tem linha, e a tela mostra so
-- o `atualizado_em` de atendimento.ajustes. Cursor, marca de aviso e vigia (estado interno) nao gravam aqui.
-- Nenhuma linha de atendimento.ajustes muda.
CREATE TABLE atendimento.chaves_mudancas (
    id      bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    chave   text NOT NULL,
    antes   jsonb,                         -- nulo: a chave nao tinha linha (valia o padrao do codigo)
    depois  jsonb NOT NULL,
    quem    text NOT NULL DEFAULT '',      -- o nome de quem estava logado na tela, ou a conta que rodou o script
    por     text NOT NULL CHECK (por IN ('tela', 'script')),
    em      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX chaves_mudancas_em ON atendimento.chaves_mudancas (em DESC);
CREATE INDEX chaves_mudancas_chave ON atendimento.chaves_mudancas (chave, em DESC);

DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'axiaatende_ro') THEN
        GRANT SELECT ON atendimento.chaves_mudancas TO axiaatende_ro;
    END IF;
END $$;

DO $$
BEGIN
    IF to_regclass('atendimento.chaves_mudancas') IS NULL THEN
        RAISE EXCEPTION '089: a tabela atendimento.chaves_mudancas nao foi criada.';
    END IF;
END $$;
