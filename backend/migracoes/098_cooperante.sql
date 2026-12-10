-- #2594 (10/12/2026) -- a OlivIA atende o produtor que chega pelo anuncio de cooperantes (ANU-0001, #2581).
-- Spec e plano: docs/specs/2026-12-10-olivia-atende-o-produtor-do-anuncio-de-cooperantes*.md. Modulo:
-- backend/multiplicador.py (NAO e o cooperante.py do #1664, que responde a quem ja tem contrato).
-- Sem BEGIN nem COMMIT: a transacao e de backend/migracoes.py.

-- D1, D11: a conversa de cooperante. As mensagens seguintes da pessoa ficam nela (so a primeira traz a referencia
-- do anuncio); a Recepcao mostra o assunto "cooperante" e o vigia das 23:40 a conta. Escritor unico:
-- multiplicador.marcar (pelo anuncio, D1, ou pela ferramenta da segunda rede, D2).
ALTER TABLE atendimento.conversas ADD COLUMN cooperante boolean NOT NULL DEFAULT false;

-- D10: a chave do modo, desligada. D7: o destino que recebe a ficha, nascendo no da DJ Agro Company (lido pelo nome,
-- nunca escrito a mao; sem ele, nulo e a chave nao liga).
INSERT INTO atendimento.ajustes (chave, valor) VALUES ('olivia.atende_cooperante', 'false'::jsonb)
ON CONFLICT DO NOTHING;
INSERT INTO atendimento.ajustes (chave, valor)
SELECT 'olivia.cooperante_destino',
       coalesce((SELECT to_jsonb(id) FROM atendimento.destinos WHERE nome = 'Djeison de Oliveira' AND ativo
                  ORDER BY id LIMIT 1), 'null'::jsonb)
ON CONFLICT DO NOTHING;

-- D8 (dono, 10/12/2026: "precisa ser automatizada entre Atende e Marketing"): os ANUNCIOS PAGOS que o AxiaMarketing
-- criou na Meta e que levam a um atendimento. Escritor unico: a porta `POST /pedido/anuncio` (rotas_pedido.py), que o
-- publicador do Marketing chama ao criar o anuncio e a cada mudanca de estado. Leitor: multiplicador (o anuncio de
-- cooperante e o vigia do anuncio desconhecido). `meta_id` e o `referral.source_id` da mensagem de quem toca no botao.
CREATE TABLE atendimento.anuncios (
    meta_id       text PRIMARY KEY,
    codigo        text NOT NULL,                 -- ANU-0001, o codigo do Marketing
    atendimento   text NOT NULL CHECK (atendimento IN ('cooperante')),
    estado        text NOT NULL,                 -- o estado no Marketing (rodando, pausado, encerrado...)
    recebido_em   timestamptz NOT NULL DEFAULT now(),
    atualizado_em timestamptz NOT NULL DEFAULT now()
);
