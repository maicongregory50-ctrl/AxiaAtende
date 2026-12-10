// A Recepcao (#950): quem chamou no 49 3664 0121, o que escolheu e para quem foi mandado.
// #969: quem ja esta no cadastro do ERP aparece com o nome, o papel e o contato (so registro).
// #1025: a coluna QUEM linka para o WhatsApp de quem chamou -- um clique e a conversa abre no
//        WhatsApp Web de quem esta na tela. O endereco vem PRONTO do servidor, no campo `conversar`:
//        esta tela nao sabe formar endereco de WhatsApp, e e de proposito -- sem o campo nao ha link
//        (nunca um link morto), e tirar o campo do backend apaga o recurso inteiro daqui.
// #1205: clicar na linha (fora da coluna QUEM, que continua sendo o link) abre a JANELA com a conversa
//        inteira da pessoa, so para ler. O texto do nosso lado e o exato desde 30/10/2026; o de antes
//        e o resumo, e a janela diz isso. Cada abertura fica registrada no servidor.
// Manual: docs/manuais/recepcao.md.
import React, { useEffect, useMemo, useRef, useState } from 'react'
import { pegar, quando, hora } from './api.js'
import { Icone } from './components/ui/icones/icones.jsx'

// os papeis da casa em azul, os de fora em verde (maquete aprovada do #969)
const PAPEL = {
  equipe: ['Equipe', 'int'], representante: ['Representante', 'int'], cliente: ['Cliente', ''],
  produtor: ['Produtor', ''], fornecedor: ['Fornecedor', ''],
}

// o convite a conversar, so quando o servidor mandou endereco (#1025)
function Conversar({ para, className, children }) {
  if (!para) return null
  return <a className={className} href={para} target="_blank" rel="noopener noreferrer"
    title="Abrir a conversa no seu WhatsApp Web">{children}</a>
}

function Quem({ l }) {
  if (l.cadastro) {
    const c = l.cadastro
    const contato = c.contato_setor && `contato ${c.contato_setor}${c.contato_nome ? ': ' + c.contato_nome : ''}`
    return <>
      {c.nome} <span className="cod">· {c.codigo}</span>{' '}
      <Conversar para={l.conversar} className="zap">Conversar no WhatsApp</Conversar><br />
      {c.papeis.map((p) => <span key={p} className={'chip ' + (PAPEL[p] || [p, ''])[1]}>{(PAPEL[p] || [p])[0]}</span>)}
      {/* #2284 (D4): a faixa de hoje do cliente (do ERP, #2282) e o grupo quando ele tem mais de uma unidade */}
      {l.faixa && <span className="chip">faixa {l.faixa}</span>}
      {l.grupo && <span className="chip">grupo {l.grupo}</span>}
      {contato && <span className="chip">{contato}</span>}
    </>
  }
  return <>
    {/* o numero continua mascarado; quem carrega o numero inteiro e o endereco do link (#1025) */}
    {l.conversar
      ? <Conversar para={l.conversar} className="zap-num">{l.numero}</Conversar>
      : l.numero} <span className="leve">{l.perfil ? `(${l.perfil})` : ''}</span>
    {l.cadastros === 0 && <><br /><span className="chip fora">{l.tipo === 'candidato' ? 'candidato · fora do cadastro' : 'fora do cadastro'}</span></>}
    {l.cadastros > 1 && <><br /><span className="chip duvida">número em {l.cadastros} cadastros</span></>}
  </>
}

function Leitura({ leitura }) {
  if (!leitura) return <p className="leve">A leitura do cadastro não está ligada: ninguém é reconhecido ainda.</p>
  return <p className="leve">
    {leitura.lida_em ? <>Cadastro lido em {quando(leitura.lida_em)} ({leitura.linhas} números).</> : 'O cadastro ainda não foi lido.'}
    {leitura.erro && <span className="erro-leve"> A última leitura falhou: {leitura.erro}.</span>}
  </p>
}

const ENTREGA = { aceita: 'aceita', enviada: 'enviada', entregue: 'entregue', lida: 'lida', falhou: 'falhou' }

