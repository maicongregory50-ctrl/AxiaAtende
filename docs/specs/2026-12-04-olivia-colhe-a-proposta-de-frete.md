# A OlivIA colhe a proposta de frete (etapa 2 do #2128)
**Data:** 2026-12-04
**Chamado:** #2128
**Status:** APROVADO

Depois da etapa 1 (`docs/specs/2026-12-04-olivia-le-os-fretes-liberados.md`: ela confirma a carga liberada e
passa o botão). A metade do ERP desta etapa (a carga em números pelos SKUs):
`C:\AxiaGestao\docs\specs\2026-12-04-fretes-carga-em-numeros-e-frete-parecido.md`.

## Contexto

As conversas do Benedito com cinco transportadores (comentários #19050 e #19083 no #2128; 155 áudios
transcritos na máquina) mostram:
- **quem mais procura é o transportador**: "alguma carga?", "bitruck por casa?", "e os briques?", toda semana.
  Hoje, no número da empresa, ele cai no filtro de quem quer vender e ouve "não temos demanda aberta";
- quando há carga, o transportador pergunta peso, entregas, paletes, bag ou granel, quando carrega, e responde
  com **um valor**, quase sempre por áudio, comparando com o frete anterior;
- quem fecha é o Benedito: abre com a tabela, divide a diferença, segura no teto da gerência.

Decisões do dono (04/12/2026):
1. **Quem pergunta "tem carga?" é o objetivo**: ouve os fretes liberados, e não "sem demanda".
2. **Ela só colhe a proposta** (o valor que o transportador pede, o caminhão, quando carrega) e passa ao
   Benedito. Não oferece valor, não aceita nem recusa.
3. Os dados da carga vêm do ERP pelos SKUs (metade do ERP).
4. **A proposta vai como ficha no WhatsApp do Benedito**, por ora. Gravar a proposta no frete do ERP é o
   degrau seguinte, se evoluir.
5. **Etapa 3 (depois):** fechado o frete, a OlivIA colhe os documentos do motorista e cadastra no ERP.

## Os fios que encostam

**Quem escreve a tabela nova `atendimento.propostas_frete`:** só a ferramenta `anotar_proposta_frete` do
recepcionista (grava e manda a ficha, no molde de `lead.py`, #1660). **Quem lê:** a própria ferramenta (uma
proposta por conversa e frete) e o boletim do dia da OlivIA (conta as propostas, como conta os leads).

**Quem lê para decidir na conversa:** o filtro de quem quer vender (`REGRA_DO_FORNECEDOR_FILTRADO`) deixa de
valer para o transportador que procura carga, **só com a chave nova ligada**; para quem oferece outra coisa
(embalagem, peças) nada muda. A REGRA_DOS_FRETES (etapa 1) ganha a coleta.

**O destino da ficha:** a folha `fretes` do menu (destino Benedito, tela Destinos). Trocar o destino na tela
troca para quem a ficha vai, sem restart.

**Quem volta depois:** ninguém. A ficha sai na hora (texto na janela de 24 h do Benedito; fora dela, o modelo
`olivia_resumo`, o mesmo do lead).

## O universo medido

- Transportadores nas conversas lidas: 5; perguntas "tem carga?" sem carga: a maioria das conversas.
- Conversas de transportador no número da empresa: 3 em 30/11 (390, 392, 395). Medir de novo no plano.
- Ajustes: `olivia.proposta_frete` não existe; nasce desligada. `olivia.ve_fretes` (etapa 1) é pré-requisito.

## Conformidade com o Manual legal

Não se aplica.

## Conformidade com a casa

- **R7: muda.** O uso `olivia-anonima` passa a anotar a proposta do transportador (nome, empresa, o valor que
  ele pede, caminhão, quando carrega) e mandar a ficha ao destino de Fretes. É dado de quem é de fora, a mesma
  classe (3) do lead do produtor. O valor pedido vai **na entrada da ferramenta**, nunca no texto dela (o filtro
  de saída recusa valor). Passo próprio no plano (`agentes.json`).
