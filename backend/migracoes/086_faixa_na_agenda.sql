-- #2279 (02/12/2026) -- a tela de Envios com uma fila so: a faixa do cliente vem na agenda do ERP.
-- Spec e plano: docs/specs/2026-12-02-tela-de-envios-uma-fila-so-com-filtros*.md (D10).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

-- D10: a faixa de hoje do cadastro no ERP (A+, A, A-, Recuperar), ou vazio quando o ERP nao manda. Coluna de TELA:
-- nao entra nos fatos que vao a OlivIA. Escritor: so agenda.atualizar (processo das TELAS), trocando a tabela inteira.
ALTER TABLE atendimento.agenda ADD COLUMN faixa text NOT NULL DEFAULT '';

-- Conferencia dentro da transacao
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema = 'atendimento'
                      AND table_name = 'agenda' AND column_name = 'faixa') THEN
        RAISE EXCEPTION '086: a coluna faixa nao nasceu na atendimento.agenda.';
    END IF;
END $$;
