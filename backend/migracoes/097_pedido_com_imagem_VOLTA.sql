-- #1927 -- a VOLTA da 097. O modelo na Meta fica (modelo nao se apaga); aqui sai o cadastro e a chave. Os pedidos
-- voltam a sair com o PDF no cabecalho (pedido_de_venda). Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

DELETE FROM casa.mudancas WHERE nome = '097_pedido_com_imagem.sql';
DELETE FROM atendimento.ajustes WHERE chave = 'pedido.com_imagem';
DELETE FROM atendimento.modelos WHERE nome = 'pedido_de_venda_imagem';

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
ALTER TABLE atendimento.modelos DROP CONSTRAINT modelos_botao;
ALTER TABLE atendimento.modelos ADD CONSTRAINT modelos_botao
    CHECK (botao IN ('nenhum', 'quero_nao_quero', 'falar_responsavel', 'triagem', 'ver', 'parar_e_falar',
                     'parar_e_chamar', 'ciente', 'saber_e_parar', 'receber_demais'));
