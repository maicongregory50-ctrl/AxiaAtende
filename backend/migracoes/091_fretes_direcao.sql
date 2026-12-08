-- #2491 (08/12/2026) -- a carga de ENTRADA (coleta na lavoura ou no fornecedor) também vai à OlivIA.
-- Spec e plano no ERP: C:\AxiaGestao\docs\specs\2026-12-08-fretes-entrada-campo-pedido-antt-rota*.md (passo 8).
-- O ERP manda `direcao` em cada frete liberado; sem ela (ERP antigo), a cópia vale SAIDA, como sempre foi.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

ALTER TABLE atendimento.fretes_liberados
    ADD COLUMN direcao text NOT NULL DEFAULT 'SAIDA' CHECK (direcao IN ('SAIDA', 'ENTRADA'));