- **R3: conforme.** Nenhum segredo novo.

## Decisão

**A regra (com `olivia.proposta_frete` ligada):**
- O transportador ou motorista que **procura carga** ("tem carga?", "caminhão disponível", "por casa") ou fala
  de uma carga nossa: ela usa `ver_fretes`.
- **Sem carga liberada:** diz que no momento não há carga aberta e encerra, sem botão (como o filtro de hoje).
- **Com carga:** apresenta as cargas (cidades, data, peso, entregas, paletes ou bags, caminhão sugerido), pela
  referência curta ("carga 189"), e pergunta qual interessa.
- **Colhe**, uma pergunta por vez: qual carga, **o valor que ele pede**, o caminhão (tipo e, se ele disser, a
  placa), quando pode carregar, e o nome ou a empresa. Pode anotar com o que tiver, se ele tiver pressa.
- Fecha com `anotar_proposta_frete`: a ficha vai ao Benedito, e ela diz que passou a proposta a quem cuida
  dos fretes, que **ele retorna**, e oferece o botão de Fretes.
- **Nunca:** diz valor (nem o ANTT), aceita, recusa, contrapropõe ou promete a carga; nunca diz o cliente.

**A referência curta:** "carga" + o número do frete sem o ano e sem zeros (FRT-2026-0189 → **carga 189**).
Passa no filtro de saída (menos de 5 dígitos), é estável entre as cópias, e a ficha leva o número inteiro.

**A ficha ao Benedito:** "Proposta de frete (OlivIA) · carga 189 (FRT-2026-0189): Cunha Porã/SC → Itapeva/SP,
05/12 · Fulano (Transportes X) · pede: 2.800 · caminhão: bitruck · carrega: amanhã cedo · obs. · wa.me/55…".

## Lançar manual

Não se aplica: a proposta que chega por outro caminho (o WhatsApp do próprio Benedito) continua com ele.

## Escopo desta etapa

**Dentro:**
1. Migração 088: `atendimento.propostas_frete` (conversa, frete, nome, empresa, valor pedido em texto,
   caminhão, quando, observação, destino, enviada_em, como, wamid, erro; uma por conversa e frete) e a chave
   `olivia.proposta_frete` (nasce desligada).
2. `backend/proposta_frete.py`: `texto_da_ficha`, `linha_da_ficha`, `mandar` (molde de `lead.py`).
3. `ver_fretes` com a referência curta e os campos novos da carga (quando o ERP os mandar; sem eles, o texto
   da etapa 1).
4. Ferramenta `anotar_proposta_frete` (enum fechado das referências da cópia) e a regra nova; o filtro de
   fornecedor deixa de pegar quem procura carga, só com a chave.
5. Boletim do dia: "N propostas de frete passadas ao Benedito".
6. `scripts\olivia.py ligar-proposta-frete` / `desligar-proposta-frete` (ligar exige `olivia.ve_fretes`).
7. `agentes.json` (R7) e o manual `docs\manuais\olivia.md`.

**Fora:** gravar a proposta no ERP; oferecer ou negociar valor; o frete parecido (é do Benedito, no ERP);
colher documentos do motorista (etapa 3); o WhatsApp do próprio Benedito.

## Impacto em produção

Migração no banco do atendimento; restart de recepcionista e telas. Desligada, nada muda.

## ROLLBACK_PLAN

1. `scripts\olivia.py desligar-proposta-frete`: a ferramenta, a regra e a exceção do filtro somem, sem restart.
2. Reverter o commit e reiniciar.
3. `088_..._VOLTA.sql` (as propostas ficam no backup da véspera; as fichas já mandadas continuam no WhatsApp).

## Manual de uso

Em `docs\manuais\olivia.md`, seção **A proposta de frete**: quem ela atende, o que pergunta, o que nunca diz,
a ficha que chega ao Benedito (com um exemplo), o que fazer com ela (o Benedito responde ao transportador pelo
link), e ligar/desligar.

## Próximo passo

/writing-plans
