-- #2163 (02/12/2026) -- o cliente de varias unidades e reconhecido pelo grupo, e o relatorio cobre as unidades do
-- numero. Spec e plano: docs/specs/2026-12-02-o-cliente-de-varias-unidades-e-reconhecido-pelo-grupo*.md (D1 a D10).
-- A metade do ERP (a agenda com o grupo e a porta com o numero) e o #2170.
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

-- D8: o grupo de cada cadastro, quando o ERP mandar (#2170). Sem ele, vazio/0/NULL, e tudo se comporta como hoje.
-- `grupo`: a chave do cliente no ERP (a raiz do CNPJ); `grupo_nome`: o nome do grupo na Analise; `grupo_unidades`:
-- quantos cadastros de cliente ativos o grupo tem; `ativo`: NULL = o ERP nao disse (vale como ativo).
-- Escritor: so agenda.atualizar (processo das TELAS), trocando a tabela inteira.
ALTER TABLE atendimento.agenda ADD COLUMN grupo text NOT NULL DEFAULT '';
ALTER TABLE atendimento.agenda ADD COLUMN grupo_nome text NOT NULL DEFAULT '';
ALTER TABLE atendimento.agenda ADD COLUMN grupo_unidades integer NOT NULL DEFAULT 0;
ALTER TABLE atendimento.agenda ADD COLUMN ativo boolean;

-- D3 do #2170: o ERP diz que o numero nao esta em nenhuma unidade do grupo. Recusa: nao se tenta de novo.
ALTER TABLE atendimento.relatorios_pedidos DROP CONSTRAINT relatorios_pedidos_estado;
ALTER TABLE atendimento.relatorios_pedidos ADD CONSTRAINT relatorios_pedidos_estado
    CHECK (estado IN ('pedido', 'pronto', 'enviado', 'sem_compra', 'falhou', 'expirou', 'fora_do_cadastro'));

-- D9: a chave. NASCE DESLIGADA; liga e desliga por scripts/olivia.py ligar-grupo | desligar-grupo, sem restart.
INSERT INTO atendimento.ajustes (chave, valor) VALUES ('olivia.reconhece_grupo', 'false'::jsonb)
ON CONFLICT DO NOTHING;

-- Conferencia dentro da transacao
DO $$
BEGIN
    IF (SELECT count(*) FROM information_schema.columns WHERE table_schema = 'atendimento' AND table_name = 'agenda'
           AND column_name IN ('grupo', 'grupo_nome', 'grupo_unidades', 'ativo')) <> 4 THEN
        RAISE EXCEPTION '084: as quatro colunas do grupo nao nasceram na atendimento.agenda.';
    END IF;
    IF (SELECT valor FROM atendimento.ajustes WHERE chave = 'olivia.reconhece_grupo') IS DISTINCT FROM 'false'::jsonb THEN
        RAISE EXCEPTION '084: a chave olivia.reconhece_grupo nao nasceu desligada.';
    END IF;
END $$;
