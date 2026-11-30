# Plano — material personalizado: a primeira arte na mensagem, as demais num toque

**Chamado:** #1620
**Data:** 30/11/2026
**Spec:** `docs/specs/2026-11-30-material-personalizado-a-primeira-arte-na-mensagem.md` (APROVADA)
**Executável pelo agente:** não -- executado em sessão, com o dono no teclado (o PLANEJADOR não lê este projeto, e os passos 9 a 11 são da mão do dono).

## Antes de começar

- `tratar 1620 --status em_andamento` é o primeiro ato. `git status`: arquivo modificado que não é
  seu é de outra sessão.
- `pg_isready -p 5437`; pytest com `-p no:cacheprovider --basetemp=C:/Temp/<único>`. Os testes
  recriam o banco a cada caso: duas sessões rodando pytest ao mesmo tempo dão erro de esquema.
- Commit nomeando os arquivos; todo commit cita `#1620`.
- Este plano sobe **antes** do plano do #1621 (AxiaMarketing), que pede o modelo que este cadastra.

## Passos

**1. A migração 079** — `backend/migracoes/079_material_personalizado.sql` e `_VOLTA.sql`.
- Leia a definição de hoje das constraints `modelos_uso`, `modelos_botao`, `modelos_botao_do_uso`,
  `modelos_variaveis` e a que liga categoria e uso (`pg_get_constraintdef`, no banco de teste depois
  das migrações) e **repita cada lista inteira** com o valor novo, como a 076 faz.
- Valores novos: uso `personalizado` e `personalizado_unico` (categoria MARKETING, como `convite` e
  `direta`); botão `receber_demais`; fonte de variável `quem_atende`; par de uso e botão:
  `personalizado` com `receber_demais`, `personalizado_unico` com `nenhum`.
- Duas linhas em `atendimento.modelos`, as duas com `cabecalho_imagem = true` e
  `variaveis = ARRAY['primeiro_nome', 'quem_atende']`:
  - `material_personalizado` (uso `personalizado`, botão `receber_demais`): *Olá, {{1}}! O seu
    material personalizado chegou, preparado com o apoio de {{2}}. Veja como ficou a primeira arte.
    Toque em "Receber as demais" e mandamos as outras aqui na conversa.*
  - `material_personalizado_arte_unica` (uso `personalizado_unico`, botão `nenhum`): *Olá, {{1}}! O
    seu material personalizado chegou, preparado com o apoio de {{2}}. Esta é a arte, pronta para uso.*
- A chave `material.personalizado` em `atendimento.ajustes`, valor `false`.
- Um bloco `DO $$` no fim que confere as duas linhas e a chave, como na 076.
- A `_VOLTA`: recusa (`RAISE EXCEPTION`) se algum `envios.modelo` for um dos dois; senão apaga as
  duas linhas e a chave e devolve as constraints à lista de antes.
- Verificação: `python -m pytest tests/test_migracoes.py` (ou o teste que roda ida e volta das
  migrações neste projeto) verde. Reversão: a `_VOLTA`.

**2. O pedido** — `backend/envio.py`, `receber_pedido`: o tipo `material` aceita modelo de uso
`convite`, `personalizado` ou `personalizado_unico` (hoje `USO_DO_TIPO` aceita um uso por tipo). Nada
mais muda na classificação: `recusou_antes`, `ja_recebeu`, `sem_responsavel` valem igual.
- Verificação: teste do pedido com o modelo novo grava o envio; com modelo de uso `direta` em tipo
  `material` continua recusado.

**3. A mensagem paga** — `backend/envio.py`:
- `mandar_lotes`: se o modelo do envio é de uso `personalizado*` e a chave `material.personalizado`
  está desligada, o modelo da vez é `pecas_da_revenda` (o convite de hoje, sem mudar a linha do
  envio). Ligada: `material_personalizado`, ou `material_personalizado_arte_unica` quando a linha
  tem uma arte só.
- `_mensagem`: a fonte `quem_atende` = `nome_de_quem_atende(d["responsavel_nome"])`; o botão
  `receber_demais` leva **uma** carga, `envio:<id>:quero`.
- `_mandar_um`: quando o modelo da vez é de uso `personalizado*`, grava `imagens_total` = o número de
  artes e `imagens_enviadas = 1` (a mensagem paga já levou a primeira). Com o convite, como hoje.
- O cabeçalho é `d["capa"] or e["capa"]`, que o pedido manda igual à primeira de `imagens`. Confira
  isso no teste: se a capa não for `imagens[0]`, a linha vai com `imagens_enviadas = 0` e nada é pulado.
- Verificação: teste com 3 artes: uma mensagem de modelo com a primeira no cabeçalho, um botão,
  `imagens_enviadas = 1` e `imagens_total = 3`; o toque `quero` manda a 2ª e a 3ª e grava o aceite;
  com a chave desligada sai o convite de dois botões e `imagens_enviadas = 0`; com 1 arte sai o
  modelo sem botão e nada fica pendente.

**4. A soltura por texto** — `backend/envio.py`:
- `mandar_imagens_pendentes`: além de `resposta = 'quero' OR sem_convite`, vale a linha cujo envio é
  de modelo de uso `personalizado` com `resposta_em` dentro de 24 h, qualquer que seja a resposta.
- `tratar_texto_de_convidado`: já grava `resposta = 'texto'` e `resposta_em` em quem escreveu dentro
  de 24 h do envio; para o material personalizado isso passa a soltar as artes (pela condição acima).
