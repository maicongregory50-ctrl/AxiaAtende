# Plano — A OlivIA colhe a proposta de frete (etapa 2 do #2128)
**Data:** 2026-12-04
**Chamado:** #2128
**Spec de origem:** docs/specs/2026-12-04-olivia-colhe-a-proposta-de-frete.md
**Status:** APROVADO
**Executável pelo agente:** não — roda na sessão do #2128, com o dono, depois do #2423 no ar.

Manual legal: não se aplica. Conformidade com a casa: R7 **muda** (passo 7); R3 conforme.

## Passos
1. **Migração 088** `088_propostas_frete.sql` (+ `_VOLTA`): `atendimento.propostas_frete` (uma por conversa e
   frete) e a chave `olivia.proposta_frete` (nasce desligada). — verificação: aplicada no banco de teste —
   reversão: `_VOLTA`.
2. **A cópia e o texto** (`fretes_erp.py`, migração 088 acrescenta as colunas da carga em números na cópia):
   a referência curta ("carga 189"), entregas, bags/paletes, granel, caminhão; sem os campos novos, o texto da
   etapa 1. — verificação: testes (a referência passa no filtro de saída; o valor ANTT continua fora) —
   reversão: o commit.
3. **`backend/proposta_frete.py`**: `texto_da_ficha`, `linha_da_ficha`, `mandar` ao destino da folha `fretes`
   (janela de 24 h: texto; fora dela, o modelo `olivia_resumo`), no molde de `lead.py`. — verificação: testes
   com saída falsa (na janela, fora dela, sem destino, destino = a própria pessoa) — reversão: o commit.
4. **A ferramenta e a regra** (`olivia.py`): `anotar_proposta_frete` (enum das referências da cópia; campos
   nome, empresa, valor pedido, caminhão, quando, observação), a regra da coleta, e a exceção do filtro de
   fornecedor para quem procura carga — tudo só com `olivia.proposta_frete` ligada. — verificação: testes de
   conversa (procura carga com lista vazia: "não há carga" e encerra; com carga: apresenta, colhe, a ficha sai e
   a fala não tem valor; quem oferece embalagem continua no filtro; desligada, nada muda) — reversão: o commit.
5. **Boletim do dia**: a linha das propostas de frete. — verificação: teste do boletim — reversão: o commit.
6. **`scripts\olivia.py ligar-proposta-frete` / `desligar-proposta-frete`** (ligar exige `olivia.ve_fretes`
   ligada). — verificação: desligar tira a ferramenta sem restart — reversão: o commit.
7. **R7**: `agentes.json`, o `faz` do `olivia-anonima` (a coleta da proposta, a ficha ao destino de Fretes, o
   valor só na entrada da ferramenta). — verificação: `conferir_agentes.py` — reversão: o commit no AxiaSecurity.
8. **Manual** `docs\manuais\olivia.md`, seção *A proposta de frete*. — verificação: o dono liga e lê a ficha
   de exemplo sem perguntar nada — reversão: o commit.
9. **No ar**: bateria do AxiaAtende, commit `#2128`, push; restart de telas e recepcionista pela Porta-Ação
   com a chave desligada.
10. **Prova** (dono): `ligar-proposta-frete`; do segundo número, "tem carga pra bitruck?", escolher uma carga,
    pedir um valor; a ficha chega ao Benedito com o valor e a fala dela não tem valor. Depois entregar o #2128.

## O que só você pode fazer
- `python scripts\olivia.py ligar-fretes` e `ligar-proposta-frete` em janela elevada.
- Liberar um frete real e a prova do passo 10; avisar o Benedito de que as fichas vão começar a chegar.
- Fechar o #2128.

## Riscos de execução identificados
- Passo 4 → a exceção do filtro pode pegar quem oferece outra coisa e cita "carga": o teste do passo 4 cobre;
  se escapar na prova, `desligar-proposta-frete` volta ao filtro na hora.
- Passo 9 → restart com a chave desligada: nenhuma conversa muda até o dono ligar.

## Linha de abertura da sessão de execução
Executa na sessão do #2128. Ler `C:\AxiaAtende\CLAUDE.md`, este plano e a spec ao lado, e o plano do #2423.
Chamado #2128; todo commit cita `#2128`. Não se reabre: ela só colhe (não oferece valor), a proposta vai como
ficha no WhatsApp do Benedito (não no ERP), sem carga = "não há carga" e encerra. Para em *O que só você pode
fazer*.
