# Recepção, entrega 2: assunto, quem atendeu, como terminou, sinais, filtros e cartões — plano

**Chamado:** #2284
**Spec:** `docs/specs/2026-12-02-tela-de-recepcao-quem-chamou-quem-atendeu-e-o-que-pede-atencao.md` (D2 a D14)
**Executável pelo agente:** não — executado em sessão, com o dono no teclado (03/12/2026, "vamos rodar todo chamado").

A entrega 1 (D1, commit 21f108b) já está no ar.

## Passos

1. `backend/desfecho.py`: `terminou_bem(c)`, a regra que estava dentro de `olivia.fechar_dia` (currículo, link,
   encerrada, IA confirmou; vaga da OlivIA só com ficha ou currículo; carteira também com a ficha). O vigia passa
   a chamá-la; a conta não muda (D9).
2. `backend/recepcao_linhas.py` (puro, como `fila_envios.py`): assunto (D5, pelo ramo do menu, pela ficha da
   carteira, pelo lead, pela vaga e pela foto), quem atendeu (D6), como terminou (D7, com "em andamento" abaixo de
   30 min), os seis sinais (D8, calculados na hora pela mesma `terminou_bem`), o tipo de pessoa (D4).
3. `rotas_telas.recepcao`: a consulta das conversas traz o que essas funções leem (currículo, ficha da carteira,
   lead, relatório, frase recusada, mensagem que falhou, o ramo do menu, a campanha do envio); `_contatos` põe na
   linha `assunto`, `atendeu`, `terminou`, `pesquisa`, `sinais`, `tipo`, `faixa`, `empresa` e `atendimentos`
   (D2). Os campos de antes continuam (os testes e a janela os usam).
4. `Recepcao.jsx`: colunas Última mensagem, Quem, Assunto, Quem atendeu, Como terminou, Atenção (D3); filtros que
   somam com contagem e busca (D10, D13); quatro cartões, "pedem atenção" liga o filtro (D11); abre em 7 dias
   (D12); a janela, a leitura do cadastro e a máscara ficam (D14).
5. Testes: `test_recepcao_linhas.py` (as regras puras) e o de rota em `test_telas.py`; `test_olivia` (o vigia)
   continua passando. Banco de teste próprio (`axiaatende_teste_2284`).
6. Manual `docs/manuais/recepcao.md` reescrito nas partes que a spec diz que ficam erradas.
7. Build, commit #2284, restart do `axiaatende-backend` e do `axiaatende-recepcionista` pela Porta-Ação (o vigia
   roda no recepcionista), medição pela rota contra o banco real só de leitura.

## Reversão

`git revert` dos commits da entrega 2, build e restart dos dois serviços. Nada no banco.

```pos-entrega
reiniciar=axiaatende-backend,axiaatende-recepcionista
dono=nada alem do restart
```
