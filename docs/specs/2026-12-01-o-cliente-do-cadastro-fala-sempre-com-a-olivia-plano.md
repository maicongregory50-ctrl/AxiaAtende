# Plano — o cliente do cadastro fala sempre com a OlivIA

**Chamado:** #2129
**Data:** 01/12/2026
**Spec:** `docs/specs/2026-12-01-o-cliente-do-cadastro-fala-sempre-com-a-olivia.md` (APROVADA)
**Executável pelo agente:** não -- executado em sessão, com o dono no teclado (o PLANEJADOR não lê este projeto, e os passos 9 a 11 são da mão do dono).

## Antes de começar

- `tratar 2129 --status em_andamento` é o primeiro ato. `git status`: arquivo modificado que não é seu
  é de outra sessão.
- `pg_isready -p 5437`; pytest com `-p no:cacheprovider --basetemp=C:/Temp/<único>`. Os testes recriam
  o banco a cada caso: duas sessões rodando pytest ao mesmo tempo dão erro de esquema.
- Commit nomeando os arquivos; todo commit cita `#2129`.
- **Não reinicie o recepcionista com trabalho não comitado de outra sessão na pasta:** a migração
  entra em produção no arranque.
- Leia `backend/interesse.py` e, em `backend/olivia.py`, `carteira`, `instrucao_da_carteira`,
  `fatos_da_carteira`, `ferramentas_da_carteira` e `_executar_da_carteira` antes de escrever. O modo
  carteira já existe; esta etapa muda **quem entra** e **de onde vem o que ela sabe**.

## Passos

**1. A migração 082** — `backend/migracoes/082_carteira_sempre.sql` e `_VOLTA.sql`.
- `atendimento.interesses`: `destinatario_id` passa a aceitar nulo; colunas novas `erp_codigo`
  (inteiro, nulo), `cliente_nome` (texto), `numero` (texto, o WhatsApp de quem conversou),
  `responsavel_nome`, `responsavel_whatsapp` e `origem` (`boletim` ou `cadastro`, padrão `boletim`,
  com CHECK). CHECK: `origem = 'boletim'` exige `destinatario_id`.
- `atendimento.agenda`: colunas `responsavel_nome`, `responsavel_whatsapp` e `responsavel_canal`,
  texto, padrão vazio.
- A chave `olivia.carteira_sempre` em `atendimento.ajustes`, valor `false`.
- Um bloco `DO $$` no fim que confere as colunas e a chave, como nas últimas migrações.
- A `_VOLTA`: recusa (`RAISE EXCEPTION`) se houver linha de interesse com `destinatario_id` nulo;
  senão tira as colunas e a chave e devolve o `NOT NULL`.
- Verificação: o teste que roda ida e volta das migrações, verde. Reversão: a `_VOLTA`.

