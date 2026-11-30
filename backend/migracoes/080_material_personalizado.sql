-- #1620 (30/11/2026) -- o material personalizado: a primeira arte da revenda INTEIRA no cabecalho da mensagem
-- paga, as demais num toque ("Receber as demais") ou em qualquer resposta. Spec e plano:
-- docs/specs/2026-11-30-material-personalizado-a-primeira-arte-na-mensagem*.md. Desenho unico com o #1621
-- (AxiaMarketing), que pede o modelo que esta mudanca cadastra.
-- Numerada 080 e nao 079 (como o plano dizia): a 079 e a dos boletos (#1952), escrita no mesmo dia.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.
--
-- Dois usos novos (`personalizado`, `personalizado_unico`, MARKETING como o convite), um botao novo
-- (`receber_demais`: UMA resposta rapida, carga `envio:<id>:quero`), uma fonte de variavel nova
-- (`quem_atende`: o representante, na forma de `nome_de_quem_atende`), os dois modelos e a chave
-- `material.personalizado`, que NASCE DESLIGADA: desligada, o pedido que pede o modelo novo sai pelo convite
-- de hoje (`pecas_da_revenda`). Cada constraint repete a lista INTEIRA de hoje (071 e 076) com o valor novo.

ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_uso;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_uso
    CHECK (uso IN ('convite', 'direta', 'aviso_recusa', 'aviso_sem_atendimento', 'aviso_avaliacao_ruim',
                   'aviso_endereco_fora', 'aviso_endereco_voltou', 'aviso_plano_sem_registro',
                   'aviso_lote_do_representante', 'curriculo', 'reabertura', 'aviso_auditoria_estoque',
                   'aviso_integracao_recusada', 'aviso_painel_classe1', 'aviso_olivia_resumo',
                   'aviso_vaga_visita', 'aviso_arquivo_sem_antivirus', 'aviso_arquivo_ameaca',
                   'termo_reprovacao', 'personalizado', 'personalizado_unico'));
ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_categoria_do_uso;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_categoria_do_uso CHECK (
    (uso IN ('convite', 'direta', 'personalizado', 'personalizado_unico') AND categoria = 'MARKETING')
    OR ((uso LIKE 'aviso%' OR uso IN ('curriculo', 'reabertura')) AND categoria IN ('UTILITY', 'MARKETING'))
    OR (uso = 'termo_reprovacao' AND categoria = 'UTILITY'));
ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_botao;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_botao
    CHECK (botao IN ('nenhum', 'quero_nao_quero', 'falar_responsavel', 'triagem', 'ver', 'parar_e_falar',
                     'parar_e_chamar', 'ciente', 'saber_e_parar', 'receber_demais'));
ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_botao_do_uso;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_botao_do_uso CHECK (
    (uso = 'convite' AND botao = 'quero_nao_quero')
    OR (uso = 'direta' AND botao IN ('falar_responsavel', 'parar_e_falar', 'parar_e_chamar', 'saber_e_parar'))
    OR (uso LIKE 'aviso%' AND botao = 'nenhum')
    OR (uso = 'curriculo' AND botao = 'triagem')
    OR (uso = 'reabertura' AND botao = 'ver')
    OR (uso = 'termo_reprovacao' AND botao = 'ciente')
    OR (uso = 'personalizado' AND botao = 'receber_demais')
    OR (uso = 'personalizado_unico' AND botao = 'nenhum'));
ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_variaveis;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_variaveis CHECK (variaveis <@ ARRAY[
    'primeiro_nome', 'nome', 'assunto', 'peca', 'n_avisos', 'n_imagens', 'responsavel',
    'aviso1', 'aviso2', 'aviso3',
    'vaga', 'candidato', 'declarou', 'req1', 'req2', 'req3', 'req4', 'resumo',
    'produtor', 'numero_termo', 'lotes', 'valor', 'vencimento', 'quem_atende']::text[]);

INSERT INTO atendimento.modelos (nome, categoria, uso, cabecalho_imagem, variaveis, botao, texto) VALUES
    ('material_personalizado', 'MARKETING', 'personalizado', true, ARRAY['primeiro_nome', 'quem_atende'],
     'receber_demais',
     'Olá, {{1}}! O seu material personalizado chegou, preparado com o apoio de {{2}}. Veja como ficou a '
     'primeira arte. Toque em "Receber as demais" e mandamos as outras aqui na conversa.'),
    ('material_personalizado_arte_unica', 'MARKETING', 'personalizado_unico', true,
     ARRAY['primeiro_nome', 'quem_atende'], 'nenhum',
     'Olá, {{1}}! O seu material personalizado chegou, preparado com o apoio de {{2}}. Esta é a arte, pronta '
     'para uso.');

INSERT INTO atendimento.ajustes (chave, valor) VALUES ('material.personalizado', 'false'::jsonb);

-- A LINHA diz se saiu pelo modelo personalizado (e nao o envio): com a chave desligada, o envio que pediu o
-- modelo novo sai pelo convite de hoje, e essa linha continua a ser um convite (so o "Quero receber" solta as
-- imagens). Le-se em mandar_imagens_pendentes, reabrir_material e na tela Envios. Nenhuma linha muda: false.
ALTER TABLE atendimento.envio_destinatarios ADD COLUMN personalizado boolean NOT NULL DEFAULT false;

DO $$
BEGIN
    IF (SELECT count(*) FROM atendimento.modelos WHERE nome = 'material_personalizado' AND uso = 'personalizado'
          AND botao = 'receber_demais' AND categoria = 'MARKETING' AND cabecalho_imagem) <> 1 THEN
        RAISE EXCEPTION '080: esperava UM material_personalizado (personalizado, MARKETING, receber_demais).';
    END IF;
    IF (SELECT count(*) FROM atendimento.modelos WHERE nome = 'material_personalizado_arte_unica'
          AND uso = 'personalizado_unico' AND botao = 'nenhum' AND categoria = 'MARKETING' AND cabecalho_imagem) <> 1 THEN
        RAISE EXCEPTION '080: esperava UM material_personalizado_arte_unica (personalizado_unico, MARKETING, nenhum).';
    END IF;
    IF (SELECT valor FROM atendimento.ajustes WHERE chave = 'material.personalizado') IS DISTINCT FROM 'false'::jsonb THEN
        RAISE EXCEPTION '080: a chave material.personalizado tem de nascer desligada.';
    END IF;
END $$;
