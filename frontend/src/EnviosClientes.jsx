// Envios, guia Clientes (#2279): uma fila so, com filtros de pesquisa. Uma linha por envio a um cliente (destinatario
// x rajada), dos ultimos 180 dias; a situacao e o ultimo acontecimento. Filtro, busca, ordem e cartoes sao daqui
// (D12): a rota /envios/fila entrega a fila inteira. Manual: docs/manuais/envios.md.
import React, { useEffect, useMemo, useState } from 'react'
import { mandar, pegar, quando } from './api.js'
import { Icone } from './components/ui/icones/icones.jsx'

const TIPO = { material: 'Material para cliente', direta: 'Comunicação direta' }
const SELO = { voltou: 'v', lido: 'v', entregue: '', enviado: '', na_fila: '', nao_quer: 'r', nao_entregue: 'r', nao_saiu: 'a' }

// [chave, titulo, valor para ordenar]
const COLUNAS = [
  ['campanha', 'Campanha', (l) => l.campanha.rotulo],
  ['cliente', 'Cliente', (l) => (l.cliente || '').toLowerCase()],
  ['faixa', 'Faixa', (l) => l.faixa || '~'],
  ['comprador', 'Comprador', (l) => (l.comprador || '~').toLowerCase()],
  ['cidade', 'Cidade', (l) => `${l.uf || ''} ${(l.cidade || '').toLowerCase()}`],
  ['responsavel', 'Responsável', (l) => (l.responsavel || '~').toLowerCase()],
  ['situacao', 'Situação', (l) => l.situacao.rotulo],
  ['quando', 'Quando', (l) => l.situacao.quando || ''],
]

// Os filtros somam (D7): cada um vale com os outros, e a contagem de cada opcao conta o que os OUTROS deixam passar.
const FILTROS = [
  ['campanha', 'Toda campanha', (l) => l.campanha.chave],
  ['faixa', 'Toda faixa', (l) => l.faixa || '(sem faixa)'],
  ['situacao', 'Toda situação', (l) => l.situacao.rotulo],
  ['responsavel', 'Todo responsável', (l) => l.responsavel || '(sem responsável)'],
]

// No filtro, a campanha vem com o nome (o dono nao precisa ir ao Marketing para saber o que e a CAM-0009): o texto da
// rajada sem o codigo; rajadas da mesma campanha com nomes diferentes aparecem juntas, separadas por " / ".
function nomeSemCodigo(nome) {
  const t = (nome || '').replace(/^.*?CAM-\d+\s*[·:-]?\s*/i, '').replace(/^avulsa:\s*/i, '').trim()
  return t.length > 70 ? t.slice(0, 69) + '…' : t
}

