-- VOLTA da 091 (#2491): a cópia dos fretes perde a direção (o código do #2491 tem de voltar antes).
ALTER TABLE atendimento.fretes_liberados DROP COLUMN IF EXISTS direcao;
