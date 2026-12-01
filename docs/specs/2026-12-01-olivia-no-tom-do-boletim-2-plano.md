# Plano — o atendimento da carteira no tom do Boletim de safra nº 2

**Chamado:** #2162
**Data:** 01/12/2026
**Executável pelo agente:** não -- executado em sessão, com o dono no teclado (o texto da parceria é dele, e a prova é um envio a um número da casa).

## O problema

O Boletim de safra nº 2 (#1755, AxiaMarketing) mudou de linha por decisão do dono em 01/12/2026: sai
o alerta de escassez, entra o que a Renascer preparou para atender (*"do alerta sobre o mercado para a
confiança na qualidade e no planejamento"*). Do lado da OlivIA:

- o texto que o sistema manda logo depois do toque em "Quero saber mais"
  (`docs/olivia/parceria-da-carteira.md`) ainda abre com *"a safra … deste ano veio curta"* e fala em
  *"segurar estoque"*;
- ela não conhece o conteúdo das três páginas que o cliente recebe, e a instrução manda falar da safra
  só pelo texto da parceria;
- nada na instrução diz as duas possibilidades depois do toque, nem os limites novos do que ela não diz.

## O universo medido

Lido em `C:\AxiaAtende` em 01/12/2026: as expressões "veio curta" e "segurar estoque" aparecem só em
`docs/olivia/parceria-da-carteira.md` (busca em `backend`, `docs/olivia`, `scripts/olivia.py` e no
manual). O modelo `boletim_quero_saber_mais` só saiu em 4 envios de prova, todos ao dono (24 e 25/11).
O modo carteira não tem conversa de cliente gravada desde que o #2129 ligou (01/12, 13:07).

## Os fios que encostam

- `interesse.parceria()` é lida em três pontos: `interesse.atende` (sem o texto APROVADO o modo
  carteira inteiro desliga), o primeiro bloco depois do toque (`primeiro_bloco`) e os fatos que vão ao
  modelo (`fatos_da_carteira`, `_fatos_do_cadastro`). **O arquivo não pode ficar em rascunho nem um
  minuto:** ele só é trocado com o texto novo já aprovado.
- O arquivo novo do boletim é lido só nos fatos; ausente ou sem APROVADO, ela volta a saber só o texto
  da parceria, como hoje.
- A instrução do modo carteira vale para o cliente do boletim e para o do cadastro (#2129); a regra
  nova entra para os dois.
- A regra 13 (o relatório de produtos, #2147) só existe com a chave `olivia.envia_relatorio` ligada, e
  a regra nova não a repete: diz o que oferecer sem a ferramenta.

## Passos

**1. O que o boletim diz** — `docs/olivia/boletim-de-safra.md`: as três páginas do Boletim nº 2,
transcritas das artes aprovadas pelo dono em 01/12/2026, entre as marcas `<!-- texto -->`, com a
situação APROVADO e de onde veio cada parte. Quando houver boletim novo, troca-se este arquivo.

**2. Ela lê o boletim** — `backend/interesse.py`: `boletim()` devolve (aprovado, texto), no molde de
`parceria()`, relido a cada vez. `backend/olivia.py`: `fatos_da_carteira` e `_fatos_do_cadastro`
acrescentam o bloco "O BOLETIM DE SAFRA DA VEZ" quando aprovado.
- Verificação: teste dos fatos com o arquivo aprovado, em rascunho e ausente.

**3. A instrução** — `_instrucao_da_carteira`: a abertura fala das duas possibilidades; a regra 2 passa
a apontar para o boletim e o texto da parceria; a regra 14 (a safra: o tom, o que oferecer depois do
toque, e o que ela não diz). Nada do boletim da vez fica escrito no código: datas e culturas moram no
arquivo.
- Verificação: `python -m pytest tests/test_olivia_carteira.py tests/test_olivia.py` verde.
- Reversão: reverter o commit.

**4. O texto da parceria** — o dono aprova o texto novo; só então o arquivo é trocado, com a situação
APROVADO e a data. Até lá o texto antigo continua no ar.

**5. O manual** — `docs/manuais/olivia.md`: o item do cliente da carteira diz de onde vem o que ela
sabe da safra e como trocar no próximo boletim.

**6. No ar** — restart do `axiaatende-recepcionista` pela Porta-Ação (a instrução é código; os dois
arquivos de texto são relidos sem restart).

**7. A prova** — um envio de prova a um número da casa (item 7 do pedido): a chamada com os dois
botões; o toque entrega as três páginas, na ordem, sem repetir a chamada; o texto seguinte é o novo; e
a conversa oferece as duas possibilidades.

**8. Devolver.**

```pos-entrega
dono=aprovar o texto novo da parceria (passo 4)
dono=fazer o envio de prova a um número da casa antes da primeira onda (passo 7)
```

## Riscos de execução

- **O texto antigo da parceria fica no ar até o dono aprovar o novo.** Se o boletim sair antes, o
  cliente lê o boletim novo e cai no alerta antigo.
- **Ela obedece à instrução por modelo, não por trava:** o que ela não diz (regra 14) só se confere
  lendo as conversas; é o que o vigia da primeira onda vai olhar.
- **O arquivo do boletim envelhece:** a disponibilidade muda, e ele só muda à mão. O manual diz isso.