**2. A agenda lê o responsável quando ele vier** — `backend/agenda.py`, `atualizar`: grava
`responsavel_nome`, `responsavel_whatsapp` (com `com_nove`) e `responsavel_canal` de cada linha, com
vazio quando o ERP não manda a chave (o ERP de hoje não manda: #2133). `reconhecer` não muda de forma.
- Verificação: teste com a resposta de hoje (sem os campos: grava vazio) e com os campos (grava).

**3. Quem é cliente do cadastro** — `backend/interesse.py`, uma função nova (`do_cadastro(con, wa_id,
agora)`), que devolve o "cliente da conversa" para quem **não** veio pelo boletim, ou `None`:
- o número (com o 9) está na agenda com `cliente` nos papéis de algum cadastro e **sem** `equipe` nem
  `representante` em nenhum cadastro daquele número;
- com um cadastro só: `erp_codigo`, o nome do cadastro, `contato_nome`, `contato_setor`; com mais de
  um: `erp_codigo` nulo e o nome vazio (D4: ela não diz de qual cadastro);
- quem cuida dele (D7), nesta ordem: o responsável da agenda, se preenchido; o da linha de envio mais
  recente daquele número com `responsavel_whatsapp`; senão o destino da folha `carteira.empresa`
  (nome e WhatsApp da tela Destinos), marcado como `canal = 'empresa'`.
- O que ela devolve tem as **mesmas chaves que o resto do modo carteira lê da linha do envio**
  (`nome`, `papel`, `whatsapp`, `erp_codigo`, `cidade`, `uf`, `responsavel_nome`,
  `responsavel_whatsapp`, `culturas`, `imagens`, `imagens_envio`, `imagens_enviadas`, `peca`), com
  vazio onde não há, mais `id = None` e `origem = 'cadastro'`. Assim `fatos_da_carteira`,
  `passar_representante` e `mandar` continuam lendo um dicionário só.
- Verificação: testes: cliente de um cadastro; cliente em dois cadastros; cliente que também é equipe
  (None); representante (None); fornecedor sem papel de cliente (None); responsável vindo da agenda,
  da linha de envio e do destino da empresa.

**4. A conversa e a linha de interesse** — `backend/interesse.py`:
- `abrir`: aceita o cliente do cadastro. A conversa "velha" dele se acha pelo número e pela origem
  (`interesses.numero`, `origem = 'cadastro'`), aberta ou parada há menos de 7 dias; a linha nova grava
  `destinatario_id` nulo, `erp_codigo`, `cliente_nome`, `numero`, o responsável e `origem`.
- `_destinatario` e os pontos que recarregam a linha do envio pelo `id` (`faltam_imagens`,
  `mandar_material`, `fatos_da_carteira`, `ferramentas_da_carteira`) passam por **uma** função que
  devolve a linha do envio quando há `id`, e o próprio dicionário quando é do cadastro. Sem boletim não
  há material: `mandar_material` não é oferecida.
- `marcar_saber` só roda com linha de envio.
- `mandar` (a ficha): o destinatário é `responsavel_whatsapp` do cliente da conversa; o título vem de
  uma função só, `"Interesse no boletim"` ou `"Interesse de cliente da carteira"`, usada no texto e na
  linha do modelo `olivia_resumo`; `_quem` aguenta `erp_codigo` nulo ("cadastro não identificado").
- Verificação: testes: a ficha de um cliente do cadastro sai ao responsável com o título novo; sem
  responsável, sai ao destino da empresa; o responsável igual a quem conversou não recebe (a recusa de
  hoje); a ficha do boletim continua igual, palavra por palavra.

**5. A entrada no motor** — `backend/olivia.py`, `carteira`: depois de `do_boletim` devolver `None`, e
só com `olivia.carteira_sempre` ligada (e `interesse.atende`), tenta `interesse.do_cadastro`. As
recusas de hoje continuam (toque, reação, sem texto, interno, consultor, outra conversa em curso que
não é da carteira, o "obrigado" depois do atendimento). `atender` recebe o cliente do cadastro no mesmo
parâmetro `carteira`.
- Em `_atender`, `interesse.abrir` e `marcar_saber` são chamados conforme a origem.
- O portão (`motor.portao_do_cliente`) **não muda**: ele vem depois, e só age se ela devolver `False`.
- Verificação: testes pelo caminho real (`recepcionista.processar_pendentes`): (a) cliente do cadastro
  sem envio escreve e é atendido por ela, com a conversa no nó `raiz_carteira`; (b) cliente com envio
  há 10 dias (a população do portão) escreve e é atendido por ela, sem a linha do portão; (c) com a
  chave desligada, (b) recebe o portão e (a) é atendido como de fora, como hoje; (d) com a IA falhando,
  (b) recebe o portão; (e) quem recebeu boletim há 3 dias continua com a linha do boletim; (f) a equipe
  e o representante não entram.

**6. O que ela sabe e diz** — `backend/olivia.py`:
- `instrucao_da_carteira`: a abertura deixa de dizer que o cliente "recebeu o boletim de safra e quer
  saber mais"; passa a dizer que é um cliente da casa que escreveu, e que o boletim, quando houver,
  está em O CLIENTE DESTA CONVERSA. A regra 8 (material) vale só quando houver material. As demais
  regras ficam, inclusive a técnica básica (regra 9) e o nome com medida.
- `fatos_da_carteira`: para o cliente do cadastro, "Como chegou: escreveu ao número da empresa";
  "Cadastro: não identificado (o número está em mais de um)" quando for o caso; "Setor do contato";
  "Quem cuida dele: <nome>" ou "o canal Falar com a empresa" (D7); "Material: não há".
- `ferramentas_da_carteira`: a descrição de `passar_representante` diz quem é; sem responsável de
  pessoa (canal `empresa`), ela é oferecida como o contato da empresa.
- Verificação: teste da instrução e dos fatos nos dois modos; nenhuma frase do boletim aparece para o
  cliente do cadastro.

**7. A chave, a saúde e o vigia** — `scripts/olivia.py ligar-carteira-sempre|desligar-carteira-sempre`
(`ligar` recusa com `olivia.atende_carteira` desligada ou o texto da parceria sem aprovação); o
`/saude` do recepcionista publica `olivia_carteira.sempre`; `fechar_dia` conta as conversas do
cadastro no mesmo bloco da carteira.
- Verificação: teste da recusa e da troca; teste do resumo do dia com uma conversa de cada origem.

**8. Os manuais** — `docs/manuais/olivia.md` (o item do cliente da carteira: os dois modos, os sinais
da spec, como desligar), `docs/manuais/recepcao.md` (o portão passa a ser a rede), `docs/manuais/INDICE.md`
e o `CLAUDE.md` do projeto se a descrição da OlivIA mudar.

**9. A política de IA, antes de ligar** `[SÓ O DONO confere]` — `C:\AxiaSecurity\docs\governanca\politica-uso-ia.md`
ganha a linha deste fluxo (o que vai ao modelo: nome do contato, nome do cadastro, setor, quem cuida;
a finalidade; a chave), a ficha da OlivIA no inventário é atualizada e `design\agentes.json` é
conferido (`conferir_inventario_agentes --politica` e `conferir_agentes` verdes). Commit no
AxiaSecurity, citando `#2129`.

**10. No ar** — bateria inteira verde; commit; push; restart do `axiaatende-recepcionista` e do
`axiaatende-backend` pela Porta-Ação. A chave continua desligada.
- Verificação: `/saude` com `olivia_carteira.sempre` desligada; uma mensagem de teste de um número do
  cadastro recebe o tratamento de hoje.

**11. A prova** `[SÓ O DONO]` — `scripts\olivia.py ligar-carteira-sempre`, e do segundo número do dono
(que está no cadastro como cliente), sem boletim nos últimos 7 dias:
- "bom dia, tem centeio?" → ela responde pelo nome, pela base, sem preço nem estoque;
- "quero reservar aveia preta e nabo" → a ficha chega a quem cuida, com as duas culturas e o título
  "Interesse de cliente da carteira";
- "preciso da segunda via do boleto" → a opção do cliente (boleto e nota);
- "quero falar com alguém" → o contato de quem cuida dele;
- "você é uma IA?" → responde na mesma mensagem.
Depois, com um número do cadastro sem responsável conhecido: a ficha chega ao destino de "Falar com a
empresa".

**12. Devolver** — com o que a prova mostrou. Se o #2133 ainda não estiver no ar, a devolução diz que
os clientes sem responsável conhecido chegam ao destino da empresa.

```pos-entrega
dono=conferir a linha do fluxo na política de uso de IA antes de ligar a chave (passo 9)
dono=ligar a chave e fazer a prova do segundo número, sem boletim nos últimos 7 dias (passo 11)
dono=acompanhar na Recepção as primeiras conversas de cliente e recalibrar na sessão
```

## Riscos de execução

- **O modo carteira não tem conversa gravada depois do conserto de 25/11.** A prova do passo 11 é a
  primeira depois dele; se a ficha sair sem a cultura ou ela disser que avisou sem ter avisado, pare
  e desligue a chave.
- **Papel `cliente` no ERP é largo:** 329 das 705 linhas são cliente e fornecedor ao mesmo tempo. O
  fornecedor que também é cliente passa a ser atendido como cliente; se ele vier oferecer produto, a
  regra do filtro de fornecedor não está na instrução da carteira. Decida no passo 6 se ela entra, e
  registre.
- **O número em mais de um cadastro (49)** é atendido sem cadastro escolhido; a ficha diz "cadastro não
  identificado" e leva o número.
- **Volume no destino da empresa:** até o #2133, o contato e a ficha de 469 números sem responsável
  conhecido vão a um destino só. Pelo que se mediu (38 conversas de cliente em 60 dias) é pouco, mas
  é o primeiro número a olhar depois de ligar.
- **A agenda é de ontem:** ela é lida às 06:00. Cliente cadastrado hoje é atendido como de fora até
  amanhã.
