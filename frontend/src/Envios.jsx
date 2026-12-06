// Envios (#950; #2279, 02/12/2026): tres guias. Clientes e a fila so, com filtros de pesquisa (EnviosClientes.jsx);
// Equipes sao os avisos a equipe (#1188) e Chamados o chamado no WhatsApp (#1222), como eram no pe da pagina.
// O envio nasce no AxiaMarketing (Publicacoes) e e aprovado la. Manual: docs/manuais/envios.md.
import React, { useEffect, useState } from 'react'
import { mandar, pegar, quando } from './api.js'
import EnviosClientes from './EnviosClientes.jsx'
import { Icone } from './components/ui/icones/icones.jsx'
import Abas from './components/ui/Abas.jsx'

const NOTA = { GREEN: 'verde', YELLOW: 'amarela', RED: 'vermelha', UNKNOWN: 'sem leitura' }
const GUIAS = [['clientes', 'Clientes'], ['equipes', 'Equipes'], ['chamados', 'Chamados']]
const GUIA_GUARDADA = 'axiaatende.envios.guia'   // D1: a guia aberta e lembrada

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

export default function Envios() {
  const [lista, setLista] = useState(null)
  const [guia, setGuia] = useState(() => {
    const g = window.localStorage.getItem(GUIA_GUARDADA)
    return GUIAS.some(([k]) => k === g) ? g : 'clientes'
  })
  const [erro, setErro] = useState('')

  function carregar() { pegar('/envios').then(setLista).catch((e) => setErro(e.message)) }
  useEffect(carregar, [])
  function abrir(g) { setGuia(g); window.localStorage.setItem(GUIA_GUARDADA, g) }

  // #1169: o "segurar tudo", que para os convites de todos
  async function segurarTudo(ligado) {
    if (ligado && !window.confirm('Segurar TODO o envio à carteira? Nenhum convite sai, de envio nenhum, e todo pedido novo do marketing entra suspenso.')) return
    try { await mandar('PUT', '/ajustes/segurar-envio', { ligado }); carregar() }
    catch (e) { setErro(e.message) }
  }

  return (
    <section className="atende">
      <h1>Envios</h1>
      <p className="sub">O Marketing pede o envio e você aprova lá, em Publicações. Aqui o envio é acompanhado, cliente
        por cliente: onde cada mensagem parou. Sai em lotes de até 20 por dia, só com a nota do número em verde.</p>
      {erro && <p className="aviso erro">{erro}</p>}
      {lista && lista.segurado && lista.segurado.ligado && (
        <p className="aviso erro"><b>Envio à carteira SEGURADO</b>
          {lista.segurado.em ? ` desde ${quando(lista.segurado.em)}` : ''}{lista.segurado.por ? ` por ${lista.segurado.por}` : ''}.
          {' '}Nenhum convite sai, e todo pedido novo entra suspenso.</p>)}
      <Abas itens={GUIAS.map(([k, rot]) => ({ chave: k, rotulo: rot }))} ativa={guia} onChange={abrir} acoes={
        <span className="guias-fim">
          {lista && lista.nota && <span className="leve">Nota do número: <b>{NOTA[lista.nota.nota]}</b></span>}
          {lista && lista.segurado && (lista.segurado.ligado
            ? <button className="btn btn-contorno" onClick={() => segurarTudo(false)}>Soltar o envio</button>
            : <button className="btn btn-contorno" onClick={() => segurarTudo(true)}>Segurar tudo</button>)}
        </span>
      } />
      {guia === 'clientes' && <EnviosClientes segurado={lista && lista.segurado} aoMudar={carregar} />}
      {guia === 'equipes' && lista && !(lista.avisos || []).length && <p className="vazio">Nenhum aviso à equipe nos últimos 30 dias.</p>}
      {guia === 'chamados' && lista && !(lista.chamados || []).length && <p className="vazio">Nenhum chamado no WhatsApp nos últimos 30 dias.</p>}
      {guia === 'equipes' && lista && (lista.avisos || []).length > 0 && (
        <>
          <p className="leve">Avisos à equipe · últimos 30 dias</p>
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
      {guia === 'chamados' && lista && (lista.chamados || []).length > 0 && (
        <>
          <p className="leve">Chamados no WhatsApp · últimos 30 dias</p>
          <table className="tabela">
            <thead><tr><th>Chamado</th><th>Para</th><th></th><th>O quê</th><th>Situação</th><th>Quando</th></tr></thead>
            <tbody>
              {lista.chamados.map((c) => (
                <tr key={c.id}>
                  <td>{c.referencia} <span className="leve">{c.titulo}</span></td>
                  <td><span className="leve">{c.numero}</span></td>
                  <td>{c.sentido === 'saiu' ? <Icone nome="seta" size={14} title="Saiu" /> : <Icone nome="voltar" size={14} title="Chegou" />}</td>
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
