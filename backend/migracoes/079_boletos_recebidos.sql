-- #1952: o boleto que quem e de fora manda em PDF ao WhatsApp da empresa. O recepcionista baixa para o
-- transito (Meta), as telas levam ao ERP (POST /boletos-recebidos/whatsapp, atividade BREC.WPP), e o ERP decide
-- pelo antivirus e pelo conteudo e le POR CODIGO, sem modelo. Esta tabela e a fila entre os dois processos e o
-- rastro (o sha256 fica mesmo quando o arquivo some).
-- Spec: C:\AxiaGestao\docs\specs\2026-11-27-boleto-recebido-pelo-whatsapp.md (D7, D8).
--
-- A CHAVE `boletos.receber` NAO NASCE AQUI: ausente vale desligada, e com ela desligada o PDF de fora segue o
-- caminho de hoje, byte a byte. Liga-se com `python scripts\boletos.py ligar`.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

CREATE TABLE atendimento.boletos_transito (
    id              bigserial PRIMARY KEY,
    wamid           text NOT NULL CONSTRAINT boletos_transito_wamid_unico UNIQUE,
    wa_id           text NOT NULL,
    para            text NOT NULL,                -- a quem as linhas fixas vao (com o nove)
    nome            text NOT NULL,
    media_id        text NOT NULL,
    caminho         text,                         -- a copia no transito; NULL depois de levada ou apagada
    tamanho         integer,
    sha256          char(64),
    estado          text NOT NULL DEFAULT 'baixado' CHECK (estado IN
                      ('baixado', 'boleto', 'nao_lido', 'nao_boleto', 'recusado', 'vencido')),
    veredito        jsonb NOT NULL DEFAULT '{}'::jsonb,
    tentativas      integer NOT NULL DEFAULT 0,
    av_desde        timestamptz,                  -- o antivirus do ERP fora desde
    criado_em       timestamptz NOT NULL DEFAULT now(),
    levado_em       timestamptz,                  -- o ERP deu o veredito
    olivia_em       timestamptz,                  -- a mensagem original voltou a corrente (D7)
    avisado_em      timestamptz                   -- a linha fixa do veredito saiu
);
CREATE INDEX boletos_transito_abertos ON atendimento.boletos_transito (estado, criado_em);
CREATE INDEX boletos_transito_do_numero ON atendimento.boletos_transito (wa_id, criado_em);

DO $$
BEGIN
    IF to_regclass('atendimento.boletos_transito') IS NULL THEN
        RAISE EXCEPTION '079: a tabela do transito nao nasceu.';
    END IF;
    IF EXISTS (SELECT 1 FROM atendimento.ajustes WHERE chave = 'boletos.receber') THEN
        RAISE EXCEPTION '079: a chave boletos.receber nao deve nascer aqui (ausente = desligada).';
    END IF;
END $$;