// #1205: a janela da conversa. So le: nao ha campo de resposta, e e de proposito (#989).
function Janela({ id, fechar }) {
  const [c, setC] = useState(null)
  const [erro, setErro] = useState('')
  const destaque = useRef(null)

  useEffect(() => {
    // #1238: a linha da equipe nao tem conversa; a janela le a pessoa pelo numero
    const rota = String(id).startsWith('pessoa:') ? '/recepcao/pessoa/' + String(id).slice(7) : '/recepcao/conversa/' + id
    const ler = () => pegar(rota).then(setC).catch((e) => setErro(e.message))
    ler()
    const relogio = setInterval(ler, 10000)   // #1104: a conversa em tempo real, enquanto a janela esta aberta
    const tecla = (e) => { if (e.key === 'Escape') fechar() }
    window.addEventListener('keydown', tecla)
    return () => { clearInterval(relogio); window.removeEventListener('keydown', tecla) }
  }, [id])

  const rolou = useRef(false)
  useEffect(() => {   // abre ja no atendimento clicado (uma vez; a releitura de 10 s nao puxa a rolagem)
    if (destaque.current && !rolou.current) { destaque.current.scrollIntoView({ block: 'start' }); rolou.current = true }
  }, [c])

  let primeiro = true
  return (
    <div className="janela-fundo" onClick={fechar}>
      <div className="janela" role="dialog" aria-modal="true" onClick={(e) => e.stopPropagation()}>
        <div className="janela-topo">
          <div>
            <b>{c ? c.pessoa.nome : 'Conversa'}</b>{c && c.pessoa.codigo && <span className="cod"> · {c.pessoa.codigo}</span>}
            {c && <span className="leve"> {c.pessoa.numero}</span>}
          </div>
          <button className="btn btn-texto btn-so-icone" onClick={fechar} aria-label="Fechar" title="Fechar"><Icone nome="fechar" size={16} /></button>
        </div>
        <div className="janela-corpo">
          {erro && <p className="aviso erro">{erro}</p>}
          {!c && !erro && <p className="leve">Lendo…</p>}
          {c && c.itens.length === 0 && <p className="leve">Nenhuma mensagem desta pessoa.</p>}
          {c && c.itens.map((i, k) => {
            let ref = null
            if (i.destaque && primeiro) { ref = destaque; primeiro = false }
            if (i.lado === 'marco') {
              return <div key={k} ref={ref} className={'marco' + (i.destaque ? ' em-destaque' : '')}>
                <span>{quando(i.quando)} · {i.texto}</span></div>
            }
            return (
              <div key={k} ref={ref} className={'balao ' + i.lado + (i.destaque ? ' em-destaque' : '') + (i.resumo ? ' resumo' : '')}>
                <div className="balao-texto">{i.texto || <span className="leve">(sem texto)</span>}</div>
                {i.opcoes.length > 0 && <div className="balao-opcoes">{i.opcoes.map((o) => <span key={o}>{o}</span>)}</div>}
                <div className="balao-pe">
                  {i.resumo && <span title="Envio de antes de 30/10/2026: o texto exato não era guardado">resumo · </span>}
                  {hora(i.quando)}
                  {i.lado === 'nos' && i.estado && <span className={i.estado === 'falhou' ? 'falhou' : ''}> · {ENTREGA[i.estado] || i.estado}</span>}
                </div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}

// #2284 (D8): os seis sinais, e o setimo do #2543 (cadastro a conferir). O "parou no meio" do menu e o mais fraco (cinza) e nao conta em "pedem atencao".
const SINAL = {
  sem_saida: ['OlivIA sem saída', 'r', 'A OlivIA conversou e a pessoa ficou sem contato, sem ficha e sem resposta final. Vale ler a conversa.'],
  recusada: ['fala recusada', 'r', 'A OlivIA ia dizer algo que não pode, e o sistema trocou a frase.'],
  nao_saiu: ['algo não saiu', 'r', 'Uma mensagem, uma ficha ou um relatório nosso não chegou.'],
  nao_atendido: ['não foi atendido', 'r', 'A pessoa respondeu Não à pesquisa, ou avaliou Ruim.'],
  voltou_parou: ['voltou e parou', 'a', 'Cliente da carteira que respondeu a um envio e não continuou, sem ficha e sem relatório. É a hora de ligar.'],
  cadastro_a_conferir: ['cadastro a conferir', 'a', 'A pessoa disse ser outra que não o contato do cadastro, e a conversa terminou sem ir a um setor. Corrija o contato no ERP.'],
  parou_menu: ['parou no meio', '', 'Entrou no menu e não escolheu até o fim. A maioria é desistência.'],
}
const forte = (l) => l.sinais.some((s) => s !== 'parou_menu')
const BEM = ['contato', 'ficha', 'relatorio', 'curriculo', 'imagem', 'encerrou']
const QUALQUER = '(pede atenção)'

// D10: os filtros somam; cada opcao conta o que os OUTROS deixam passar (o mesmo jeito da tela de Envios)
const FILTROS = [
  ['tipo', 'Todo tipo de pessoa', (l) => [l.tipo]],
  ['assunto', 'Todo assunto', (l) => [l.assunto.codigo]],
  ['atendeu', 'Todo atendimento', (l) => [l.atendeu.rotulo || '(sem atendimento)']],
  ['terminou', 'Todo desfecho', (l) => [l.terminou.rotulo.replace(/ (de|a) .*$/, '')]],
  ['atencao', 'Toda atenção', (l) => [...(forte(l) ? [QUALQUER] : []), ...l.sinais.map((s) => SINAL[s][0]), ...(l.sinais.length ? [] : ['(sem sinal)'])]],
  ['faixa', 'Toda faixa', (l) => [l.faixa || '(sem faixa)']],
]

function semAcento(t) { return (t || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase() }

export default function Recepcao() {
  const [dias, setDias] = useState(7)   // D12: abre nos ultimos 7 dias, em tudo
  const [filtro, setFiltro] = useState({ tipo: '', assunto: '', atendeu: '', terminou: '', atencao: '', faixa: '' })
  const [busca, setBusca] = useState('')
  const [d, setD] = useState(null)
  const [erro, setErro] = useState('')
  const [aberta, setAberta] = useState(null)   // #1205: o id da conversa na janela

  useEffect(() => {
    pegar('/recepcao?' + new URLSearchParams({ dias })).then(setD).catch((e) => setErro(e.message))
  }, [dias])

  // D13: quem filtra e a tela
  const passa = (l, menos) => {
    for (const [k, , valores] of FILTROS) if (k !== menos && filtro[k] && !valores(l).includes(filtro[k])) return false
    if (busca) {
      const q = semAcento(busca)
      const c = l.cadastro || {}
      const onde = [c.nome, c.contato_nome, String(c.codigo || ''), l.perfil, l.grupo].map(semAcento)
      if (!onde.some((t) => t.includes(q))) return false
    }
    return true
  }
  const linhas = useMemo(() => (d ? d.linhas.filter((l) => passa(l, null)) : []), [d, filtro, busca])
  const opcoes = useMemo(() => {
    const r = {}
    if (!d) return r
    for (const [k, , valores] of FILTROS) {
      const n = {}
      for (const l of d.linhas) if (passa(l, k)) for (const v of valores(l)) n[v] = (n[v] || 0) + 1
      if (filtro[k] && !(filtro[k] in n)) n[filtro[k]] = 0
      r[k] = Object.entries(n).sort((a, b) => a[0].localeCompare(b[0], 'pt-BR'))
    }
    return r
  }, [d, filtro, busca])

  // D11: quatro cartoes, sobre o que esta filtrado
  const c = { atendidas: 0, olivia: 0, bem: 0, atencao: 0 }
  for (const l of linhas) {
    if (l.atendeu.quem) c.atendidas += 1
    if (l.atendeu.quem === 'OlivIA') c.olivia += 1
    if (BEM.includes(l.terminou.codigo) && !forte(l)) c.bem += 1
    if (forte(l)) c.atencao += 1
  }

  return (
    <section className="atende">
      <h1>Recepção</h1>
      <p className="sub">Quem falou com o 49 3664 0121 (chamou, respondeu um envio ou tocou num botão), uma linha por
        pessoa: o assunto, quem atendeu, como terminou e o que pede atenção. Quem só recebeu mensagem nossa não
        aparece aqui: está na tela de Envios. O clique na linha abre o histórico inteiro da pessoa.</p>
      <div className="filtros">
        <select value={dias} onChange={(e) => setDias(Number(e.target.value))}>
          <option value={1}>Hoje e ontem</option><option value={7}>Últimos 7 dias</option>
          <option value={30}>Últimos 30 dias</option>
        </select>
        {d && FILTROS.map(([k, todos]) => (
          <select key={k} value={filtro[k]} onChange={(e) => setFiltro((f) => ({ ...f, [k]: e.target.value }))}>
            <option value="">{todos}</option>
            {opcoes[k].map(([v, n]) => <option key={v} value={v}>{v} ({n})</option>)}
          </select>))}
        <input className="busca-envios" type="search" placeholder="Pessoa, empresa ou código" value={busca}
          onChange={(e) => setBusca(e.target.value)} />
        {d && <span className="leve">{linhas.length} de {d.linhas.length}</span>}
      </div>
      {erro && <p className="aviso erro">{erro}</p>}
      {d && (
        <>
          <div className="cartoes">
            <div className="cartao"><span>Pessoas atendidas</span><b>{c.atendidas}</b></div>
            <div className="cartao"><span>Atendidas pela OlivIA</span><b>{c.olivia}</b></div>
            <div className="cartao"><span>Terminaram bem</span><b>{c.bem}</b></div>
            <div className="cartao alerta abre" title="Mostrar só as que pedem atenção"
              onClick={() => setFiltro((f) => ({ ...f, atencao: f.atencao === QUALQUER ? '' : QUALQUER }))}>
              <span>Pedem atenção</span><b>{c.atencao}</b></div>
          </div>
          <Leitura leitura={d.leitura} />
          {d.cartoes?.anuncio_desconhecido > 0 && <p className="erro-leve">
            {d.cartoes.anuncio_desconhecido === 1 ? '1 pessoa chegou' : `${d.cartoes.anuncio_desconhecido} pessoas chegaram`} por um anúncio
            que o atendimento não conhece (nem vaga, nem anúncio do Marketing marcado para um atendimento). Se era o
            de cooperantes, confira no Marketing se ele leva ao atendimento de cooperante.</p>}
          <table className="tabela">
            <thead><tr><th>Última mensagem</th><th>Quem</th><th>Assunto</th><th>Quem atendeu</th><th>Como terminou</th><th>Atenção</th></tr></thead>
            <tbody>
              {linhas.length === 0 && <tr><td colSpan={6} className="vazio">Ninguém neste período com estes filtros.</td></tr>}
              {linhas.map((l, i) => (
                <tr key={i} className="abre" onClick={() => setAberta('pessoa:' + l.pessoa)} title="Ler o histórico inteiro">
                  <td>{quando(l.quando)}{l.atendimentos > 1 && <><br /><span className="leve">{l.atendimentos} atendimentos</span></>}</td>
                  {/* a coluna QUEM continua sendo o link do WhatsApp Web: o clique nela nao abre a janela */}
                  <td onClick={(e) => e.stopPropagation()} className="sem-janela"><Quem l={l} /></td>
                  <td title={l.caminho.length ? l.caminho.join(' › ') : undefined}>{l.assunto.rotulo}</td>
                  <td>{l.atendeu.rotulo || <span className="leve">—</span>}</td>
                  <td>{l.terminou.codigo === 'andamento' ? <span className="leve">{l.terminou.rotulo}</span> : l.terminou.rotulo}
                    {l.pesquisa && <> <span className={'selo ' + (/Não|Ruim/.test(l.pesquisa) ? 'r' : 'v')}>{l.pesquisa}</span></>}
                    {l.pendente && <> <span className="selo a">{l.pendente}</span></>}</td>
                  <td>{l.sinais.map((s) => <span key={s} className={'selo ' + SINAL[s][1]} title={(s === 'cadastro_a_conferir' && l.a_conferir) || SINAL[s][2]}>{SINAL[s][0]} </span>)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
      {aberta && <Janela id={aberta} fechar={() => setAberta(null)} />}
    </section>
  )
}
