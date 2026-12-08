-- #2520 (08/12/2026, dono: "existe um rastreamento por entrega (...) vamos incluir a leitura do status da entrega")
-- -- a copia dos fretes em andamento guarda o rastreamento por entrega que a porta do ERP manda: um ponto por cliente,
-- com a cidade e se ja foi entregue (a assinatura da nota), o mesmo do "1 de 2 entregues" da tela de Fretes.
-- O financeiro da carga fica fora (dono). Escritor unico: fretes_andamento.volta (as TELAS).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

ALTER TABLE atendimento.fretes_andamento ADD COLUMN entregas jsonb NOT NULL DEFAULT '[]'::jsonb;
