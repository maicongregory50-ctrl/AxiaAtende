-- #1927 -- a VOLTA da 096. Antes: a chave pedido.envio_ao_comprador desligada aqui e PEDIDO_ENVIA_WHATSAPP
-- desligada no ERP. O modelo na Meta fica (modelo nao se apaga); aqui sai so o cadastro. O que ja foi devolvido
-- ao ERP (estado) fica la. Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

DELETE FROM casa.mudancas WHERE nome = '096_pedido_ao_comprador.sql';
DELETE FROM atendimento.ajustes WHERE chave = 'pedido.envio_ao_comprador';
DELETE FROM atendimento.modelos WHERE uso = 'pedido';
DROP TABLE atendimento.pedidos_envios;

ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_variaveis;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_variaveis CHECK (variaveis <@ ARRAY[
    'primeiro_nome', 'nome', 'assunto', 'peca', 'n_avisos', 'n_imagens', 'responsavel',
    'aviso1', 'aviso2', 'aviso3',
    'vaga', 'candidato', 'declarou', 'req1', 'req2', 'req3', 'req4', 'resumo',
    'produtor', 'numero_termo', 'lotes', 'valor', 'vencimento', 'quem_atende']::text[]);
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
ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_categoria_do_uso;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_categoria_do_uso CHECK (
    (uso IN ('convite', 'direta', 'personalizado', 'personalizado_unico') AND categoria = 'MARKETING')
    OR ((uso LIKE 'aviso%' OR uso IN ('curriculo', 'reabertura')) AND categoria IN ('UTILITY', 'MARKETING'))
    OR (uso = 'termo_reprovacao' AND categoria = 'UTILITY'));
ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_uso;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_uso
    CHECK (uso IN ('convite', 'direta', 'aviso_recusa', 'aviso_sem_atendimento', 'aviso_avaliacao_ruim',
                   'aviso_endereco_fora', 'aviso_endereco_voltou', 'aviso_plano_sem_registro',
                   'aviso_lote_do_representante', 'curriculo', 'reabertura', 'aviso_auditoria_estoque',
                   'aviso_integracao_recusada', 'aviso_painel_classe1', 'aviso_olivia_resumo',
                   'aviso_vaga_visita', 'aviso_arquivo_sem_antivirus', 'aviso_arquivo_ameaca',
                   'termo_reprovacao', 'personalizado', 'personalizado_unico'));
