# Plano — a OlivIA oferece o relatório de produtos, e o sistema envia o PDF

**Chamado:** #2147
**Data:** 01/12/2026
**Spec:** `docs/specs/2026-12-01-olivia-envia-o-relatorio-de-produtos-ao-cliente.md` (APROVADA)
**Executável pelo agente:** não -- executado em sessão, com o dono no teclado (o PLANEJADOR não lê este projeto, e a prova do passo 10 é da mão do dono).

## Antes de começar

- `tratar 2147 --status em_andamento` é o primeiro ato. `git status`: arquivo modificado que não é seu
  é de outra sessão; não reinicie o recepcionista com trabalho não comitado de outra sessão na pasta.
- `pg_isready -p 5437`; pytest com `-p no:cacheprovider --basetemp=C:/Temp/<único>`.
- Commit nomeando os arquivos; todo commit cita `#2147`.
- **O contrato com o ERP** está na spec dele: `C:\AxiaGestao\docs\specs\2026-12-01-porta-do-relatorio-de-produtos-para-o-atendimento.md`.
  Este plano pode subir antes da porta, com a chave desligada; os testes usam um ERP de mentira. A
  chave só liga com a porta no ar.
- O molde é o termo de reprovação: leia `backend/termo_erp.py` inteiro e as funções `termos_reprovacao`,
  `termo_pdf` e `estado_do_termo` de `backend/erp.py` antes de escrever.

## Passos

**1. A migração** — a próxima livre em `backend/migracoes` (a 083, se nenhuma outra sessão a tomou), com `_VOLTA`.
- Tabela `atendimento.relatorios_pedidos`: `id`, `conversa_id`, `interesse_id` (nulo), `erp_codigo`,
  `cliente_nome`, `numero` (o WhatsApp de quem pediu), `pedido_em`, `estado` (`pedido`, `pronto`,
  `enviado`, `sem_compra`, `falhou`, `expirou`, com CHECK), `tentativas`, `arquivo`, `pronto_em`,
  `enviado_em`, `wamid`, `erro`, `devolvido_em` (o ERP soube). Índice por `numero, pedido_em`.
- `atendimento.interesses`: `relatorio` (texto, vazio por padrão): o que a ficha diz do relatório.
- A chave `olivia.envia_relatorio` em `atendimento.ajustes`, valor `false`.
- Bloco `DO $$` de conferência; a `_VOLTA` tira tudo.
- Verificação: o teste de ida e volta das migrações, verde.

**2. O cliente da porta** — `backend/erp.py`: `relatorio_de_produtos(cfg, token, erp_codigo)` devolve
`("pdf", bytes)`, `("sem_compra", None)` ou levanta `ErpIndisponivel`; `relatorio_enviado(cfg, token,
…)` devolve ao ERP o envio. As rotas e os campos são os da spec do ERP. Sem o segredo, nem tenta.
- Verificação: testes com respostas de mentira (200 com PDF, a resposta de "sem compra", 403, 5xx,
  tempo esgotado).

**3. A ferramenta** — `backend/olivia.py`, modo carteira:
- `ferramentas_da_carteira` oferece `enviar_relatorio_de_produtos` só com a chave ligada **e**
  `erp_codigo` do cliente da conversa preenchido (um cadastro só).
- `_executar_da_carteira`: grava a linha em `relatorios_pedidos` (estado `pedido`) e responde ao
  modelo que o arquivo chega na conversa em instantes. Se o número já tem pedido `enviado` nas últimas
  24 h: responde que o relatório de hoje já foi enviado, sem gravar. Se há um `pedido` ou `pronto` em
  curso: responde que já está a caminho.
- A ferramenta é das que não mandam nada à pessoa (`FERRAMENTAS_MUDAS`): a fala dela espera o resultado.
- Verificação: testes pelo caminho real: aceita → uma linha `pedido`; segunda vez no mesmo dia → nada
  novo; número em dois cadastros → a ferramenta não está na lista; chave desligada → idem.

**4. A instrução** — `instrucao_da_carteira`, só com a chave ligada: a regra da oferta (D1 da spec:
quando, uma vez por conversa, a frase curta, o que dizer depois de pedir, e que ela não lê nem explica
o relatório). A trava de fala: "enviei / mandei / segue o relatório" sem linha `enviado` naquela
conversa é trocada por "O relatório está sendo gerado e chega aqui em instantes." e contada como
frase recusada.
- Verificação: teste da instrução com e sem a chave; teste da trava.

