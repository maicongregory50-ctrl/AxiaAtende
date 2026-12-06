# Telas do AxiaAtende no padrão da casa
**Data:** 2026-12-06
**Chamado:** #2432
**Status:** APROVADO

## Contexto
A skill `/telas` (#2421) e a decisão do dono de 06/12 ("a": a skill vale para todos e leva as peças junto, com a cor
da família de cada programa). A primeira revisão achou no AxiaAtende 11 pontos fora do padrão (botões 4, ícones 7) e,
com o conferidor de abas corrigido, 4 seletores que engordam a escolhida (`.ligado`, `.aberta`, `.ativa`).
Decisões de forma já tomadas: `C:\AxiaGestao\docs\specs\2026-12-04-{botoes,icones,abas}-padrao.md`.

## Os fios que encostam
- **Telas:** `frontend/src` (App, Custos, Destinos, Entrar, Envios, EnviosClientes, Recepcao), 27 botões; o CSS em
  `estilo.css` (base comum, com regras de telas que não existem aqui) e `atende.css`; cores em `tokens.css` (`--at-*`).
- **Quem publica:** `npm run build` grava `frontend/dist`, que o backend (127.0.0.1:8009) serve como arquivo; não há
  restart. Nenhum backend muda.
- **Outra sessão** tem alterações não commitadas no backend do Atende (OlivIA); esta etapa não toca o backend.

## O universo medido
27 `<button>` em 7 telas; classes `primario` (1), `primario pequeno` (3), `secundario` (~8), `fantasma pequeno` (5),
`perigo pequeno` (1 + 2 alternando), `pequeno` (1), `link` (2), `guia` (abas), `dia` (dias da semana); `lucide-react`
só em `App.jsx` (menu, tema, sair).

## Conformidade com o Manual legal
não se aplica: padrão visual.

## Conformidade com a casa
não se aplica: nenhum segredo, serviço, agente ou dado novo; o Atende continua preso a 127.0.0.1.

## Decisão
- **D1** O kit do ERP vem para `frontend/src/components/ui/`: `icones/` (o Sólido), `Botao.jsx` e `Abas.jsx` (o `Link`
  vira `<a>`, sem roteador), e o bloco de botões no CSS com as variáveis ligadas às cores do Atende (verde do padrão =
  o violeta primário do Atende; perigo = `--at-erro`). Acento dos ícones = `--at-lilas`.
- **D2** Os 27 botões passam às classes do padrão (`btn btn-verde|contorno|texto|perigo`, `btn-compacto`); o perigo
  na tela é contorno vermelho; `+ Pessoa`, `← Voltar`, `←/→` do mês e o `✕` viram o ícone.
- **D3** O menu, o tema (sol e a lua nova do Sólido) e o Sair pelo `<Icone>`; `lucide-react` sai do projeto.
- **D4** As guias de Envios pela peça `Abas`; os dias da semana e o item do menu com o peso fixo.
- **D5** As regras de botão antigas (`primario`, `secundario`, `fantasma`, `pequeno`) saem do CSS quando não houver uso.

## Lançar manual
não se aplica: padrão visual.

## Escopo desta etapa
Dentro: D1 a D5 e os três conferidores em 0 com `--src C:\AxiaAtende\frontend\src`. Fora: o backend; o texto das telas.

## Impacto em produção
Só o `frontend/dist` do Atende; sem restart.

## ROLLBACK_PLAN
1. `git revert` do commit. 2. `npm run build`.

## Manual de uso
Nenhum manual de tela do Atende muda de texto (os rótulos ficam); `docs/manuais` não cita botão por emoji.

## Próximo passo
/writing-plans
