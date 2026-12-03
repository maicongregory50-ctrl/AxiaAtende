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
import React, { useEffect, useRef, useState } from 'react'
import { pegar, quando, hora } from './api.js'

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
      {contato && <span className="chip">{contato}</span>}
    </>
  }
  return <>
    {/* o numero continua mascarado; quem carrega o numero inteiro e o endereco do link (#1025) */}
    {l.conversar
      ? <Conversar para={l.conversar} className="zap-num">{l.numero}</Conversar>
      : l.numero} <span className="leve">{l.perfil ? `(${l.perfil})` : ''}</span>
    {l.cadastros === 0 && <><br /><span className="chip fora">fora do cadastro</span></>}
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

const ESTADO = {
  sim: ['Sim', 'v'], nao: ['Não · você foi avisado', 'r'], perguntado: ['perguntado, sem resposta', ''],
  pergunta_marcada: ['pergunta às', ''], parou: ['parou no meio', 'a'], encerrou: ['encerrou', ''],
  em_curso: ['escolhendo agora', ''], coberta: ['já perguntado hoje, em outra conversa', ''],
  sem_pergunta: ['não perguntado (mais de 24h sem mensagem)', ''],
  curriculo: ['currículo recebido', 'v'], sem_curriculo: ['sem currículo', ''],   // #1098, o Trabalhe conosco
  imagem: ['imagem recebida', 'v'], logo: ['logo recebida', 'v'],                  // #1097, a equipe pelo Foto do campo
  equipe: ['equipe', ''],                                                          // #1249, quem e da casa falou
  contato: ['mandou mensagem, sem atendimento', ''],                               // #1249/#2284: escreveu ou tocou, sem virar atendimento
}

// a nota da pesquisa, em tres botoes (#969, 11/10/2026): o Ruim tambem avisa o gestor
const NOTA = { 3: ['Bom', 'v'], 2: ['Normal', ''], 1: ['Ruim · você foi avisado', 'r'] }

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
          <button className="fantasma" onClick={fechar} aria-label="Fechar">✕</button>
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

