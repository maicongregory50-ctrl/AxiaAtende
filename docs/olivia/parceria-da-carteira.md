# O texto da parceria, para o cliente da carteira (#1754)

**Situação:** APROVADO — pelo dono em 01/12/2026, na sessão do #2162 ("aceito o texto da colheita"), sem mudança no rascunho
**Quem escreve:** o dono. A sessão só copia o texto aprovado, literal.
**Desde o #2169 (02/12/2026):** este arquivo só vale com a chave `olivia.textos_do_envio` DESLIGADA. Ligada, o
texto da parceria vem de cada onda aprovada na Agenda do Marketing (escrito na Criação), e este não é lido.
**Ajuste de 02/12/2026:** saiu "até 15/12" (três palavras), por ordem do dono na sessão do AxiaMarketing (#1755: "de todas as peças, vamos remover a data de 15/12"; a data está em revisão). O resto é o texto aprovado em 01/12, literal.
**Ajuste de 02/12/2026, 11h (vigia do Boletim 2, sessão do #2163):** a segunda opção passou a nomear o relatório, como a página 3 da arte aprovada ("Peça aqui o relatório das suas compras: o que a sua empresa comprou nas últimas safras, produto a produto"). Antes dizia "te ajudar a organizar o planejamento do próximo inverno a partir do que você comprou nas últimas safras". Feito a pedido do dono ("leia a última versão do boletim aprovada, para ajustar o texto do cliente, se necessário").
**Ajuste de 02/12/2026, 11h30 (dono, no vigia do Boletim 2):** "vamos reduzir; cultura a cultura o cliente já recebeu no boletim, vamos nos focar no auxílio para ele organizar a próxima safra". Saíram a opção "situação cultura a cultura" e a frase das condições iniciais (está na página 3 do boletim); o texto termina na oferta do relatório. Rascunho da sessão, no ar para o dono ver e corrigir.

## Onde ele aparece

1. No primeiro bloco, logo depois de o cliente tocar em "Quero saber mais": a saudação, as imagens do
   material completo e este texto. Quem manda é o código, sem fala de IA (D3 da spec).
2. Na conversa com a OlivIA, como o que ela sabe da parceria (D4). Ela não acrescenta nada a ele:
   não fala de quantidade, preço nem prazo, e não promete estoque (D6).

`scripts\olivia.py ligar-carteira` recusa ligar enquanto a situação acima não for APROVADO.

## O texto

Só o que está entre as duas marcas vai ao cliente.

<!-- texto -->
A colheita deste ano foi desafiadora, e por isso avaliamos lote a lote: cada lote comercializado sai com o laudo. Estamos organizando a disponibilidade para atender primeiro quem já compra com a gente. Para ajudar no seu planejamento do próximo inverno, posso te enviar o relatório das suas compras nas últimas safras, produto a produto. Quer receber?
<!-- /texto -->

## Origem

A revisão editorial do Boletim de safra nº 2 (dono, 01/12/2026: "do alerta sobre o mercado para a
confiança na qualidade e no planejamento"); rascunho da sessão no #2162, aceito pelo dono no mesmo dia.

## O texto anterior (24/11 a 01/12/2026)

"A safra de sementes de cobertura deste ano veio curta: menos campo inscrito e colheita difícil. Por
isso a nossa prioridade é quem já compra com a gente. Estamos nos esforçando para segurar estoque para
a nossa carteira, dentro do nosso limite, antes de oferecer ao mercado. O preço acompanha o mercado no
dia do fechamento, e quem consegue antecipar pega condição melhor. Me diga quais culturas te
interessam que eu aviso quem cuida de você aqui." Aprovado em 24/11/2026 (#1754) e trocado pela
revisão acima. Fica aqui como registro; não vai ao cliente (está fora das marcas).