**5. A volta das telas** — módulo novo `backend/relatorio_erp.py`, no molde de `termo_erp.volta`,
chamado no mesmo laço do minuto das telas:
- para cada linha `pedido`: busca o PDF; grava em `envios_pasta\relatorios\<id>-relatorio-de-produtos.pdf`
  e marca `pronto`; "sem compra" marca `sem_compra`; falha soma `tentativas` e, na terceira, marca
  `falhou` com o motivo;
- devolve ao ERP cada `enviado` ainda não devolvido;
- apaga do disco o arquivo de linha `enviado`, e qualquer arquivo com mais de 24 h; marca `expirou` o
  `pedido` ou `pronto` cuja janela fechou.
- Verificação: testes da volta com o ERP de mentira, um por desfecho, e o da limpeza.

**6. O envio** — no recepcionista, na rotina do minuto (`mandar`, como o termo):
- linha `pronto` com a janela de 24 h do número aberta: `saida.documento` com a legenda "Relatório de
  produtos · <cliente_nome>"; grava `enviado`, o `wamid` e a linha em `enviadas` (resumo `relatorio de
  produtos`);
- linha `sem_compra` ou `falhou` ainda não dita: manda a linha fixa de D6 e marca que foi dita;
- em todos os desfechos, atualiza `interesses.relatorio` e chama `interesse.mandar(..., de_novo=True)`
  para a ficha sair atualizada a quem cuida do cliente.
- Verificação: testes: pronto com janela aberta → um documento e a ficha atualizada; janela fechada →
  nada sai e a linha expira; sem compra → a linha fixa, uma vez; a ficha diz o desfecho certo.

**7. A ficha** — `backend/interesse.py`, `texto_da_ficha` e `linha_da_ficha`: a linha "Relatório de
produtos: …" quando `interesses.relatorio` não está vazio. A ficha do boletim sem relatório continua
igual, palavra por palavra.

**8. A chave, a saúde e o vigia** — `scripts/olivia.py ligar-relatorio|desligar-relatorio` (`ligar`
recusa se a porta do ERP não responder a uma chamada de conferência); o `/saude` publica
`olivia_relatorio`; `fechar_dia` conta enviados, sem compra e com erro.

**9. Manuais e política** — `docs/manuais/olivia.md` (o item do cliente da carteira ganha o relatório,
com os sinais da spec e como desligar), `docs/manuais/INDICE.md`; em
`C:\AxiaSecurity\docs\governanca\politica-uso-ia.md`, a frase de que o relatório não vai ao modelo
(commit no AxiaSecurity citando `#2147`).

**10. No ar e a prova** — bateria inteira verde; commit; push; restart dos dois serviços pela
Porta-Ação, com a chave desligada. **Depois de a porta do ERP estar no ar** `[SÓ O DONO]`:
`scripts\olivia.py ligar-relatorio`, e do segundo número do dono:
- "o que eu comprei com vocês ano passado?" → ela oferece o relatório;
- "quero" → ela diz que chega em instantes, e em até dois minutos chega o PDF;
- conferir o PDF contra o da tela (Relacionamento › Análise › Produto por cliente, o mesmo cliente,
  PDF resumido);
- "manda de novo" → ela diz que o de hoje já foi enviado;
- a ficha chega a quem cuida, com "Relatório de produtos: enviado em …", e o envio aparece no
  Relacionamento do cliente, no ERP.

**11. Devolver** — com o que a prova mostrou.

```pos-entrega
dono=ligar a chave só depois de a porta do ERP estar no ar, e fazer a prova do segundo número (passo 10)
dono=comparar o PDF recebido no WhatsApp com o PDF resumido da tela, para o mesmo cliente
```

## Riscos de execução

- **O PDF leva a faixa do cliente e o nome do representante** (decisão do dono: "como o sistema gera").
  Se a primeira prova incomodar, a correção é na porta do ERP, não aqui.
- **O PDF de valores fica minutos no disco.** A limpeza do passo 5 é parte da entrega, não melhoria.
- **A janela pode fechar antes do envio** se o ERP ficar fora por muito tempo: o pedido expira calado.
  A ficha diz "não enviado", e o cliente não ouve nada; é a escolha de não gastar modelo de mensagem.
- **Um minuto de espera** entre o aceite e o arquivo, pela volta das telas. A fala dela diz "em
  instantes", não "agora".
- **Subir com a chave ligada antes da porta do ERP** faz todo pedido virar "não foi possível gerar
  agora": por isso `ligar` confere a porta.
