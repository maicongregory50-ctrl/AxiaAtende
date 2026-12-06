// Chaves (#2436): o que está ligado e desligado no atendimento, agora, e o botão de ligar e desligar.
// Só para quem o servidor libera (AXIAATENDE_CHAVES_LOGINS). Números e textos só leitura; as chaves de ambiente
// (a voz da OlivIA, o porteiro, o termo) só no servidor. Manual: docs/manuais/chaves.md.
import React, { useEffect, useMemo, useState } from 'react'
import { mandar, pegar } from './api.js'
import Botao from './components/ui/Botao.jsx'
import Abas from './components/ui/Abas.jsx'

const FILTROS = [['todas', 'Todas'], ['ligadas', 'Ligadas'], ['desligadas', 'Desligadas'], ['recentes', 'Mudaram em 7 dias']]

function data(iso, comHora) {
  if (!iso) return ''
  const d = new Date(iso)
  const dia = d.toLocaleDateString('pt-BR')
  return comHora ? `${dia} ${d.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}` : dia
}

// "Desde": com a mudança registrada (tela ou script depois desta etapa), a hora e quem; antes dela, só a data e
// "script"; a chave que nunca teve linha, "nasceu ligada".
function Desde({ k }) {
  const d = k.desde
  if (k.padrao) return <span className="leve">nasceu {k.ligada ? 'ligada' : 'desligada'}</span>
  if (!d.registrado) return <>{data(d.em)} <span className="leve">· script</span></>
  return <>{data(d.em, true)} <span className="leve">· {d.por === 'tela' ? `${d.quem}, pela tela` : 'script, no servidor'}</span></>
}

function Estado({ ligada, padrao }) {
  return (
    <>
      <span className={'selo ' + (ligada ? 'v' : '')}>{ligada ? 'ligada' : 'desligada'}</span>
      {padrao && <><br /><span className="selo i" title="Nunca foi mudada: vale o que o sistema traz de fábrica">padrão</span></>}
    </>
  )
}

function Confirmar({ k, quem, fechar, feito }) {
  const ligar = !k.ligada
  const [enviando, setEnviando] = useState(false)
  const [erro, setErro] = useState('')
  async function confirmar() {
    setEnviando(true); setErro('')
    try {
      await mandar('POST', `/chaves/${encodeURIComponent(k.chave)}/${ligar ? 'ligar' : 'desligar'}`)
      feito()
    } catch (e) { setErro(e.message); setEnviando(false) }
  }
  return (
    <div className="janela-fundo" onClick={fechar}>
      <div className="janela confirmar-chave" role="dialog" aria-modal="true" onClick={(e) => e.stopPropagation()}>
        <div className="janela-corpo">
          <h2>{ligar ? 'Ligar' : 'Desligar'} “{k.nome}”?</h2>
          <p>{ligar ? k.ao_ligar : k.ao_desligar} Vale na hora, sem reiniciar.</p>
          {ligar && k.requisito && <p className="leve">{k.requisito}</p>}
          <p className="leve">Fica registrado: {quem}, {data(new Date().toISOString(), true)}. Para voltar, o mesmo botão.</p>
          {erro && <p className="aviso erro">Não {ligar ? 'liguei' : 'desliguei'}: {erro}</p>}
          <div className="botoes-janela">
            <Botao onClick={fechar}>Cancelar</Botao>
            <Botao variante={ligar ? 'verde' : 'perigo'} carregando={enviando}
                   textoCarregando={ligar ? 'Ligando…' : 'Desligando…'} onClick={confirmar}>
              {ligar ? 'Ligar' : 'Desligar'}
            </Botao>
          </div>
        </div>
      </div>
    </div>
  )
}

