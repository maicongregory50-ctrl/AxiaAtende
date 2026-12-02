# Plano — O cliente de várias unidades é reconhecido pelo grupo, e o relatório cobre as unidades do número

**Data:** 2026-12-02
**Chamado:** #2163
**Spec de origem:** docs/specs/2026-12-02-o-cliente-de-varias-unidades-e-reconhecido-pelo-grupo.md
**Status:** APROVADO
**Executável pelo agente:** não -- executado nesta sessão, a pedido do dono ("execução aqui também", 02/12/2026); ligar a chave é da mão dele, depois do #2170.

A spec tem `Os fios que encostam` e `O universo medido`; cada fio é passo abaixo, ou está em Riscos.
Manual legal: não se aplica (a spec diz por quê). Conformidade com a casa: nenhuma linha "muda".

## Passos

1. **A migração 084** — `backend/migracoes/084_grupo_na_agenda.sql` e `_VOLTA.sql`: na `atendimento.agenda`,
   `grupo text NOT NULL DEFAULT ''`, `grupo_nome text NOT NULL DEFAULT ''`, `grupo_unidades integer NOT NULL
   DEFAULT 0` e `ativo boolean` (NULL = o ERP não disse, vale como ativo); no CHECK de
   `relatorios_pedidos.estado`, o estado `fora_do_cadastro` (o ERP disse que o número não está em nenhuma
   unidade, D3 do #2170); o ajuste `olivia.reconhece_grupo` = `false`. Conferência dentro da transação.
   — verificação: `tests/test_migracoes.py` verde no banco de teste próprio. — reversão: a `_VOLTA`.
2. **A agenda grava o grupo** (D8) — `backend/agenda.py` (`atualizar`): os quatro campos quando vierem; sem
   eles, vazio/0/NULL. — verificação: teste com e sem os campos. — reversão: o commit.
3. **Quem é reconhecido pelo grupo** (D1, D2, D3, D9) — `backend/interesse.py`: `AJUSTE_GRUPO`,
   `reconhece_grupo(con)`; em `do_cadastro`, com a chave ligada e os cadastros de cliente do número TODOS com o
   mesmo `grupo` não vazio: `nome` = `grupo_nome` (ou o nome do menor código), `erp_codigo` = o menor código
   ativo, mais `grupo` e `unidades` (os nomes, por código). Grupos diferentes, grupo vazio ou chave desligada:
   como hoje. — verificação: testes dos três casos e da chave desligada. — reversão: o commit.
4. **O que a OlivIA sabe** (D4) — `backend/olivia.py` (`_fatos_do_cadastro`): "Cadastro: <grupo> (fala por N
   unidades)"; a descrição da ferramenta diz "das unidades em que o número dele está cadastrado". — verificação:
   teste dos fatos. — reversão: o commit.
5. **A ficha** (D7) — `backend/interesse.py` (`_quem`): "<grupo> (N unidades; código c)" e, até cinco, os
   nomes das unidades; "cadastro não identificado" fica para grupos diferentes. — verificação: teste da ficha e
   da linha fora da janela. — reversão: o commit.
6. **O relatório cobre as unidades do número** (D5, D6, D10) — `backend/relatorio_erp.py` e `backend/erp.py`:
   `codigo_do_relatorio` aceita o número reconhecido pelo grupo (mesma regra do passo 3; o boletim mantém o
   código do envio); `erp.relatorio_de_produtos(..., numero=None)` manda `?numero=` quando a chave está ligada;
   o 404 que diz que o número não está no grupo vira `fora_do_cadastro` na hora, sem nova tentativa, com a
   linha fixa já aprovada de "não foi possível" ao cliente e "pedido; não enviado: o número não está no
   cadastro das unidades" na ficha. Chave desligada: sem número, como hoje. — verificação: testes do pedido com
   e sem a chave, do 404 do número e do boletim. — reversão: o commit.
7. **A chave** (D9) — `scripts/olivia.py`: `ligar-grupo | desligar-grupo`; `ligar-grupo` recusa se a agenda não
   tem nenhuma linha com grupo (o ERP sem o #2170) ou se a porta do relatório não responde; a linha no estado; o
   `/saude` do recepcionista (`backend/recepcionista.py`) diz `olivia_grupo`. — verificação: teste do script e do `/saude`. —
   reversão: o commit.
8. **A bateria inteira** — `AXIAATENDE_BANCO_TESTE=axiaatende_teste_2163`. — verificação: verde, ou a falha
   alheia conferida em `reference_achados_sem_chamado`. — reversão: nada.
9. **O manual** — `docs/manuais/olivia.md`: a seção da spec, e caçar a frase "o número em mais de um cadastro
   não recebe a oferta" e o "do grupo inteiro" do relatório, que passam a valer só como a spec diz; a linha do
   índice já existe (conferir). — verificação: o caminho comum lido sem pergunta. — reversão: o commit.
10. **Commit e restart** — commit `[axiaatende] #2163`, push; reiniciar `axiaatende-backend` e
    `axiaatende-recepcionista` pela Porta-Ação (a 084 entra ao subir). — verificação: `/saude` com
    `084_grupo_na_agenda.sql` e `reconhece_grupo: false`; agenda relida sem erro. — reversão: a do ROLLBACK_PLAN.
11. **A entrega** — `entregar 2163 --devolucao`: o que mudou, que a chave está desligada até o #2170 subir, e o
    comando para ligar. — verificação: o dono liga sem perguntar. — reversão: reabrir.

## O que só você pode fazer

Depois do #2170 no ar (a agenda passa a trazer o grupo e a porta aceita o número), e da leitura das 06:00 do
dia seguinte, ou de um restart das telas:

Em janela elevada:

```
cd C:\AxiaAtende
$env:AXIAATENDE_AMBIENTE = 'producao'; $env:AXIAATENDE_PROCESSO = 'recepcionista'
.\.venv\Scripts\python.exe scripts\olivia.py ligar-grupo
```

Desligar, na hora: `python scripts\olivia.py desligar-grupo`.

## Riscos de execução identificados

- Passo 10 interrompido entre os dois restarts: as duas pontas leem a mesma migração; com a chave desligada o
  comportamento é o de hoje nos dois. Seguro.
- A frase do 404 do número depende do #2170: o atendimento reconhece "número" no `detail`. Se o ERP subir com
  outra frase, o pedido cai nas três tentativas e em `falhou` (o cliente ouve a mesma linha). Conferir na
  ligação.
- O PDF de 19 unidades (não medido): limite da Meta para documento é 100 MB; não é risco real.
- A agenda tem até um dia de atraso para o reconhecimento; o relatório não (o ERP resolve na hora, D6).

## Linha de abertura da sessão de execução

Executado nesta mesma sessão, a pedido do dono. Chamado #2163; todo commit cita `#2163`, e o primeiro ato é
`tratar 2163 --status em_andamento`. Não se reabrem D1 a D10. O que vai para a tela está no
`PADRAO-TRABALHO.md` §1.
