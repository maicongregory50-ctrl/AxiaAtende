// Envios (#950): cada envio a clientes, cliente por cliente -- convite, entregue, lido, o que
// respondeu, as imagens. O envio nasce no AxiaMarketing (Publicacoes) e e aprovado la.
// Manual: docs/manuais/envios.md.
import React, { useEffect, useState } from 'react'
import { mandar, pegar, quando, hora } from './api.js'

const SITUACAO = {
  aguardando: ['na fila', ''], convidado: ['enviado', ''], sem_responsavel: ['sem responsável no cadastro', 'a'],
  sem_whatsapp: ['sem WhatsApp', ''], sem_aceite: ['sem aceite', 'a'], recusou_antes: ['recusou antes', 'r'],
  ja_recebeu: ['já recebeu esta peça', ''], falhou: ['não entregue', 'r'], nao_e_whatsapp: ['número não é WhatsApp', 'a'],
  // #1163: o comprador que ja recebeu duas mensagens nossas no mes; volta a receber no mes seguinte
  teto_do_mes: ['fora: teto do mês (já recebeu duas)', 'a'],
}
const TIPO = { material: 'Material para cliente', direta: 'Comunicação direta' }
const ESTADO = { ativo: 'enviando', parado_nota: 'PARADO pela nota do número', concluido: 'concluído', suspenso: 'suspenso' }
const NOTA = { GREEN: 'verde', YELLOW: 'amarela', RED: 'vermelha', UNKNOWN: 'sem leitura' }
// #1188: os avisos a equipe. Dentro das 24 h da pessoa saem como texto (de graca); fora, esperam o
// toque em Ver da reabertura; 7 dias sem o toque, "nao visto" -- e nao somem.
const ESTADO_AVISO = {
  texto: ['Enviado (texto)', 'v'], modelo: ['Enviado (modelo)', 'v'], guardado: ['Guardado', 'a'],
  nao_visto: ['Não visto', 'r'], erro: ['Erro', 'r'], na_fila: ['na fila', ''],
}
const TIPO_AVISO = {
  recusa: 'Cliente pediu para parar', sem_atendimento: 'Cliente sem atendimento', avaliacao_ruim: 'Avaliação ruim',
  endereco_fora: 'Endereço fora do ar', endereco_voltou: 'Endereço voltou', plano_sem_registro: 'Plano sem registro',
  lote_do_representante: 'Resumo do lote', status_do_dia: 'Status do dia', auditoria_estoque: 'Auditoria de estoque', integracao_recusada: 'API externa recusando',
}

// #1222: o chamado no WhatsApp. O que sai (informativo, pergunta, entrega) e o que volta (resposta, validacao).
const ESTADO_CHAMADO = {
  esperando: ['esperando', 'a'], guardada: ['esperando o Ver', 'a'], enviada: ['enviada', 'v'],
  escolher: ['confirmando o chamado', 'a'], a_entregar: ['indo ao chamado', 'a'], entregue: ['no chamado', 'v'],
  descartada: ['descartada', ''], erro: ['erro', 'r'],
  // #1528: a volta com arquivo
  arquivo_a_validar: ['no antivírus', 'a'], arquivo_validado: ['aceito, esperando a rajada', 'a'],
  arquivo_recusado: ['recusado', 'r'], rajada: ['juntando arquivos', 'a'], confirmar: ['confirmando', 'a'],
}
const CLASSE_CHAMADO = {
  informativo: 'Aviso', pergunta: 'Pergunta', entrega: 'Entrega', resposta: 'Resposta',
  validacao: 'Ficou bom / Não ficou bom', arquivo: 'Arquivo',
}

// #1199 (dono, 29/10/2026): "precisamos melhorar os filtros e ordenar as colunas; nao existe filtro por
// situacao". A situacao que a linha MOSTRA (com o "responsavel sem WhatsApp" do #1197), e a ordem por
// coluna, tudo na tela: a lista do envio ja vem inteira.
function situacaoDe(l) {
  if (l.situacao === 'sem_responsavel' && l.responsavel) return ['resp_sem_whatsapp', 'responsável sem WhatsApp', 'a']
  // #1620: o material personalizado nao e convite -- a primeira arte ja foi na mensagem paga
  if (l.situacao === 'convidado' && l.personalizado) return ['material_personalizado', 'material enviado', '']
  const [rot, cls] = SITUACAO[l.situacao] || [l.situacao, '']
  return [l.situacao, rot, cls]
}
const RESPOSTA = { quero: 'Quero receber', nao_quero: 'Não quero', falar: 'tocou em falar', texto: 'escreveu', saber: 'quis saber mais' }
const COLUNAS = [
  ['cliente', 'Cliente', (l) => (l.nome || '').toLowerCase()],
  ['cidade', 'Cidade', (l) => `${l.uf || ''} ${(l.cidade || '').toLowerCase()}`],
  ['responsavel', 'Responsável', (l) => (l.responsavel || '').toLowerCase()],
  ['situacao', 'Situação', (l) => situacaoDe(l)[1]],
  ['enviado', 'Enviado', (l) => l.convite_em || ''],
  ['entregue', 'Entregue', (l) => l.entregue_em || ''],
  ['lido', 'Lido', (l) => l.lido_em || ''],
  ['resposta', 'Resposta', (l) => (l.resposta ? RESPOSTA[l.resposta] || l.resposta : '')],
  ['imagens', 'Imagens', (l) => (l.resposta === 'quero' || l.personalizado ? Number(l.imagens) || 0 : -1)],
]

