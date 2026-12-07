# AxiaAtende — manifesto

**v1.0 — 09/10/2026.** Duas listas, e é só isso. Serve para outro projeto saber com o que pode contar
aqui, e para se descobrir a ordem de instalação sem ninguém narrar. Criado pelo passo B1 do plano do chamado **#950**
(`C:\AxiaMarketing\docs\specs\2026-10-09-axiaatende-recepcionista-e-envio-plano.md`).

**Atendimento, não marketing.** Este projeto fala com quem chama a Renascer no WhatsApp e entrega o
envio que o AxiaMarketing pede. Ele não decide campanha, peça nem lista: isso é do AxiaMarketing.

## Ofereço

| O quê | Onde |
|---|---|
| **O recepcionista do WhatsApp** do número 49 3664 0121: menu por botão, link de quem atende, a IA que propõe o motivo | serviço `axiaatende-recepcionista` (`127.0.0.1:8008`, publicado pelo Funnel em `:443`) — **a partir da Fase H do plano** |
| **O envio à carteira**: o convite, as imagens na janela, o aceite e a recusa, o aviso ao responsável | API local `127.0.0.1:8009/envios`, só no próprio servidor — **a partir da Fase E do plano** |
| **A ficha de interesse do boletim** (#1754): quem toca *Quero saber mais* conversa com a OlivIA, e o responsável da linha do envio recebe no WhatsApp o cliente, quem falou, as culturas e o que ele escreveu; o interesse vai ao Relacionamento do ERP como a resposta ao boletim | WhatsApp do responsável; `eventos_erp` (a resposta `saber` sai traduzida para `falar` ou `texto`) — só com a chave `olivia.atende_carteira` |
| **O que a OlivIA sabe de cada onda** (#2169): o texto do boletim e o da parceria que ela tem de cada envio ou onda prevista, para o conferidor do Marketing | `GET 127.0.0.1:8009/pedido/onda/{ref}`, com a chave do pedido; só leitura |
| O resumo para o KR2 (quem aceitou e quem respondeu, por período) | API local `127.0.0.1:8009` — **a partir da Fase E do plano** |
| **O estado da Meta por mensagem** (#1172): o publicador do Marketing pergunta por wamid (até 50) se o que mandou pelo número do atendimento foi enviado, entregue, lido ou falhou (com o código da Meta) | `GET 127.0.0.1:8009/pedido/mensagens?wamid=a,b`, com a chave do pedido; só leitura |
| **O aviso do painel da casa** (#1434): o que parou no servidor e sobrou para o dono chega ao WhatsApp dele | a revisão do AxiaSecurity grava `C:\Logs\Seguranca\revisao\avisos\<id>.json`; o canal `painel_classe1` (processo das telas) manda e devolve em `C:\Dados\AxiaAtende\painel\` |
| **O registro do uso de IA dos vizinhos** (#1223): o AxiaMarketing empurra o uso real de cada chamada ao Gemini, e a tela Custos soma as três APIs pagas da casa (Meta, Claude, Gemini) | `POST 127.0.0.1:8009/pedido/uso-ia`, com a chave do pedido |

## Exijo

| O quê | De quem | Se faltar |
|---|---|---|
| `C:\SuporteAxia\skills\demanda` para listar a fila | SuporteAxia / `C:\Dados` | sem fila; o resto continua |
| `axia.demandas` no banco `renascer` | AxiaGestão | sem fila; o resto continua |
| `porta 8001` (a API do ERP, por onde a fila é escrita) | AxiaGestão | sem fila; o resto continua |
| O código `axiaatende` em `axia.sistemas` | AxiaGestão | `demanda abrir --sistema axiaatende` toma HTTP 400 |
| `C:\Python314\python.exe` | a máquina | os serviços não sobem |
| PostgreSQL 17 instalado (os binários de `initdb`, `pg_ctl`, `pg_dump`) | a máquina | o banco do atendimento não nasce |
| `C:\SuporteAxia\servicos\suporteaxia-backend.exe` (o WinSW da casa, copiado ao instalar) | SuporteAxia | instalar o serviço pede outro WinSW |
| O **Funnel do Tailscale** liberado para este nó (conferir com `tailscale funnel status`) | Tailscale (política da tailnet) | a Meta não alcança o recepcionista: ninguém recebe resposta |
| A Cloud API do WhatsApp (`graph.facebook.com`) e a conta 1442233593867052 | Meta | nada entra e nada sai |
| A API da Anthropic | Anthropic | quem escreve em vez de tocar recebe o menu; o resto continua |
| O pedido de envio e a lista com o responsável de cada cliente | AxiaMarketing | não há envio à carteira; o recepcionista continua |
| No pedido do boletim, o campo **opcional** `culturas` (os rótulos das culturas, até 12) (#1754; o Marketing passa a mandá-lo pelo #1755) | AxiaMarketing | a OlivIA não anota interesse: só passa o contato de quem cuida do cliente |
| **Os textos da OlivIA** (#2169): no pedido do boletim, `boletim_texto` e `parceria_texto` (congelados na aprovação da Agenda); antes do disparo, a **onda aprovada** com a lista prevista (`POST /pedido/onda`, `/pedido/onda/retirar`), e a correção da parceria (`POST /pedido/parceria`); todas na 8009, com a chave do pedido | AxiaMarketing | com `olivia.textos_do_envio` ligada, quem recebeu sem texto e quem está fora de onda prevista são o caso C (ela não fala do boletim); desligada, ela lê `docs\olivia` como antes |
| O Relacionamento do ERP pelo agente `ATENDIMENTO` (`CRM.EVT.W`): empurrar os estados das mensagens (#1090) e buscar as retomadas (#1193, `GET /relacionamento/retomadas`) | AxiaGestão | os estados não chegam ao ERP e quem foi retomado lá continua bloqueado aqui pela recusa; o envio e o recepcionista continuam |
| Os pedidos de CT-e da Logística do ERP pelo agente `ATENDIMENTO` (`LOG.CTE`, #1128): informar a janela de 24 h do destino "Logística", buscar os pedidos e a ficha do frete, devolver o estado | AxiaGestão | o botão CT-e da tela Fretes fica em "Enviando…" e a Logística manda a ficha à mão pelo botão Ficha; o resto continua |
| **O banner do frete liberado** pelo agente `ATENDIMENTO` (`LOG.CTE`, #2445): buscar os pedidos de envio, baixar o PNG que o ERP gera na hora e devolver o estado; só com a chave `logistica.envia_banner` | AxiaGestão | o banner não chega ao WhatsApp da Logística; o botão **Banner** da tela Fretes continua baixando a arte; o resto continua |
| O chamado no WhatsApp pelo agente `ATENDIMENTO` (`SUP.WPP`, #1222): trazer o que chega ao autor, levar a resposta e o Ficou bom, e **a volta com arquivo** (#1528, `POST /demandas/whatsapp/{id}/arquivo`: o ERP decide pelo conteúdo e pelo antivírus) | AxiaGestão | o chamado não chega ao WhatsApp e a resposta espera; o arquivo devolvido fica no trânsito por até 1 h (sem antivírus) ou 24 h (ERP fora) e a pessoa é avisada de que não entrou; o resto continua |
| **O boleto recebido** pelo agente `ATENDIMENTO` (`BREC.WPP`, #1952): `POST /boletos-recebidos/whatsapp` leva o PDF de quem é de fora e, com o modo casa ligado (#2052), o de quem é da casa, com o campo `encaminhado_por`; o ERP confere pelo antivírus e pelo conteúdo, lê por código e devolve o veredito | AxiaGestão | o boleto fica no trânsito por até 1 h (sem antivírus) ou 24 h (ERP fora); depois de 10 min sem veredito a mensagem segue para a OlivIA; só com a chave `boletos.receber` |
| Os termos de reprovação de lote do ERP pelo agente `ATENDIMENTO` (`QUA.TRM`, #1542): buscar os pedidos e o PDF do termo, devolver o estado do envio e a ciência do botão **Recebi e estou ciente**; e o modelo `termo_reprovacao_lote` aprovado na Meta | AxiaGestão e Meta | o termo fica "Enviando…" na aba Lotes do ERP e sem ciência; a cobrança não muda (está no contrato e no financeiro); a Qualidade baixa o PDF e manda à mão; o resto continua |
| Assinatura Claude Code no perfil | perfil do usuário | sem sessão de agente; os serviços continuam |

## Se eu cair

**Depois da troca do dia (Fase H), quem chama a Renascer no WhatsApp fica sem resposta.** É o efeito
mais visível da casa inteira, e é por isso que o alerta "serviço parado" do AxiaSecurity existe. A Meta
guarda e repete os avisos por até 7 dias, então nenhuma mensagem se perde, só atrasa.

**A volta é imediata:** apagar o redirecionamento de avisos do número devolve o atendimento ao Opa,
que fica contratado e parado por um mês depois da troca. O envio à carteira para junto, e nada sai
fora do que foi aprovado: o convite que não saiu não sai depois sozinho.

Antes da troca, cair não afeta ninguém: o recepcionista está em escuta e o Opa atende.

**A ficha do frete (#1128) também para:** o pedido de CT-e fica "Enviando…" na tela Fretes do ERP e não
sai depois sozinho se a janela de 24 h tiver fechado (volta "Falhou"); a Logística baixa a ficha pelo botão
**Ficha** e manda à mão.

**O termo de reprovação (#1542) também para:** o pedido fica "Enviando…" na aba Lotes do ERP e sai sozinho
quando o AxiaAtende voltar (o modelo não depende da janela de 24 h). O toque em **Recebi e estou ciente**
feito enquanto o ERP estava fora fica guardado aqui e vai na volta seguinte. Desligar sem cair: a chave
`TERMO_REPROVACAO_ATIVO=false` no `.env.recepcionista`; o termo e a cobrança continuam valendo no ERP.

## Se o endereço público cair

O recepcionista confere a cada 5 minutos se o nome público (`serverrenascer.taild57672.ts.net`) existe
na internet e se o Funnel repassa (abre a própria saúde pelo IP público da entrada do Tailscale), e
avisa o gestor no WhatsApp quando cai e quando volta (#969, 11/10/2026). Do mesmo nome
dependem as mensagens da Meta, o botão "Falar com meu atendimento" e a arte que o Instagram baixa do
AxiaMarketing.

Quando chegar "o endereço público saiu do ar":

1. **Confirmar de fora:** abrir `https://serverrenascer.taild57672.ts.net/saude` no celular, no 4G, com
   o Tailscale do aparelho desligado. De dentro do servidor o nome sempre resolve, e por isso
   navegador e `Invoke-WebRequest` daqui não provam nada.
2. **Religar o Funnel** (PowerShell elevado):
   `& 'C:\Program Files\Tailscale\tailscale.exe' funnel --https=443 off; & 'C:\Program Files\Tailscale\tailscale.exe' funnel --bg --https=443 http://127.0.0.1:8008`
3. **Reiniciar o Tailscale:** `Restart-Service Tailscale` (derruba a rede interna por alguns segundos).
   Em 11/10/2026 o nome voltou uns dez minutos depois dos passos 2 e 3.
4. **Não voltou em 30 minutos:** religar o robô do Opa para o número não ficar mudo e abrir chamado no
   suporte do Tailscale (Funnel ligado, nome devolve NXDOMAIN).
5. **Conferir a volta:** `http://127.0.0.1:8008/saude`, em `endereco` e em `chegadas`.

**O robô do Opa, desligado e religado** (registro de 11/10/2026). O que o dono desliga é o **fluxo de
entrada** do canal (no export de 09/10, `1-Entrada`, que dá as boas-vindas e chama `2 - Principal`).
Religar é ligar esse mesmo fluxo. Desligar a entrada não encerra os atendimentos que já estavam
abertos no Opa: eles seguem no fluxo em que pararam e respondem à próxima mensagem da pessoa. Em
11/10 um atendimento parado no menu de `2 - Principal` leu o toque de um botão nosso como resposta
errada e, no limite de erros, caiu em `Verificação de horário (Pessoal)`. Depois de desligar a
entrada, encerrar no Opa os atendimentos abertos com o robô. Os fluxos de espera (`Looping de
Tempo`, chamado pelo `3 -Menu Comercial`) ainda perguntam horas depois a quem já estava neles.

O que o vigia de dentro não vê: a internet da empresa ou o servidor caídos (ele mora no servidor).
Isso só um vigia de fora percebe (serviço que abre a mesma página de saúde pela internet). Decisão do
dono em 11/10/2026: criar esse vigia se houver outra queda.
