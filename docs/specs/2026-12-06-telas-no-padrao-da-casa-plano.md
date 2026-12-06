# Plano — Telas do AxiaAtende no padrão da casa
**Data:** 2026-12-06
**Chamado:** #2432
**Spec de origem:** docs/specs/2026-12-06-telas-no-padrao-da-casa.md
**Status:** APROVADO
**Executável pelo agente:** não

## Passos
1. Kit em `frontend/src/components/ui/` e o bloco de botões no `estilo.css` com as cores do Atende (D1). Verificação:
   build.
2. Os 27 botões nas classes do padrão e os ícones no lugar dos caracteres (D2). Verificação: `conferir_botoes --src`
   em 0.
3. Menu, tema e sair pelo `<Icone>`; `lucide-react` fora do `package.json` (D3). Verificação: `conferir_icones --src`
   em 0.
4. Guias de Envios pela `Abas`; dias e menu com peso fixo (D4). Verificação: `conferir_abas --src` em 0.
5. Regras antigas fora do CSS (D5); `npm run build`. Verificação: build e o dist novo.
6. Entregar o #2432.

## O que só você pode fazer
Olhar as telas do Atende (127.0.0.1:8009) e o Fechar.

## Riscos de execução identificados
Só tela; o revert volta.

## Linha de abertura da sessão de execução
Executado na mesma sessão que o desenhou, a pedido do dono.