- Um método novo, `reabrir_material(con, numero, agora)`: para as linhas de material personalizado
  daquele número com artes pendentes, mandadas há menos de 30 dias (`PORTAO_DIAS`) e com a janela
  fechada, grava `resposta_em = agora` (e `resposta = 'texto'` se estava nula). `motor.tratar` o
  chama para toda mensagem que chega de uma pessoa (texto, toque, foto, áudio), antes de decidir o
  caminho. Não manda nada: quem manda é `mandar_imagens_pendentes`, no minuto.
- Verificação: testes: (a) escreveu "obrigado" 10 min depois, as demais saem; (b) não reagiu e
  escreveu 3 dias depois, as demais saem; (c) 31 dias depois, não saem; (d) a linha de convite antigo
  sem toque continua sem mandar nada quando a pessoa escreve.

**5. A Meta** — `backend/modelos_meta.py`: `BOTAO_RECEBER = "Receber as demais"` (17 caracteres, o
limite é 25), o ramo `receber_demais` em `componentes` (um QUICK_REPLY), e o exemplo `quem_atende`
em `EXEMPLOS`.
- Verificação: teste de `componentes` para os dois modelos (cabeçalho de imagem, corpo com dois
  exemplos, um botão num e nenhum no outro).

**6. A chave** — `scripts/material.py ver|ligar|desligar`: mostra e troca `material.personalizado`,
sem restart, no molde de `scripts/olivia.py`. `ligar` **recusa** enquanto `material_personalizado`
não estiver APROVADO na Meta (pergunta à Meta pelo mesmo caminho de `modelos_meta --ver`; sem
conseguir perguntar, recusa e diz por quê).
- Verificação: teste da recusa e da troca.

**7. A tela Envios** — `backend/rotas_telas.py` e `frontend/src/Envios.jsx`: a linha de material
personalizado mostra as artes sempre (`1 de 3`), mesmo sem resposta, e o rótulo diz "material", não
"convite". Build do frontend.
- Verificação: abrir `http://127.0.0.1:8009` no servidor com um envio de teste; teste da rota.

**8. O manual** — `docs/manuais/envios.md` (os dois tipos; o material personalizado; os sinais da
spec, seção *Manual de uso*; como desligar) e `docs/manuais/INDICE.md`. O `CLAUDE.md` deste projeto:
a função 2 ("O envio à carteira") ganha uma frase sobre o material personalizado.

**9. No ar** — bateria inteira verde; commit; push; restart do `axiaatende-recepcionista` e do
`axiaatende-backend` pela Porta-Ação. A 079 entra no restart.
- Verificação: `http://127.0.0.1:8008/saude`; `scripts\material.py ver` diz desligada; um pedido de
  material antigo (`pecas_da_revenda`) continua saindo como antes.

**10. Propor os modelos à Meta** `[SÓ O DONO]` — janela elevada, produção:
`python -m backend.modelos_meta --propor --so material_personalizado --imagem <uma arte de revenda>`
e o mesmo para `material_personalizado_arte_unica`. Categoria Marketing. Se a Meta recusar, não se
reenvia daqui: volta ao desenho.

**11. A prova no número do dono** `[SÓ O DONO]` — depois de a Meta aprovar e do #1621 no ar:
`scripts\material.py ligar`; `scripts\prova_do_envio.py --modelo material_personalizado` com 3 artes
de uma revenda, para o número do dono, sem janela aberta (o dono não escreve ao número nas 24 h
anteriores, ou usa um segundo aparelho).
- O que olhar: a primeira arte aparece inteira ao tocar na foto e dá para salvar; o texto cita o
  representante; o toque em "Receber as demais" traz a 2ª e a 3ª; a tela Envios mostra 1 de 3 e
  depois 3 de 3. Repetir sem tocar e escrever "obrigado": as demais saem.

**12. A primeira revenda e a devolução** — o próximo material aprovado no AxiaMarketing sai pelo
modelo novo. Conferir na tela Envios e devolver o chamado com o que a prova mostrou.

```pos-entrega
dono=propor os dois modelos novos à Meta em janela elevada (passo 10) e aguardar a aprovação
dono=ligar a chave e fazer a prova no próprio número, sem janela aberta (passo 11)
dono=conferir na tela Envios o primeiro material de revenda que sair pelo modelo novo (passo 12)
```

## Riscos de execução

- **A Meta pode recusar ou reclassificar o modelo.** A regra da casa é não insistir: volta ao desenho.
- **O limite de marketing por pessoa (131049)** pode barrar a mensagem paga de uma revenda. A linha
  fica `falhou`, nada é cobrado, e nada sai de novo sozinho. Está fora do escopo tratar.
- **A miniatura do cabeçalho pode aparecer cortada na conversa.** A foto abre inteira no toque
  (anotado na 044 para botões de resposta rápida). A prova do passo 11 confirma antes de qualquer revenda.
- **`reabrir_material` roda em toda mensagem que chega.** É uma consulta por número com índice em
  `whatsapp`; confira o plano da consulta no banco de teste.
- **A capa diferente da primeira arte** faria a primeira arte ser pulada: o passo 3 trata.
- **Envio já na fila quando a chave ligar:** sai pelo modelo novo, porque a decisão é na hora de
  mandar. É o que se quer; a prova vem antes por isso.
