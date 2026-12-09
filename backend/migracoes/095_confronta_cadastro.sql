-- #2543 (08/12/2026) -- toda conversa comeca confrontando o cadastro. Spec e plano:
-- docs/specs/2026-12-08-toda-conversa-comeca-confrontando-o-cadastro*.md.
-- Duas colunas na conversa, as duas gravadas so com a chave olivia.confronta_cadastro ligada (ausente = desligada:
-- a chave NAO nasce aqui, D9):
--   finalidade_reconhecida -- o ponto de partida que a ficha do cadastro deu (backend/quem_e.py, partida): a ficha ao
--                             setor e a Recepcao o leem. Escritores: motor._nova_conversa e olivia._atender.
--   nome_dito              -- o nome que a pessoa disse ter, quando nao e o contato do cadastro (D5). Escritor unico:
--                             a ferramenta anotar_quem_fala. NADA vai ao cadastro (nem a copia, nem o ERP).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

ALTER TABLE atendimento.conversas ADD COLUMN finalidade_reconhecida text NOT NULL DEFAULT '';
ALTER TABLE atendimento.conversas ADD COLUMN nome_dito text NOT NULL DEFAULT '';