export default function Recepcao() {
  const [dias, setDias] = useState(7)
  const [motivo, setMotivo] = useState('')
  const [situacao, setSituacao] = useState('')
  const [quem, setQuem] = useState('')
  const [d, setD] = useState(null)
  const [erro, setErro] = useState('')
  const [aberta, setAberta] = useState(null)   // #1205: o id da conversa na janela

  useEffect(() => {
    const q = new URLSearchParams({ dias, motivo, situacao, quem })
    pegar('/recepcao?' + q).then(setD).catch((e) => setErro(e.message))
  }, [dias, motivo, situacao, quem])

  return (
    <section className="atende">
      <h1>Recepção</h1>
      <p className="sub">Um contato por número: quem falou com o 49 3664 0121 (chamou, respondeu ou tocou num botão),
        pela última mensagem em qualquer sentido, com o último atendimento e o que ficou pendente. Quem só
        recebeu mensagem nossa não aparece aqui: está na tela de Envios. O clique abre o histórico
        inteiro da pessoa, atualizando sozinho enquanto a janela está aberta.</p>
      <div className="filtros">
        <select value={dias} onChange={(e) => setDias(Number(e.target.value))}>
          <option value={1}>Hoje e ontem</option><option value={7}>Últimos 7 dias</option>
          <option value={30}>Últimos 30 dias</option>
        </select>
        <select value={motivo} onChange={(e) => setMotivo(e.target.value)}>
          <option value="">Todos os motivos</option>
          {d && d.motivos.map((m) => <option key={m.chave} value={m.chave}>{m.rotulo}</option>)}
        </select>
        <select value={situacao} onChange={(e) => setSituacao(e.target.value)}>
          <option value="">Toda situação</option><option value="parou">Parou no meio</option>
          <option value="curriculo">Currículo recebido</option><option value="sem_curriculo">Sem currículo</option>
          <option value="imagem">Imagem recebida</option><option value="logo">Logo recebida</option>
          <option value="nao">Disse que não foi atendido</option><option value="sim">Disse que foi atendido</option>
          <option value="equipe">Só a equipe</option>
          <option value="olivia">OlivIA falou</option><option value="sem_saida">OlivIA · sem saída</option>
        </select>
        <select value={quem} onChange={(e) => setQuem(e.target.value)}>
          <option value="">Todos (cadastro e fora dele)</option><option value="cadastro">Só quem está no cadastro</option>
          <option value="fora">Só quem não está</option>
        </select>
      </div>
      {erro && <p className="aviso erro">{erro}</p>}
      {d && (
        <>
          <div className="grupo">No período escolhido</div>
          <div className="cartoes">
            <div className="cartao"><span>Contatos</span><b>{d.cartoes.contatos}{d.cartoes.equipe ? ` · ${d.cartoes.equipe} da equipe` : ''}</b></div>
            <div className="cartao"><span>Atendimentos</span><b>{d.cartoes.chegaram}</b></div>
            <div className="cartao"><span>Do nosso cadastro</span><b>{d.cartoes.do_cadastro}</b></div>
            <div className="cartao"><span>Receberam o link</span><b>{d.cartoes.receberam_link}</b></div>
            <div className="cartao alerta"><span>Pararam no meio</span><b>{d.cartoes.pararam_no_meio}</b></div>
            <div className="cartao"><span>Disseram que foram atendidos</span><b>{d.cartoes.disseram_sim}</b></div>
            <div className="cartao alerta"><span>Disseram que não</span><b>{d.cartoes.disseram_nao}</b></div>
            <div className="cartao"><span>IA acertou / errou</span><b>{d.cartoes.ia_acertou} / {d.cartoes.ia_errou}</b></div>
            {/* #1520: onde a OlivIA falou, e quantas ela nao levou a lugar nenhum (o vigia das 23:40) */}
            {d.cartoes.olivia_falou > 0 && <div className="cartao"><span>OlivIA falou</span><b>{d.cartoes.olivia_falou}</b></div>}
            {d.cartoes.olivia_sem_saida > 0 && <div className="cartao alerta"><span>OlivIA · sem saída</span><b>{d.cartoes.olivia_sem_saida}</b></div>}
            {d.cartoes.campo > 0 && <div className="cartao"><span>Fotos do campo (equipe)</span><b>{d.cartoes.campo}{d.cartoes.campo_catalogadas ? ` · ${d.cartoes.campo_catalogadas} no catálogo` : ''}</b></div>}
          </div>
          <Leitura leitura={d.leitura} />
          <table className="tabela">
            <thead><tr><th>Última mensagem</th><th>Quem</th><th>Último atendimento</th><th>Mandado para</th><th>Situação</th></tr></thead>
            <tbody>
              {d.linhas.length === 0 && <tr><td colSpan={5} className="vazio">Nenhum contato neste período.</td></tr>}
              {d.linhas.map((l, i) => (
                <tr key={i} className="abre" onClick={() => setAberta('pessoa:' + l.pessoa)} title="Ler o histórico inteiro">
                  <td>{quando(l.quando)}<br /><span className="leve">
                    {l.recebidas ? `${l.recebidas} recebida${l.recebidas > 1 ? 's' : ''}` : ''}
                    {l.recebidas && l.enviadas ? ' · ' : ''}
                    {l.enviadas ? `${l.enviadas} enviada${l.enviadas > 1 ? 's' : ''}` : ''}</span></td>
                  {/* a coluna QUEM continua sendo o link do WhatsApp Web: o clique nela nao abre a janela */}
                  <td onClick={(e) => e.stopPropagation()} className="sem-janela"><Quem l={l} /></td>
                  <td>{l.caminho.join(' › ') || <span className="leve">{l.id ? '— só chegou' : '—'}</span>}{l.ia === true && <span className="leve"> · IA acertou</span>}</td>
                  <td>{l.destino || <span className="leve">—</span>}</td>
                  <td><span className={'selo ' + ESTADO[l.estado][1]}>
                    {ESTADO[l.estado][0]}{l.estado === 'pergunta_marcada' ? ' ' + hora(l.pergunta_em) : ''}
                    {l.estado === 'nao' && l.aviso_nao_em ? ' ' + hora(l.aviso_nao_em) : ''}</span>
                    {l.pendente && <> <span className="selo a">{l.pendente}</span></>}
                    {l.olivia && <> <span className={'selo ' + (l.saida === 'sem_saida' ? 'r' : '')}>
                      {l.saida === 'sem_saida' ? 'OlivIA falou · sem saída' : 'OlivIA falou'}</span></>}
                    {NOTA[l.satisfacao] && <> <span className={'selo ' + NOTA[l.satisfacao][1]}>{NOTA[l.satisfacao][0]}</span></>}</td>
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
