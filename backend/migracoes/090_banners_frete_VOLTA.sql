-- #2445 -- a VOLTA da 090. ANTES: a chave logistica.envia_banner desligada, o codigo revertido e os dois processos
-- reiniciados. Os PNGs de envios_pasta\banner podem ser apagados (sao gerados de novo pelo ERP).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

DROP TABLE atendimento.banners_frete;
DELETE FROM atendimento.ajustes WHERE chave = 'logistica.envia_banner';
DELETE FROM casa.mudancas WHERE nome = '090_banners_frete.sql';
