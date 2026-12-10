# Chaves — o que está ligado e desligado no atendimento

> Todas as chaves de liga/desliga do atendimento numa tela, com o que cada uma faz, desde quando está assim e
> quem mudou, e o botão de ligar ou desligar. No AxiaAtende: **http://127.0.0.1:8009**, aba **Chaves** (#2436,
> 06/12/2026). Só aparece para os logins liberados no servidor.

## Para que serve

Ver, numa tela, tudo o que está ligado e desligado no atendimento, para que serve cada chave e quem mudou, e
ligar ou desligar sem abrir o servidor. Ligar ou desligar vale **na hora**, no próximo atendimento, sem
reiniciar nada.

## Quem usa e quando

O dono, no computador: depois de uma entrega, para conferir o que ficou ligado; e quando algo der errado, para
desligar rápido. A aba só existe para quem está na lista `AXIAATENDE_CHAVES_LOGINS` do serviço das telas; para
os outros, ela não aparece no menu.

## O caminho comum

1. Abra **Chaves** no menu do AxiaAtende.
2. Ache a chave pela busca (pelo nome ou pelo que ela faz) ou pelo grupo: **OlivIA**, **Envios e material**,
   **Chamados no WhatsApp**, **Recepção**, **Campo e clientes**. Os botões ao lado da busca filtram por ligadas,
   desligadas e as que mudaram nos últimos 7 dias.
3. Leia o que ela faz e desde quando está assim.
4. Toque em **Desligar** (ou **Ligar**), leia na janela o que muda e confirme.
5. Confira a linha em **Últimas mudanças**, no fim da tela.

## O que significa cada sinal

- **ligada / desligada:** o que vale agora, no próximo atendimento.
- **padrão:** a chave nunca foi mudada; vale o que o sistema traz de fábrica. A primeira mudança pela tela
  passa a gravá-la.
- **Desde, só com a data e "script":** a mudança é de antes desta tela; não se sabe quem fez.
- **Desde, com hora e nome:** mudada pela tela, por aquela pessoa. Com hora e "script, no servidor": mudada
  por um script no servidor, depois desta tela.
- **"nasceu ligada" / "nasceu desligada":** a chave nunca foi mudada (é o selo **padrão**).
- **Uma frase cinza embaixo do "O que faz"** ("Precisa da porta do ERP no ar"): o que precisa estar de pé
  para ligar. Faltando, o botão recusa e diz o motivo, e nada muda.
- **"ligar no servidor":** o material personalizado liga só pelo script, porque precisa perguntar à Meta se o
  modelo está aprovado, e só o recepcionista fala com a Meta. Desligar, pode pela tela.
- **"na tela Envios":** o **Segurar tudo** muda na tela Envios; aqui ele só aparece.
- **No servidor:** a voz da OlivIA, o porteiro dos avisos e o termo de reprovação. São chaves de emergência:
  mudam só no servidor, com arquivo e reinício, para não poderem ser religadas por quem está do outro lado da
  rede. A tela mostra o estado que o recepcionista publica. "o serviço ainda não publica": o recepcionista não
  foi reiniciado desde que passou a publicar essa chave. "não consegui ler": o recepcionista não respondeu.
- **Mudaram em 7 dias, em amarelo:** houve mudança na semana; vale conferir em Últimas mudanças.
- **Chave que não aparece:** não é do atendimento, ou é número ou texto (abra **Números e textos**).

## Números e textos

As esperas, os tetos, os horários e as frases fixas aparecem em **Números e textos** (toque em **Mostrar**), só
para leitura: o valor dos números e o começo dos textos. Eles continuam mudando pelos scripts de cada assunto,
no servidor (por exemplo, a espera da rajada por `scripts\olivia.py espera-rajada`), e essas mudanças também
entram em Últimas mudanças.

**Os dois do anúncio de cooperantes se editam aqui** (#2594): **Números do anúncio de cooperantes** e **Quem
recebe a ficha de cooperante**. Toque **Editar** na linha:

- na lista de números, cole o número do anúncio (o cartão do anúncio no AxiaMarketing o mostra depois que a Meta
  publica), **Acrescentar**, e **Salvar**; o **✕** tira um número. Só dígitos; o número de uma vaga aberta é
  recusado, com o nome da vaga;
- em quem recebe a ficha, escolha um destino ativo da tela **Destinos** e **Salvar**.

A gravação entra em Últimas mudanças, com quem e quando. A chave "Atende o produtor do anúncio de cooperantes"
só liga com o destino preenchido.

## O que a tela NÃO faz

Não muda número nem texto, a não ser os dois do anúncio de cooperantes. Não liga nem desliga a voz da OlivIA, o porteiro nem o termo de reprovação. Não
reinicia serviço. Não mostra as chaves do ERP, do Marketing nem do Suporte. Não diz quem mudou antes de ela
existir (o registro começou em 06/12/2026). Não mostra as marcas internas do sistema (cursor, aviso já mandado,
vigia do dia), que não são chave de ninguém. Não abre no celular.

## Para quem mantém

- A lista das chaves mora no código, em `C:\AxiaAtende\backend\chaves.py`, uma ficha por chave (nome, o que faz,
  grupo, tipo, padrão, chamado, as frases da confirmação e o pré-requisito). Chave nova sem ficha reprova a
  bateria (`tests\test_chaves_conferidor.py`).
- A tela e os scripts gravam pelo mesmo caminho (`chaves.mudar`): a mesma conferência do pré-requisito e a
  mesma linha no histórico (`atendimento.chaves_mudancas`, migração 089).
- Liberar um login: `AXIAATENDE_CHAVES_LOGINS=<login>` no ambiente do serviço `axiaatende-backend` (o mesmo
  lugar de `AXIAATENDE_CUSTOS_LOGINS`), e reiniciar o serviço. Tirar o login fecha a tela; os scripts continuam.
