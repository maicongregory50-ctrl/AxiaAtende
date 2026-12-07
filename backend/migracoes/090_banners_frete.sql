-- #2445 (07/12/2026) -- o banner do frete liberado vai ao WhatsApp do destino "Logistica", como a ficha do CT-e.
-- Spec e plano: C:\AxiaGestao\docs\specs\2026-12-07-fretes-banner-do-frete-liberado*.md (passo 14, Fase 2).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.
--
-- DOIS PROCESSOS, no molde do pedido de CT-e (042): as TELAS buscam o pedido no ERP (LOG.CTE), baixam o PNG gerado
-- na hora para `envios_pasta\banner` e gravam a linha; o RECEPCIONISTA manda a IMAGEM com a legenda, SO com a janela
-- de 24 h aberta -- fechada, ESPERA (a spec: "fora da janela o pedido espera"; nao vira erro como o CT-e); as TELAS
-- devolvem o estado ao ERP. O pedido que o ERP cancelou (liberacao retirada, carga fora da lista) e cancelado aqui.

CREATE TABLE atendimento.banners_frete (
    id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    erp_pedido_id  integer NOT NULL UNIQUE,      -- axia.fretes_pedidos_banner.id no ERP
    frete_numero   text NOT NULL,
    legenda        text NOT NULL,                -- "Carga 189 liberada. E so encaminhar.", montada pelo ERP
    arquivo        text NOT NULL,                -- o PNG em envios_pasta\banner
    para_nome      text NOT NULL DEFAULT '',
    para_whatsapp  text NOT NULL DEFAULT '',
    criado_em      timestamptz NOT NULL DEFAULT now(),
    enviado_em     timestamptz,
    wamid          text NOT NULL DEFAULT '',
    erro           text NOT NULL DEFAULT '',
    cancelado_em   timestamptz,                  -- o ERP deixou de pedir antes de sair
    devolvido_em   timestamptz                   -- quando o estado voltou ao ERP
);
CREATE INDEX banners_frete_a_mandar ON atendimento.banners_frete (id)
    WHERE enviado_em IS NULL AND erro = '' AND cancelado_em IS NULL;

-- A chave. NASCE DESLIGADA; liga pela tela Chaves (ou chaves.mudar), com o pre-requisito da porta do ERP.
INSERT INTO atendimento.ajustes (chave, valor) VALUES ('logistica.envia_banner', 'false'::jsonb)
ON CONFLICT DO NOTHING;

DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'axiaatende_ro') THEN
        GRANT SELECT ON atendimento.banners_frete TO axiaatende_ro;
    END IF;
END $$;

DO $$
BEGIN
    IF to_regclass('atendimento.banners_frete') IS NULL THEN
        RAISE EXCEPTION '090: a tabela atendimento.banners_frete nao foi criada.';
    END IF;
    IF (SELECT valor FROM atendimento.ajustes WHERE chave = 'logistica.envia_banner') IS DISTINCT FROM 'false'::jsonb THEN
        RAISE EXCEPTION '090: a chave logistica.envia_banner nao nasceu desligada.';
    END IF;
END $$;
