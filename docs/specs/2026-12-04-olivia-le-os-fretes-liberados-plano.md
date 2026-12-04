# Plano — A OlivIA lê os fretes liberados (etapa 1)
**Data:** 2026-12-04
**Chamado:** #2128
**Spec de origem:** docs/specs/2026-12-04-olivia-le-os-fretes-liberados.md
**Status:** APROVADO
**Executável pelo agente:** não — roda na sessão do #2128, com o dono, depois da metade do ERP (#2416).

Manual legal: não se aplica. Conformidade com a casa: R7 **muda** (passo 6); R3 conforme.

## Passos
1. **Depende do #2416 no ar** (a rota `GET /logistica/agente/fretes-liberados`, LOG.OFR). —
   verificação: com o token das TELAS, a rota responde 200 `[]`.
2. **Migração 087** `087_fretes_liberados.sql` (+ `_VOLTA`): `atendimento.fretes_liberados` (numero
   PK, origem, paradas text[], destino, data_frete, distancia_km, produtos, peso_kg, valor_antt,
   liberado_em, copiado_em). — verificação: `migracoes.py` aplica no banco de teste; a tabela existe —
   reversão: `_VOLTA`.
3. **`backend/fretes_erp.py` + `erp.fretes_liberados`**: `volta` troca a lista numa transação (o ERP
   fora mantém a cópia antiga); `laco` nas TELAS (`main.py`), a cada 60 s, só com `olivia.ve_fretes`
   ligada. — verificação: teste com o ERP falso (lista cheia, lista vazia, ERP fora) — reversão: o commit.
4. **Ferramenta `ver_fretes`** (muda) e a regra nova, ao lado da regra FRETE, só com a chave ligada:
   conferir a lista quando o transportador fala de carga nossa; bateu, confirmar rota, data, produto
   e peso e oferecer o botão de Fretes; não bateu, dizer que não está aberta agora e oferecer o botão;
   nunca cliente nem valor; cópia com mais de 10 min = "não consigo conferir agora" e o botão. —
   verificação: testes de que o texto da ferramenta **não contém o valor ANTT**, de que a ferramenta
   não é oferecida com a chave desligada nem no modo carteira, e da cópia velha — reversão: o commit.
5. **`scripts\olivia.py ligar-fretes` / `desligar-fretes`**: ligar confere a porta do ERP com o
   segredo das TELAS antes (molde do `ligar-relatorio`). — verificação: `desligar-fretes` tira a
   ferramenta sem restart — reversão: o commit.
6. **R7**: o `faz` do uso `olivia-anonima` em `C:\AxiaSecurity\design\agentes.json` diz que os fretes
   liberados (rota, data, produto, peso; sem valor e sem pessoa) vão ao modelo; `conferir_agentes.py`
   passa. — verificação: o conferidor — reversão: o commit no AxiaSecurity.
7. **Manual** `docs\manuais\olivia.md`, seção *Fretes liberados*. — verificação: o dono liga e
   desliga lendo só o manual — reversão: o commit.
8. **No ar**: commit `#2128` (e `#2128` no AxiaSecurity), push; migração pelo `migracoes.py`;
   restart de recepcionista e telas pela Porta-Ação, com a chave **desligada**.
9. **Prova** (dono): liberar um frete no ERP, `olivia.py ligar-fretes`, e do segundo número
   perguntar como transportador pela rota; a OlivIA confirma rota, data, produto e peso, não diz
   valor, e entrega o botão de Fretes. Depois entregar o #2128.

## O que só você pode fazer
- Rodar `python C:\AxiaAtende\scripts\olivia.py ligar-fretes` em janela elevada (lê o segredo das telas).
- A prova do passo 9 e o Fechar do #2128.
- Mandar ao Benedito o pedido das conversas (etapa 2).

## Riscos de execução identificados
- Passo 3 → a troca é uma transação: interrompida, fica a cópia anterior.
- Passo 8 → restart com a chave desligada: nenhuma conversa muda até o dono ligar.
- A lista nasce vazia: com a chave ligada e nada liberado, a OlivIA diz que a carga não está aberta
  e passa o botão, que é o que faz hoje.

## Linha de abertura da sessão de execução
Executa na própria sessão do #2128. Ler `C:\AxiaAtende\CLAUDE.md`, este plano e a spec ao lado, e
o plano do #2416 no ERP. Chamado #2128; todo commit cita `#2128`, e o primeiro ato depois do
`plano 2128` é `tratar 2128 --status em_andamento`. Não se reabre: cópia a cada minuto, valor
ANTT copiado e calado, sem negociação. Para em *O que só você pode fazer*.
