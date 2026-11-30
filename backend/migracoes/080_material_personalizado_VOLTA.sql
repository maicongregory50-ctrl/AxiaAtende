-- #1620 -- a VOLTA da 080: saem os dois modelos e a chave, e os CHECK voltam a lista de antes (071 e 076).
-- Nunca e aplicada junto com a ida. ANTES: o codigo revertido e os dois processos reiniciados. RECUSA se algum
-- envio usou um dos modelos novos: nesse caso eles ficam (UPDATE ... SET ativo = false, se precisar) e a linha
-- do envio permanece. Na Meta os modelos continuam, sem uso (nao se apaga modelo la).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM atendimento.envios
                WHERE modelo IN ('material_personalizado', 'material_personalizado_arte_unica')) THEN
        RAISE EXCEPTION 'VOLTA da 080: ha envio com o material personalizado; desative os modelos em vez de apaga-los.';
    END IF;
END $$;

DELETE FROM atendimento.modelos WHERE nome IN ('material_personalizado', 'material_personalizado_arte_unica');
DELETE FROM atendimento.ajustes WHERE chave = 'material.personalizado';
ALTER TABLE atendimento.envio_destinatarios DROP COLUMN personalizado;

ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_variaveis;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_variaveis CHECK (variaveis <@ ARRAY[
    'primeiro_nome', 'nome', 'assunto', 'peca', 'n_avisos', 'n_imagens', 'responsavel',
    'aviso1', 'aviso2', 'aviso3',
    'vaga', 'candidato', 'declarou', 'req1', 'req2', 'req3', 'req4', 'resumo',
    'produtor', 'numero_termo', 'lotes', 'valor', 'vencimento']::text[]);
ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_botao_do_uso;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_botao_do_uso CHECK (
    (uso = 'convite' AND botao = 'quero_nao_quero')
    OR (uso = 'direta' AND botao IN ('falar_responsavel', 'parar_e_falar', 'parar_e_chamar', 'saber_e_parar'))
    OR (uso LIKE 'aviso%' AND botao = 'nenhum')
    OR (uso = 'curriculo' AND botao = 'triagem')
    OR (uso = 'reabertura' AND botao = 'ver')
    OR (uso = 'termo_reprovacao' AND botao = 'ciente'));
ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_botao;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_botao
    CHECK (botao IN ('nenhum', 'quero_nao_quero', 'falar_responsavel', 'triagem', 'ver', 'parar_e_falar',
                     'parar_e_chamar', 'ciente', 'saber_e_parar'));
ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_categoria_do_uso;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_categoria_do_uso CHECK (
    (uso IN ('convite', 'direta') AND categoria = 'MARKETING')
    OR ((uso LIKE 'aviso%' OR uso IN ('curriculo', 'reabertura')) AND categoria IN ('UTILITY', 'MARKETING'))
    OR (uso = 'termo_reprovacao' AND categoria = 'UTILITY'));
ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_uso;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_uso
    CHECK (uso IN ('convite', 'direta', 'aviso_recusa', 'aviso_sem_atendimento', 'aviso_avaliacao_ruim',
                   'aviso_endereco_fora', 'aviso_endereco_voltou', 'aviso_plano_sem_registro',
                   'aviso_lote_do_representante', 'curriculo', 'reabertura', 'aviso_auditoria_estoque',
                   'aviso_integracao_recusada', 'aviso_painel_classe1', 'aviso_olivia_resumo',
                   'aviso_vaga_visita', 'aviso_arquivo_sem_antivirus', 'aviso_arquivo_ameaca',
                   'termo_reprovacao'));
DELETE FROM casa.mudancas WHERE nome = '080_material_personalizado.sql';
