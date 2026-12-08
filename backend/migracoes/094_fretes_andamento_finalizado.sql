-- #2520 (08/12/2026, dono: a regra do saldo do frete) -- a copia dos fretes em andamento guarda tambem o frete
-- FINALIZADO dos ultimos 7 dias (a porta do ERP manda), com a data, para a OlivIA dizer que ja identificou a entrega
-- concluida e que o saldo vai aos pagamentos do dia. Sem valor. Escritor unico: fretes_andamento.volta (as TELAS).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

ALTER TABLE atendimento.fretes_andamento DROP CONSTRAINT fretes_andamento_situacao_check;
ALTER TABLE atendimento.fretes_andamento ADD CONSTRAINT fretes_andamento_situacao_check
    CHECK (situacao IN ('contratado', 'em_rota', 'finalizado'));
ALTER TABLE atendimento.fretes_andamento ADD COLUMN finalizado_em timestamptz;
