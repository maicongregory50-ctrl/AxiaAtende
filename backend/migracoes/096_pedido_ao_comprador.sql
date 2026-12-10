-- #1927 (10/12/2026) -- o PEDIDO DE VENDA do ERP vai ao comprador pelo numero da empresa, com o PDF no cabecalho.
-- Spec e plano: C:\AxiaGestao\docs\specs\2026-12-09-enviar-pedido-ao-cliente-pelo-atende*.md
-- Molde: o termo de reprovacao (071, `termo_erp.py`), sem botao e sem ciencia.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.
--
-- `pedidos_envios`: uma linha por pedido de envio do ERP (`axia.pedidos_envios.id`). As TELAS a gravam (busca
-- de 1 min) com o PDF baixado e o resumo do pedido; o RECEPCIONISTA manda o modelo e guarda o wamid e o estado
-- da Meta; as TELAS devolvem o estado ao ERP. A OlivIA le o resumo e o vendedor quando o comprador responde
-- (D4): por isso o resumo mora AQUI, e ela nao pergunta nada ao ERP na hora da conversa.
--
-- O modelo `pedido_de_venda` (Utilidade, PDF no cabecalho, sem botao): o texto da maquete. Uso novo `pedido`,
-- sempre UTILITY e sem botao; variaveis novas `numero_pedido`, `data_pedido` e `situacao`. Cada constraint
-- repete a lista INTEIRA de hoje (080) com o valor novo.
--
-- A chave `pedido.envio_ao_comprador` NASCE DESLIGADA: desligada, o recepcionista nao manda nada (o par no ERP e
-- PEDIDO_ENVIA_WHATSAPP, que esconde o botao).

CREATE TABLE atendimento.pedidos_envios (
    id                 bigserial PRIMARY KEY,
    erp_envio_id       integer NOT NULL CONSTRAINT pedidos_envios_envio_unico UNIQUE,
    erp_pedido_id      integer NOT NULL,
    numero_pedido      text NOT NULL,
    data_pedido        text NOT NULL DEFAULT '',
    situacao           text NOT NULL DEFAULT '',
    contato_nome       text NOT NULL DEFAULT '',
    cliente_nome       text NOT NULL DEFAULT '',
    vendedor_nome      text NOT NULL DEFAULT '',
    vendedor_whatsapp  text NOT NULL DEFAULT '',
    resumo             text NOT NULL DEFAULT '',     -- o que a OlivIA sabe do pedido (itens, total, condicao)
    para_whatsapp      text NOT NULL,
    arquivo            text NOT NULL DEFAULT '',
    estado             text NOT NULL DEFAULT 'a_enviar' CONSTRAINT pedidos_envios_estado
                       CHECK (estado IN ('a_enviar', 'enviada', 'entregue', 'lida', 'falhou')),
    erro               text NOT NULL DEFAULT '',
    wamid              text NOT NULL DEFAULT '',
    criado_em          timestamptz NOT NULL DEFAULT now(),
    enviado_em         timestamptz,
    estado_em          timestamptz,
    estado_devolvido   text NOT NULL DEFAULT ''          -- o ultimo estado que o ERP ja recebeu
);
CREATE INDEX pedidos_envios_a_enviar ON atendimento.pedidos_envios (id) WHERE estado = 'a_enviar';
CREATE INDEX pedidos_envios_wamid ON atendimento.pedidos_envios (wamid) WHERE wamid <> '';
CREATE INDEX pedidos_envios_para ON atendimento.pedidos_envios (para_whatsapp, enviado_em DESC);

ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_uso;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_uso
    CHECK (uso IN ('convite', 'direta', 'aviso_recusa', 'aviso_sem_atendimento', 'aviso_avaliacao_ruim',
                   'aviso_endereco_fora', 'aviso_endereco_voltou', 'aviso_plano_sem_registro',
                   'aviso_lote_do_representante', 'curriculo', 'reabertura', 'aviso_auditoria_estoque',
                   'aviso_integracao_recusada', 'aviso_painel_classe1', 'aviso_olivia_resumo',
                   'aviso_vaga_visita', 'aviso_arquivo_sem_antivirus', 'aviso_arquivo_ameaca',
                   'termo_reprovacao', 'personalizado', 'personalizado_unico', 'pedido'));
ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_categoria_do_uso;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_categoria_do_uso CHECK (
    (uso IN ('convite', 'direta', 'personalizado', 'personalizado_unico') AND categoria = 'MARKETING')
    OR ((uso LIKE 'aviso%' OR uso IN ('curriculo', 'reabertura')) AND categoria IN ('UTILITY', 'MARKETING'))
    OR (uso IN ('termo_reprovacao', 'pedido') AND categoria = 'UTILITY'));
ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_botao_do_uso;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_botao_do_uso CHECK (
    (uso = 'convite' AND botao = 'quero_nao_quero')
    OR (uso = 'direta' AND botao IN ('falar_responsavel', 'parar_e_falar', 'parar_e_chamar', 'saber_e_parar'))
    OR (uso LIKE 'aviso%' AND botao = 'nenhum')
    OR (uso = 'curriculo' AND botao = 'triagem')
    OR (uso = 'reabertura' AND botao = 'ver')
    OR (uso = 'termo_reprovacao' AND botao = 'ciente')
    OR (uso = 'personalizado' AND botao = 'receber_demais')
    OR (uso = 'personalizado_unico' AND botao = 'nenhum')
    OR (uso = 'pedido' AND botao = 'nenhum'));
ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_variaveis;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_variaveis CHECK (variaveis <@ ARRAY[
    'primeiro_nome', 'nome', 'assunto', 'peca', 'n_avisos', 'n_imagens', 'responsavel',
    'aviso1', 'aviso2', 'aviso3',
    'vaga', 'candidato', 'declarou', 'req1', 'req2', 'req3', 'req4', 'resumo',
    'produtor', 'numero_termo', 'lotes', 'valor', 'vencimento', 'quem_atende',
    'numero_pedido', 'data_pedido', 'situacao']::text[]);

INSERT INTO atendimento.modelos (nome, categoria, uso, cabecalho_imagem, cabecalho_documento, variaveis, botao, texto) VALUES
    ('pedido_de_venda', 'UTILITY', 'pedido', false, true,
     ARRAY['primeiro_nome', 'numero_pedido', 'data_pedido', 'situacao'], 'nenhum',
     'Olá, {{1}}! Segue o pedido {{2}} da Sementes Renascer, de {{3}}. Situação: {{4}}.' || E'\n\n'
     || 'Qualquer dúvida sobre o pedido, é só responder por aqui.');

INSERT INTO atendimento.ajustes (chave, valor) VALUES ('pedido.envio_ao_comprador', 'false'::jsonb);

DO $$
BEGIN
    IF (SELECT count(*) FROM atendimento.modelos WHERE nome = 'pedido_de_venda' AND uso = 'pedido'
          AND categoria = 'UTILITY' AND botao = 'nenhum' AND cabecalho_documento) <> 1 THEN
        RAISE EXCEPTION '096: esperava UM pedido_de_venda (pedido, UTILITY, nenhum, documento).';
    END IF;
    IF to_regclass('atendimento.pedidos_envios') IS NULL THEN
        RAISE EXCEPTION '096: atendimento.pedidos_envios nao existe.';
    END IF;
    IF (SELECT valor FROM atendimento.ajustes WHERE chave = 'pedido.envio_ao_comprador') IS DISTINCT FROM 'false'::jsonb THEN
        RAISE EXCEPTION '096: a chave pedido.envio_ao_comprador tem de nascer desligada.';
    END IF;
END $$;
