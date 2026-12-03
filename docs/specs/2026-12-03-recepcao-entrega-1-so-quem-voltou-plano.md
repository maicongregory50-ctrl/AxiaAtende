# Recepção, entrega 1: só aparece quem falou com a gente — plano

**Chamado:** #2284
**Spec:** `docs/specs/2026-12-02-tela-de-recepcao-quem-chamou-quem-atendeu-e-o-que-pede-atencao.md` (D1)
**Executável pelo agente:** não — executado em sessão, com o dono no teclado (03/12/2026).

O dono, 03/12/2026, vendo a tela: *"na recepção o combinado é que começa o registro na volta; contato que
não clicou em saber mais, ou um bom dia, não abriu a janela de 24 h, que é uma interação, não vamos listar"*.
Esta entrega faz só a D1. As outras decisões da spec (colunas, sinais, cartões, filtros) seguem numa
entrega seguinte do mesmo chamado.

## Passos

1. `rotas_telas._contatos`: o número sem atendimento no período e sem nenhuma mensagem útil dele (toque
   de botão, texto, foto, documento) não vira linha. Some quem só recebeu mensagem nossa; o robô (só
   mensagem sem tipo) já saía pela mesma regra.
2. `Recepcao.jsx`: o estado `contato` passa a dizer "mandou mensagem, sem atendimento" (agora só sobra
   quem escreveu ou tocou e não virou atendimento); o subtítulo diz quem aparece.
3. `test_telas.py`: o número que só recebeu mensagem nossa não aparece.
4. Manual `docs/manuais/recepcao.md`: quem aparece e o que a tela não mostra (o envio sem volta é a tela
   de Envios).
5. Testes do que mudou, build do frontend, commit #2284, restart do `axiaatende-backend` pela Porta-Ação.

## Reversão

`git revert` do commit, build do frontend e restart do `axiaatende-backend`.

```pos-entrega
reiniciar=axiaatende-backend
dono=nada alem do restart
```
