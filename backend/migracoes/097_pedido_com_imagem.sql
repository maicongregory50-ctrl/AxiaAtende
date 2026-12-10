-- #1927 (dono, 10/12/2026, caminho B): o pedido ao comprador APARECE na conversa. O modelo `pedido_de_venda_imagem`
-- leva a pagina do pedido em IMAGEM no cabecalho (o PDF da 096 chega como cartao fechado, sem a pagina) e o botao
-- "Receber o PDF": o toque abre a janela e o PDF sai na hora. O texto e o mesmo da 096.
-- A chave `pedido.com_imagem` (aba Chaves, nasce desligada) escolhe o modelo: desligada, sai o `pedido_de_venda`
-- (PDF) de hoje; ligada, o novo. Liga-se DEPOIS de a Meta aprovar o modelo novo.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_botao;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_botao
    CHECK (botao IN ('nenhum', 'quero_nao_quero', 'falar_responsavel', 'triagem', 'ver', 'parar_e_falar',
                     'parar_e_chamar', 'ciente', 'saber_e_parar', 'receber_demais', 'receber_pdf'));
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
    OR (uso = 'pedido' AND botao IN ('nenhum', 'receber_pdf')));

INSERT INTO atendimento.modelos (nome, categoria, uso, cabecalho_imagem, cabecalho_documento, variaveis, botao, texto) VALUES
    ('pedido_de_venda_imagem', 'UTILITY', 'pedido', true, false,
     ARRAY['primeiro_nome', 'numero_pedido', 'data_pedido', 'situacao'], 'receber_pdf',
     'Olá, {{1}}! Segue o pedido {{2}} da Sementes Renascer, de {{3}}. Situação: {{4}}.' || E'\n\n'
     || 'Qualquer dúvida sobre o pedido, é só responder por aqui.');

INSERT INTO atendimento.ajustes (chave, valor) VALUES ('pedido.com_imagem', 'false'::jsonb);

DO $$
BEGIN
    IF (SELECT count(*) FROM atendimento.modelos WHERE nome = 'pedido_de_venda_imagem' AND uso = 'pedido'
          AND categoria = 'UTILITY' AND botao = 'receber_pdf' AND cabecalho_imagem AND NOT cabecalho_documento) <> 1 THEN
        RAISE EXCEPTION '097: esperava UM pedido_de_venda_imagem (pedido, UTILITY, receber_pdf, imagem).';
    END IF;
    IF (SELECT texto FROM atendimento.modelos WHERE nome = 'pedido_de_venda_imagem')
         IS DISTINCT FROM (SELECT texto FROM atendimento.modelos WHERE nome = 'pedido_de_venda') THEN
        RAISE EXCEPTION '097: o texto tem de ser o mesmo do pedido_de_venda.';
    END IF;
    IF (SELECT valor FROM atendimento.ajustes WHERE chave = 'pedido.com_imagem') IS DISTINCT FROM 'false'::jsonb THEN
        RAISE EXCEPTION '097: a chave pedido.com_imagem tem de nascer desligada.';
    END IF;
END $$;