function semAcento(t) { return (t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase() }

export default function EnviosClientes({ segurado, aoMudar }) {
  const [fila, setFila] = useState(null)
  const [filtro, setFiltro] = useState({ campanha: '', faixa: '', situacao: '', responsavel: '' })
  const [busca, setBusca] = useState('')
  const [ordem, setOrdem] = useState({ col: '', desc: false })   // sem coluna: a mais recente primeiro
  const [erro, setErro] = useState('')

  function carregar() { pegar('/envios/fila').then(setFila).catch((e) => setErro(e.message)) }
  useEffect(carregar, [])

  const passa = (l, menos) => {
    for (const [k, , valor] of FILTROS) if (k !== menos && filtro[k] && valor(l) !== filtro[k]) return false
    if (busca) {
      const q = semAcento(busca)
      if (!(semAcento(l.cliente).includes(q) || String(l.codigo).includes(q) || semAcento(l.comprador).includes(q))) return false
    }
    return true
  }

  const linhas = useMemo(() => {
    if (!fila) return []
    let ls = fila.linhas.filter((l) => passa(l, null))
    const col = COLUNAS.find(([k]) => k === ordem.col)
    if (col) {
      const v = col[2]
      ls = ls.slice().sort((a, b) => { const x = v(a), y = v(b); return (x < y ? -1 : x > y ? 1 : 0) * (ordem.desc ? -1 : 1) })
    }
    return ls
  }, [fila, filtro, busca, ordem])

  const opcoes = useMemo(() => {
    const r = {}
    if (!fila) return r
    for (const [k, , valor] of FILTROS) {
      const n = {}
      for (const l of fila.linhas) if (passa(l, k)) n[valor(l)] = (n[valor(l)] || 0) + 1
      if (filtro[k] && !(filtro[k] in n)) n[filtro[k]] = 0
      r[k] = Object.entries(n).sort((a, b) => a[0].localeCompare(b[0], 'pt-BR'))
    }
    return r
  }, [fila, filtro, busca])

  const nomes = useMemo(() => {
    const r = {}
    for (const l of fila ? fila.linhas : []) {
      const n = nomeSemCodigo(l.campanha.nome)
      if (!n || n === l.campanha.rotulo) continue
      r[l.campanha.chave] = r[l.campanha.chave] || []
      if (!r[l.campanha.chave].includes(n)) r[l.campanha.chave].push(n)
    }
    return r
  }, [fila])
  const rotuloOpcao = (k, v) => (k === 'campanha' && nomes[v] ? `${v} · ${nomes[v].join(' / ')}` : v)

  // D8: os cartoes somam o que esta filtrado
  const c = { enviados: 0, entregues: 0, lidos: 0, voltaram: 0, nao_querem: 0, nao_entregues: 0, na_fila: 0 }
  for (const l of linhas) {
    if (l.convidado) c.enviados += 1
    if (l.entregue) c.entregues += 1
    if (l.lido) c.lidos += 1
    const k = l.situacao.codigo
    if (k === 'voltou') c.voltaram += 1
    if (k === 'nao_quer') c.nao_querem += 1
    if (k === 'nao_entregue') c.nao_entregues += 1
    if (k === 'na_fila') c.na_fila += 1
  }
  const custo = fila ? (c.enviados * fila.preco_convite).toFixed(2).replace('.', ',') : '0'

  // D9: com uma campanha no filtro, suspender ou religar as rajadas nao terminadas dela
  const rajadas = {}
  if (fila && filtro.campanha) for (const l of fila.linhas) if (l.campanha.chave === filtro.campanha) rajadas[l.envio_id] = l.campanha.rajada
  const estados = Object.values(rajadas)
  const podeSuspender = estados.some((s) => s === 'ativo' || s === 'parado_nota')
  const podeReligar = estados.some((s) => s === 'suspenso' || s === 'parado_nota')

  async function campanha(acao) {
    const nome = filtro.campanha
    const texto = acao === 'suspender'
      ? `Suspender a ${nome}? Quem ainda não recebeu fica na fila, sem perder a posição, até a campanha ser religada.`
      : `Religar a ${nome}? Os envios dela voltam a sair nos próximos lotes.`
    if (!window.confirm(texto)) return
    try { await mandar('POST', `/envios/campanha/${acao}`, { campanha: nome }); setErro(''); carregar(); aoMudar() }
    catch (e) { setErro(e.message) }
  }

  if (!fila) return erro ? <p className="aviso erro">{erro}</p> : <p className="leve">Carregando…</p>
  if (fila.linhas.length === 0) return <p className="vazio">Nenhum envio nos últimos 180 dias. Ele nasce em Publicações, no AxiaMarketing.</p>
  return (
    <>
      {erro && <p className="aviso erro">{erro}</p>}
      <div className="filtros">
        {FILTROS.map(([k, todos]) => (
          <select key={k} value={filtro[k]} className={k === 'campanha' ? 'filtro-campanha' : undefined}
            title={k === 'campanha' && filtro.campanha ? rotuloOpcao(k, filtro.campanha) : undefined}
            onChange={(e) => setFiltro((f) => ({ ...f, [k]: e.target.value }))}>
            <option value="">{todos}</option>
            {opcoes[k].map(([v, n]) => <option key={v} value={v}>{rotuloOpcao(k, v)} ({n})</option>)}
          </select>))}
        <input className="busca-envios" type="search" placeholder="Cliente, código ou comprador" value={busca}
          onChange={(e) => setBusca(e.target.value)} />
        {filtro.campanha && podeSuspender && <button className="btn btn-contorno" onClick={() => campanha('suspender')}>Suspender a {filtro.campanha}</button>}
        {filtro.campanha && podeReligar && !(segurado && segurado.ligado) &&
          <button className="btn btn-contorno" onClick={() => campanha('religar')}>Religar a {filtro.campanha}</button>}
        <span className="leve">{linhas.length} de {fila.linhas.length}</span>
      </div>
      <div className="cartoes">
        <div className="cartao"><span>Enviados</span><b>{c.enviados}</b></div>
        <div className="cartao"><span>Entregues</span><b>{c.entregues}</b></div>
        <div className="cartao"><span>Lidos</span><b>{c.lidos}</b></div>
        <div className="cartao"><span>Voltaram</span><b>{c.voltaram}</b></div>
        <div className="cartao"><span>Não querem receber</span><b>{c.nao_querem}</b></div>
        <div className="cartao alerta"><span>Não entregues</span><b>{c.nao_entregues}</b></div>
        <div className="cartao"><span>Na fila</span><b>{c.na_fila}</b></div>
        <div className="cartao"><span>Custo US$</span><b>{custo}</b></div>
      </div>
      <table className="tabela">
        <thead><tr>{COLUNAS.map(([k, rot]) => (
          <th key={k} className="ordenavel" title="Clique para ordenar"
            onClick={() => setOrdem((o) => (o.col === k ? (o.desc ? { col: '', desc: false } : { col: k, desc: true }) : { col: k, desc: false }))}>
            {rot}{ordem.col === k ? <> <Icone nome={ordem.desc ? 'ordenar-desc' : 'ordenar-asc'} size={12} /></> : ''}</th>))}</tr></thead>
        <tbody>
          {linhas.map((l) => (
            <tr key={l.id}>
              <td className="num" title={`${l.campanha.nome}\n${TIPO[l.campanha.tipo] || l.campanha.tipo} · ${l.campanha.peca}`}>{l.campanha.rotulo}</td>
              <td>{l.codigo} · {l.cliente}</td>
              <td className="num">{l.faixa}</td>
              <td>{l.comprador}</td>
              <td>{l.cidade} {l.uf}</td>
              <td>{l.responsavel || <span className="leve">—</span>}</td>
              <td><span className={'selo ' + (l.situacao.rotulo.includes('·') ? 'a' : SELO[l.situacao.codigo] || '')}
                title={l.situacao.detalhe || undefined}>{l.situacao.rotulo}</span></td>
              <td className="num">{quando(l.situacao.quando)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  )
}
