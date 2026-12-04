# A OlivIA lê os fretes liberados (etapa 1: confirmar a carga e passar ao setor de Fretes)
**Data:** 2026-12-04
**Chamado:** #2128
**Status:** APROVADO

A porta do ERP, o botão **Liberar para carga** e o valor base ANTT são a metade do ERP:
`C:\AxiaGestao\docs\specs\2026-12-04-fretes-liberar-para-carga-e-valor-antt.md`.

## Contexto

Transportadores chamam no WhatsApp da empresa falando de um frete nosso que viram no Fretebras
(conversas 390 e 392, 30/11). Hoje a OlivIA não sabe de frete nenhum: a regra FRETE de `olivia.py`
(30/11) só separa quem fala de uma carga nossa (vai ao setor de Fretes pelo botão) de quem prospecta
(ouve "sem demanda aberta"), e a REGRA_DE_QUEM_ATENDE confirma que quem cuida de fretes é o Benedito.

Pedido do dono (04/12/2026): *"precisamos dar uma consulta ativa, já temos um relatório de vendas de
cliente trocado pelos sistemas, vamos ver o molde, somente leitura, na hora"*, sem pesquisa de preços
agora.

**O molde e o limite dele.** No relatório de produtos (#2147), o recepcionista, que a internet
alcança, **não lê o ERP** (`erp.py`: "o recepcionista ... nunca carrega este segredo"; #971): grava
um pedido, e as TELAS, a cada minuto, buscam no ERP. Para frete a pergunta é de conversa ("tem carga
de Buri pra Cunha Porã?"), então o molde vira **cópia**: as telas copiam do ERP, a cada minuto, a
lista dos fretes liberados para o banco do atendimento, e a OlivIA lê a cópia na hora, pela
ferramenta `ver_fretes`, no molde da `ver_vagas`.

## Os fios que encostam

**Quem escreve a tabela nova `atendimento.fretes_liberados`:** só as TELAS (`fretes_erp.volta`), que
trocam a lista inteira numa transação a cada minuto. **Quem lê:** só a ferramenta `ver_fretes` do
recepcionista. Ninguém mais.

**Quem lê para decidir na conversa:** a regra FRETE (`REGRA_DO_FORNECEDOR_FILTRADO`) e a
REGRA_DE_QUEM_ATENDE continuam valendo; a regra nova só acrescenta o passo de conferir a lista antes
do botão. O filtro de fornecedor (`olivia.filtra_fornecedor`) não muda: a transportadora que se
apresenta continua ouvindo "sem demanda aberta".

**Quem volta depois:** a cópia seguinte. Frete que ganhou frota, foi finalizado, cancelado ou teve a
liberação retirada no ERP some da cópia em até 1 minuto. Se o ERP não responde, a cópia antiga fica,
com a hora; a ferramenta não usa cópia com mais de 10 minutos.

**A porta do ERP** (agente ATENDIMENTO) ganha a atividade LOG.OFR, só leitura. O token é o mesmo
que as telas já usam para LOG.CTE e CRM.REL.

## O universo medido

- ERP, 04/12: 9 fretes; 1 aberto e sem frota (FRT-2026-0189); **nenhum liberado** (a marca não
  existe ainda). A lista da OlivIA nasce vazia e só enche quando o Benedito liberar.
- Conversas de transportador falando de carga nossa: 2 em 30/11 (390, 392); 1 prospectando (395).
- Ajustes da OlivIA no banco: a chave nova `olivia.ve_fretes` não existe; ausente = desligada.

## Conformidade com o Manual legal

Não se aplica: nenhum imposto, código fiscal ou texto legal.

## Conformidade com a casa

- **R7 (agentes de IA): muda.** O uso `olivia-anonima` em `C:\AxiaSecurity\design\agentes.json`
  passa a mandar ao modelo os fretes liberados: cidades de origem, paradas e destino, data,
  distância, produto e peso. É dado da empresa, sem pessoa e sem valor; a classe do uso (3) não
  sobe. O valor ANTT **não vai ao modelo** na etapa 1 (fica na cópia, fora do texto da ferramenta).
  Passo próprio no plano: o `faz` do uso e a política dizem isso.
- **R3 (segredo): conforme.** Trecho lido: *"Segredo é legível só por quem executa"*. O token do
  agente continua só com as TELAS; o recepcionista não ganha segredo, só lê uma tabela do próprio
  banco (#971).

## Decisão

Decisões do dono (04/12/2026):
1. **Até 1 minuto de atraso é razoável**: cópia das telas a cada minuto.
2. **Liberado é marca no ERP** (metade do ERP); só o liberado e sem frota chega à OlivIA.
3. **A OlivIA lê o valor ANTT, mas não fala dele na etapa 1**: o valor é copiado (o degrau fica
   pronto), e a ferramenta não o põe no texto que vai ao modelo.
4. **Sem pesquisa de preço** nesta etapa.

O que a OlivIA faz com a lista (etapa 1): quando o transportador fala de uma carga nossa, chama
`ver_fretes`. Se a rota bate com um frete liberado, confirma em uma frase que a carga existe e diz
rota, data, produto e peso; depois oferece o botão do setor de Fretes. Se não bate, diz que essa
carga não está aberta agora e oferece o botão do mesmo jeito (quem decide é o Benedito). Nunca diz
cliente, valor, nem negocia. A calibração da negociação vem na etapa 2, com as conversas que o
Benedito vai mandar ao dono.

## Lançar manual

Não se aplica: a cópia não é tela de lançamento. O lançamento manual é o próprio ERP (o Benedito
libera ou retira na tela Fretes); sem o ERP, a OlivIA faz o que faz hoje (botão do setor).

## Escopo desta etapa

**Dentro:**
1. Migração 087: `atendimento.fretes_liberados` (número, origem, paradas, destino, data do frete,
   distância, produtos, peso em kg, valor ANTT, liberado em, copiado em), e a `_VOLTA`.
2. `backend/fretes_erp.py`: `volta` (busca `GET /logistica/agente/fretes-liberados`, troca a lista
   numa transação) e `laco` nas TELAS, a cada minuto, **só com `olivia.ve_fretes` ligada**; o
   cliente em `erp.py`.
3. Ferramenta `ver_fretes` (muda) na conversa de quem é de fora, só com a chave ligada; texto sem
   valor; cópia com mais de 10 minutos = "não consigo conferir agora" e o botão.
4. Regra nova na instrução (junto da regra FRETE) e o teste que prova que o valor ANTT não aparece
   no texto da ferramenta.
5. `scripts\olivia.py ligar-fretes` / `desligar-fretes` (confere a porta do ERP antes de ligar).
6. `agentes.json` e a política (R7), e o manual `docs\manuais\olivia.md`.

**Fora:** falar ou negociar valor; pesquisa de preço; ficha nova ao Benedito (o botão do setor
continua); oferecer frete a quem prospecta; Fretebras; a carteira (modo carteira não muda).

## Impacto em produção

Migração no banco do atendimento; restart de recepcionista e telas. Com a chave desligada nada muda
na conversa. Ligada, a OlivIA ganha uma ferramenta e uma regra.

## ROLLBACK_PLAN

1. `scripts\olivia.py desligar-fretes`: a ferramenta some e a cópia para, sem restart.
2. Reverter o commit e reiniciar recepcionista e telas.
3. Aplicar `087_..._VOLTA.sql` (apaga a cópia; nada mais depende dela).

## Manual de uso

Em `docs\manuais\olivia.md`, seção **Fretes liberados**: o que a OlivIA confirma (rota, data,
produto, peso), o que nunca diz (cliente, valor), que a lista vem do botão **Liberar para carga** da
tela Fretes do ERP com até 1 minuto de atraso, e como ligar e desligar (`olivia.py ligar-fretes`).

## Próximo passo

/writing-plans