export default function Envios() {
  const [lista, setLista] = useState(null)
  const [escolhido, setEscolhido] = useState(null)
  const [d, setD] = useState(null)
  const [responsavel, setResponsavel] = useState('')
  const [resposta, setResposta] = useState('')
  const [situacao, setSituacao] = useState('')
  const [ordem, setOrdem] = useState({ col: '', desc: false })   // sem coluna: a ordem do ranking
  const [erro, setErro] = useState('')

  function carregar() {
    pegar('/envios').then((l) => {
      setLista(l)
      if (!escolhido && l.envios.length) setEscolhido(l.envios[0].id)
    }).catch((e) => setErro(e.message))
  }
  useEffect(carregar, [])
  useEffect(() => {
    if (!escolhido) return
    const q = new URLSearchParams({ responsavel, resposta })
    pegar(`/envios/${escolhido}?` + q).then(setD).catch((e) => setErro(e.message))
  }, [escolhido, responsavel, resposta])

  async function religar() {
    try { await mandar('POST', `/envios/${escolhido}/religar`); carregar(); setD(null); setEscolhido(escolhido) }
    catch (e) { setErro(e.message) }
  }
  // #1169: suspender este envio; e o "segurar tudo", que para os convites de todos
  async function suspender() {
    if (!window.confirm('Suspender este envio? Quem ainda não recebeu o convite fica na fila, sem perder a posição.')) return
    try { await mandar('POST', `/envios/${escolhido}/suspender`); carregar(); setD(null); setEscolhido(escolhido) }
    catch (e) { setErro(e.message) }
  }
  async function segurarTudo(ligado) {
    if (ligado && !window.confirm('Segurar TODO o envio à carteira? Nenhum convite sai, de envio nenhum, e todo pedido novo do marketing entra suspenso.')) return
    try { await mandar('PUT', '/ajustes/segurar-envio', { ligado }); carregar(); setD(null); setEscolhido(escolhido) }
    catch (e) { setErro(e.message) }
  }

  const c = d && d.cartoes
  const linhasVisiveis = !d ? [] : (() => {
    let ls = situacao ? d.linhas.filter((l) => situacaoDe(l)[0] === situacao) : d.linhas.slice()
    const col = COLUNAS.find(([k]) => k === ordem.col)
    if (col) {
      const chave = col[2]
      ls = ls.sort((a, b) => { const x = chave(a), y = chave(b); return (x < y ? -1 : x > y ? 1 : 0) * (ordem.desc ? -1 : 1) })
    }
    return ls
  })()
  return (
    <section className="atende">
      <h1>Envios</h1>
      <p className="sub">O Marketing pede o envio e você aprova lá, em Publicações. Aqui o envio é acompanhado: quem
        recebeu, quem leu, quem quis e quem não quis. Sai em lotes de até 20 por dia, só com a nota do número em verde.</p>
      {erro && <p className="aviso erro">{erro}</p>}
      {lista && lista.segurado && lista.segurado.ligado && (
        <p className="aviso erro"><b>Envio à carteira SEGURADO</b>
          {lista.segurado.em ? ` desde ${quando(lista.segurado.em)}` : ''}{lista.segurado.por ? ` por ${lista.segurado.por}` : ''}.
          {' '}Nenhum convite sai, e todo pedido novo entra suspenso.</p>)}
      {lista && lista.envios.length === 0 && <p className="vazio">Nenhum envio ainda. Ele nasce em Publicações, no AxiaMarketing.</p>}
      {lista && lista.envios.length > 0 && (
        <div className="filtros">
          <select value={escolhido || ''} onChange={(e) => { setEscolhido(Number(e.target.value)); setD(null); setSituacao("") }}>
            {lista.envios.map((e) => (
              <option key={e.id} value={e.id}>{TIPO[e.tipo]} · {e.campanha || e.peca} · {quando(e.aprovado_em)}{e.situacao === 'suspenso' ? ' · suspenso' : ''}</option>))}
          </select>
          <select value={responsavel} onChange={(e) => setResponsavel(e.target.value)}>
            <option value="">Todos os responsáveis</option>
            {d && d.responsaveis.map((r) => <option key={r}>{r}</option>)}
          </select>
          <select value={situacao} onChange={(e) => setSituacao(e.target.value)}>
            <option value="">Toda situação</option>
            {d && Object.entries(d.linhas.reduce((n, l) => { const [k, rot] = situacaoDe(l); n[k] = n[k] || [rot, 0]; n[k][1] += 1; return n }, {}))
              .sort((a, b) => a[1][0].localeCompare(b[1][0]))
              .map(([k, [rot, n]]) => <option key={k} value={k}>{rot} ({n})</option>)}
          </select>
          <select value={resposta} onChange={(e) => setResposta(e.target.value)}>
            <option value="">Toda resposta</option><option value="quero">Quero receber</option>
            <option value="nao_quero">Não quero</option><option value="texto">Escreveu</option><option value="falar">Tocou em falar</option>
            <option value="saber">Quis saber mais</option>
          </select>
          {lista.nota && <span className="leve">Nota do número: <b>{NOTA[lista.nota.nota]}</b></span>}
          {lista.segurado && (lista.segurado.ligado
            ? <button className="secundario" onClick={() => segurarTudo(false)}>Soltar o envio</button>
            : <button className="secundario" onClick={() => segurarTudo(true)}>Segurar tudo</button>)}
        </div>
      )}
      {d && (
        <>
          <div className="grupo">{TIPO[d.envio.tipo]} · {d.envio.peca} · aprovado por {d.envio.aprovado_por} em {quando(d.envio.aprovado_em)}
            {' · '}<b>{ESTADO[d.envio.situacao]}</b>
            {(d.envio.situacao === 'parado_nota' || d.envio.situacao === 'suspenso') && <button className="secundario religar" onClick={religar}>Religar o envio</button>}
            {(d.envio.situacao === 'ativo' || d.envio.situacao === 'parado_nota') && <button className="secundario religar" onClick={suspender}>Suspender</button>}
            {(() => { const x = lista && lista.envios.find((e) => e.id === d.envio.id)
              return x && x.suspenso_por && <span className="leve"> · {x.situacao === 'suspenso' ? 'suspenso' : 'religado'} por {
                x.suspenso_por === 'segurar tudo' ? 'Segurar tudo' : x.suspenso_por === 'chegou no segurar tudo' ? 'chegou durante o Segurar tudo' : x.suspenso_por}
                {x.suspenso_em ? ` em ${quando(x.suspenso_em)}` : ''}</span> })()}</div>
          <div className="cartoes">
            <div className="cartao"><span>{d.envio.tipo === 'direta' ? 'Enviados' : 'Convidados'}</span><b>{c.convidados}</b></div>
            <div className="cartao"><span>Entregues</span><b>{c.entregues}</b></div>
            <div className="cartao"><span>Lidos</span><b>{c.lidos}</b></div>
            {d.envio.tipo === 'material' && <div className="cartao"><span>Quero receber</span><b>{c.quero}</b></div>}
            {d.envio.tipo === 'material' && <div className="cartao"><span>Não quero</span><b>{c.nao_quero}</b></div>}
            {c.saber > 0 && <div className="cartao"><span>Quis saber mais</span><b>{c.saber}</b></div>}
            <div className="cartao alerta"><span>Não entregues</span><b>{c.nao_entregues}</b></div>
            <div className="cartao alerta"><span>Sem responsável</span><b>{c.sem_responsavel}</b></div>
            <div className="cartao"><span>Na fila</span><b>{c.aguardando}</b></div>
            <div className="cartao"><span>Custo US$</span><b>{String(c.custo_usd).replace('.', ',')}</b></div>
          </div>
          <table className="tabela">
            <thead><tr>{COLUNAS.map(([k, rot]) => (
              <th key={k} className="ordenavel" title="Clique para ordenar"
                onClick={() => setOrdem((o) => (o.col === k ? (o.desc ? { col: '', desc: false } : { col: k, desc: true }) : { col: k, desc: false }))}>
                {rot}{ordem.col === k ? (ordem.desc ? ' ▼' : ' ▲') : ''}</th>))}</tr></thead>
            <tbody>
              {linhasVisiveis.map((l) => (
                <tr key={l.codigo}>
                  <td>{l.codigo} · {l.nome}</td><td>{l.cidade} {l.uf}</td>
                  <td>{l.responsavel || <span className="leve">— {l.sugestao && `sugestão: ${l.sugestao}`}</span>}</td>
                  {/* #1197: com o nome do responsavel preenchido, o que falta e o WhatsApp dele */}
                  <td><span className={'selo ' + situacaoDe(l)[2]}>{situacaoDe(l)[1]}</span></td>
                  <td>{quando(l.convite_em)}</td>
                  <td className={l.entregue_em ? 'ok' : ''}>{hora(l.entregue_em)}</td>
                  <td className={l.lido_em ? 'ok' : ''}>{hora(l.lido_em)}</td>
                  <td>{l.resposta === 'quero' && <span className="selo v">{l.personalizado ? 'Receber as demais' : 'Quero receber'} · {hora(l.resposta_em)}</span>}
                    {l.resposta === 'nao_quero' && <span className="selo r">Não quero · {hora(l.resposta_em)}
                      {l.aviso_recusa_em ? ' · responsável avisado' : ''}</span>}
                    {l.resposta === 'falar' && <span className="selo v">tocou em falar · {hora(l.resposta_em)}</span>}
                    {l.resposta === 'saber' && <><span className="selo v">quis saber mais · {hora(l.resposta_em)}</span>
                      {l.culturas && l.culturas.length > 0
                        ? <> interesse: {l.culturas.join(', ')}</>
                        : <span className="leve" title="Entrou na conversa e não indicou cultura: não é falta de interesse"> sem indicação</span>}
                      {l.resposta_texto && <> “{l.resposta_texto}”</>}</>}
                    {l.resposta === 'texto' && <><span className="selo v">escreveu · {hora(l.resposta_em)}</span>{l.resposta_texto && <> “{l.resposta_texto}”</>}</>}
                    {!l.resposta && (l.sem_convite
                      ? <span className="selo v" title="Já tinha aceitado e escreveu nas últimas 24 h: foi sem o convite pago">sem convite (janela aberta)</span>
                      : <span className="leve">—</span>)}</td>
                  {/* #1620: o material personalizado mostra as artes SEMPRE ("1 de 3" = a primeira chegou na mensagem paga) */}
                  <td>{l.resposta === 'quero' || l.sem_convite || l.personalizado ? l.imagens : <span className="leve">—</span>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
      {lista && lista.avisos && lista.avisos.length > 0 && (
        <>
          <h2>Avisos à equipe · últimos 30 dias</h2>
          <table className="tabela">
            <thead><tr><th>Para</th><th>Aviso</th><th>Situação</th><th>Quando</th><th>Criado</th></tr></thead>
            <tbody>
              {lista.avisos.map((a) => (
                <tr key={a.id}>
                  <td>{a.para} <span className="leve">{a.numero}</span></td>
                  <td>{TIPO_AVISO[a.tipo] || a.tipo}</td>
                  <td><span className={'selo ' + ESTADO_AVISO[a.estado][1]}>{ESTADO_AVISO[a.estado][0]}</span>
                    {a.estado === 'erro' && <span className="leve"> {a.erro}</span>}</td>
                  <td>{a.em ? quando(a.em) : <span className="leve">—</span>}</td>
                  <td>{quando(a.criado_em)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
      {lista && lista.chamados && lista.chamados.length > 0 && (
        <>
          <h2>Chamados no WhatsApp · últimos 30 dias</h2>
          <table className="tabela">
            <thead><tr><th>Chamado</th><th>Para</th><th></th><th>O quê</th><th>Situação</th><th>Quando</th></tr></thead>
            <tbody>
              {lista.chamados.map((c) => (
                <tr key={c.id}>
                  <td>{c.referencia} <span className="leve">{c.titulo}</span></td>
                  <td><span className="leve">{c.numero}</span></td>
                  <td>{c.sentido === 'saiu' ? '→' : '←'}</td>
                  <td>{CLASSE_CHAMADO[c.classe] || c.classe}{c.resultado === 'nao_ficou_bom' ? ': não ficou bom' : ''}
                    <div className="leve">{c.texto}</div></td>
                  <td><span className={'selo ' + (ESTADO_CHAMADO[c.estado] || ['', ''])[1]}>{(ESTADO_CHAMADO[c.estado] || [c.estado])[0]}</span>
                    {c.estado === 'erro' && <span className="leve"> {c.erro}</span>}
                    {c.estado === 'arquivo_recusado' && c.motivo && <span className="leve"> {c.motivo}</span>}</td>
                  <td>{quando(c.em || c.criado_em)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </section>
  )
}
