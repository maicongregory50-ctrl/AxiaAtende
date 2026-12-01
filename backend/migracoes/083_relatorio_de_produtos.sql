-- #2147 (01/12/2026) -- a OlivIA oferece o relatorio de produtos ao cliente da carteira, e o sistema envia o PDF.
-- Spec e plano: docs/specs/2026-12-01-olivia-envia-o-relatorio-de-produtos-ao-cliente*.md (D1 a D12). A porta do
-- ERP e o #2148 (GET /relacionamento/agente/produto-por-cliente/{codigo}.pdf, atividade CRM.REL).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

-- Um pedido por aceite. Tres escritores, cada um no seu processo: o RECEPCIONISTA grava o pedido (a ferramenta
-- enviar_relatorio_de_produtos) e o envio (`pronto` -> `enviado`, ou a linha fixa de `sem_compra`/`falhou`); as
-- TELAS gravam o arquivo que veio do ERP (`pedido` -> `pronto`/`sem_compra`/`falhou`), devolvem o envio ao ERP
-- (`devolvido_em`) e expiram o que a janela de 24 h deixou para tras. `dito_em`: a linha fixa ja foi dita.
CREATE TABLE atendimento.relatorios_pedidos (
    id            bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    conversa_id   bigint NOT NULL REFERENCES atendimento.conversas (id) ON DELETE CASCADE,
    interesse_id  bigint REFERENCES atendimento.interesses (id) ON DELETE SET NULL,
    erp_codigo    integer NOT NULL,
    cliente_nome  text NOT NULL DEFAULT '',
    numero        text NOT NULL,                 -- o WhatsApp de quem pediu (com o nove)
    pedido_em     timestamptz NOT NULL DEFAULT now(),
    estado        text NOT NULL DEFAULT 'pedido' CONSTRAINT relatorios_pedidos_estado
                  CHECK (estado IN ('pedido', 'pronto', 'enviado', 'sem_compra', 'falhou', 'expirou')),
    tentativas    integer NOT NULL DEFAULT 0,
    arquivo       text NOT NULL DEFAULT '',
    pronto_em     timestamptz,
    enviado_em    timestamptz,
    wamid         text NOT NULL DEFAULT '',
    erro          text NOT NULL DEFAULT '',
    dito_em       timestamptz,
    devolvido_em  timestamptz,
    CONSTRAINT relatorios_pedidos_enviado CHECK (estado <> 'enviado' OR enviado_em IS NOT NULL)
);
CREATE INDEX relatorios_pedidos_numero ON atendimento.relatorios_pedidos (numero, pedido_em);
CREATE INDEX relatorios_pedidos_em_curso ON atendimento.relatorios_pedidos (id) WHERE estado IN ('pedido', 'pronto');

-- D8: o que a ficha a quem cuida do cliente diz do relatorio ("enviado em DD/MM as HH:MM", ou "pedido; nao
-- enviado: <motivo>"). Vazio: a ficha nao tem a linha. Escritor: relatorio_erp (recepcionista).
ALTER TABLE atendimento.interesses ADD COLUMN relatorio text NOT NULL DEFAULT '';

-- D11: a chave. NASCE DESLIGADA; liga e desliga por scripts/olivia.py ligar-relatorio | desligar-relatorio, sem
-- restart. Ligar confere a porta do ERP antes.
INSERT INTO atendimento.ajustes (chave, valor) VALUES ('olivia.envia_relatorio', 'false'::jsonb)
ON CONFLICT DO NOTHING;

-- A leitura da sessao (`axiaatende_ro`): o mesmo GRANT da 072, onde o privilegio padrao nao existir.
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'axiaatende_ro') THEN
        GRANT SELECT ON atendimento.relatorios_pedidos TO axiaatende_ro;
    END IF;
END $$;

-- Conferencia dentro da transacao
DO $$
BEGIN
    IF to_regclass('atendimento.relatorios_pedidos') IS NULL THEN
        RAISE EXCEPTION '083: a tabela atendimento.relatorios_pedidos nao foi criada.';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema = 'atendimento'
                      AND table_name = 'interesses' AND column_name = 'relatorio') THEN
        RAISE EXCEPTION '083: a coluna atendimento.interesses.relatorio nao nasceu.';
    END IF;
    IF (SELECT valor FROM atendimento.ajustes WHERE chave = 'olivia.envia_relatorio') IS DISTINCT FROM 'false'::jsonb THEN
        RAISE EXCEPTION '083: a chave olivia.envia_relatorio nao nasceu desligada.';
    END IF;
END $$;