function Grupo({ g, abrir }) {
  const ligadas = g.todas.filter((k) => !k.muda_em && k.ligada).length
  const conta = g.todas.filter((k) => !k.muda_em).length
  return (
    <div className="bloco-chaves">
      <div className="grupo grupo-chaves">
        <span>{g.nome}</span>
        <span className="leve">{conta} chaves · {ligadas} ligadas</span>
      </div>
      <table className="tabela tabela-chaves">
        <colgroup><col style={{ width: '24%' }} /><col /><col style={{ width: 96 }} /><col style={{ width: 170 }} />
          <col style={{ width: 80 }} /><col style={{ width: 120 }} /></colgroup>
        <thead><tr><th>Chave</th><th>O que faz</th><th>Estado</th><th>Desde</th><th>Chamado</th><th /></tr></thead>
        <tbody>
          {g.chaves.map((k) => (
            <tr key={k.chave}>
              <td><b>{k.nome}</b><br /><code className="cod">{k.chave}</code></td>
              <td>{k.faz}{k.requisito && <><br /><span className="leve">{k.requisito}</span></>}</td>
              <td><Estado ligada={k.ligada} padrao={k.padrao} /></td>
              <td><Desde k={k} /></td>
              <td>{k.chamado}</td>
              <td className="direita">
                {k.muda_em ? <span className="leve">na {k.muda_em.replace(/^a /, '')}</span>
                  : (!k.ligada && k.liga_so_no_servidor)
                    ? <span className="leve" title={k.liga_so_no_servidor}>ligar no servidor</span>
                    : <Botao tamanho="compacto" onClick={() => abrir(k)}>{k.ligada ? 'Desligar' : 'Ligar'}</Botao>}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default function Chaves({ eu }) {
  const [d, setD] = useState(null)
  const [erro, setErro] = useState('')
  const [busca, setBusca] = useState('')
  const [filtro, setFiltro] = useState('todas')
  const [aberta, setAberta] = useState(null)
  const [numeros, setNumeros] = useState(false)

  function carregar() { pegar('/chaves').then(setD).catch((e) => setErro(e.message)) }
  useEffect(carregar, [])

  const grupos = useMemo(() => {
    if (!d) return []
    const termo = busca.trim().toLowerCase()
    const passa = (k) => {
      if (filtro === 'ligadas' && (!k.ligada || k.muda_em)) return false
      if (filtro === 'desligadas' && (k.ligada || k.muda_em)) return false
      if (filtro === 'recentes' && !k.recente) return false
      return !termo || [k.nome, k.faz, k.chave].some((t) => t.toLowerCase().includes(termo))
    }
    return d.grupos.map((g) => ({ ...g, todas: g.chaves, chaves: g.chaves.filter(passa) })).filter((g) => g.chaves.length)
  }, [d, busca, filtro])

  if (erro) return <section className="atende"><h1>Chaves</h1><p className="aviso erro">{erro}</p></section>
  if (!d) return <section className="atende"><h1>Chaves</h1><p className="vazio">Abrindo…</p></section>
  const c = d.contagem
  const total = c.ligadas + c.desligadas
  const mostrando = grupos.reduce((t, g) => t + g.chaves.filter((k) => !k.muda_em).length, 0)
  const contas = { todas: total, ligadas: c.ligadas, desligadas: c.desligadas, recentes: c.mudaram }
  const s = d.servidor
  return (
    <section className="atende chaves">
      <h1>Chaves</h1>
      <p className="sub">O que está ligado e desligado no atendimento, agora. Ligar ou desligar vale na hora, sem reiniciar
        nada, e fica registrado quem mudou.</p>
      <div className="cartoes">
        <div className="cartao"><span>Ligadas</span><b>{c.ligadas}</b></div>
        <div className="cartao"><span>Desligadas</span><b>{c.desligadas}</b></div>
        <div className={'cartao' + (c.mudaram ? ' alerta' : '')}><span>Mudaram em 7 dias</span><b>{c.mudaram}</b></div>
        <div className="cartao"><span>No servidor (só leitura)</span><b>{c.servidor}</b></div>
      </div>
      <div className="filtros">
        <input className="busca-envios" placeholder="Buscar pelo nome ou pelo que faz" value={busca}
               onChange={(e) => setBusca(e.target.value)} />
        <Abas variante="segmentado" ativa={filtro} onChange={setFiltro}
              itens={FILTROS.map(([k, rot]) => ({ chave: k, rotulo: `${rot} ${contas[k]}` }))} />
        <span className="leve guias-fim">mostrando {mostrando} de {total}</span>
      </div>
      {grupos.map((g) => <Grupo key={g.nome} g={g} abrir={setAberta} />)}
      {!grupos.length && <p className="vazio">Nenhuma chave com esse filtro.</p>}

      <div className="bloco-chaves">
        <div className="grupo grupo-chaves">
          <span>No servidor</span>
          <span className="leve">{s.chaves.length} chaves · só leitura: mudam por arquivo e restart</span>
        </div>
        <table className="tabela tabela-chaves">
          <colgroup><col style={{ width: '24%' }} /><col /><col style={{ width: 96 }} /><col style={{ width: 170 }} />
            <col style={{ width: 80 }} /><col style={{ width: 120 }} /></colgroup>
          <thead><tr><th>Chave</th><th>O que faz</th><th>Estado</th><th>Desde</th><th>Chamado</th><th /></tr></thead>
          <tbody>
            {s.chaves.map((k) => (
              <tr key={k.chave}>
                <td><b>{k.nome}</b><br /><code className="cod">{k.chave}</code></td>
                <td>{k.faz}</td>
                <td>{k.estado ? <span className={'selo ' + (k.estado === 'ligada' ? 'v' : '')}>{k.estado}</span>
                  : <span className="leve">{s.lido ? 'o serviço ainda não publica' : 'não consegui ler'}</span>}</td>
                <td>{s.subiu_em ? <span className="leve">o serviço subiu em {data(s.subiu_em, true)}</span> : ''}</td>
                <td>{k.chamado}</td>
                <td className="direita leve">no servidor</td>
              </tr>
            ))}
          </tbody>
        </table>
        {!s.lido && <p className="aviso erro">{s.erro}</p>}
      </div>

      <div className="cartao-ajuste numeros-chaves">
        <div className="linha-ajuste">
          <span><b>Números e textos</b> <span className="leve">· {d.numeros.length} ajustes que não são liga/desliga
            (esperas, tetos, horários, as frases fixas). Só leitura nesta tela.</span></span>
          <Botao variante="texto" tamanho="compacto" onClick={() => setNumeros(!numeros)}>{numeros ? 'Esconder' : 'Mostrar'}</Botao>
        </div>
        {numeros && (
          <table className="tabela">
            <thead><tr><th>Ajuste</th><th>O que é</th><th>Valor</th><th>Grupo</th><th>Chamado</th></tr></thead>
            <tbody>
              {d.numeros.map((n) => (
                <tr key={n.chave}>
                  <td><b>{n.nome}</b><br /><code className="cod">{n.chave}</code></td>
                  <td>{n.faz}</td>
                  <td>{n.valor || <span className="leve">—</span>}{n.padrao && <> <span className="selo i">padrão</span></>}</td>
                  <td>{n.grupo}</td><td>{n.chamado}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      <h2>Últimas mudanças</h2>
      {d.mudancas.length ? (
        <table className="tabela">
          <thead><tr><th>Quando</th><th>Chave</th><th>Mudança</th><th>Quem</th></tr></thead>
          <tbody>
            {d.mudancas.map((m, i) => (
              <tr key={i}>
                <td className="num">{data(m.em, true)}</td>
                <td>{m.nome}</td>
                <td>{m.antes || 'padrão'} → <b>{m.depois}</b></td>
                <td>{m.por === 'tela' ? `${m.quem}, pela tela` : 'script, no servidor'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      ) : <p className="vazio">Nenhuma mudança registrada ainda. O registro começou com esta tela; o que mudou antes
        aparece só com a data, em “Desde”.</p>}

      {aberta && <Confirmar k={aberta} quem={eu ? eu.nome : ''} fechar={() => setAberta(null)}
                            feito={() => { setAberta(null); carregar() }} />}
    </section>
  )
}
