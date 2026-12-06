// As tres telas do AxiaAtende (#950): Recepcao, Envios e Destinos -- e Custos (#1223) e Chaves (#2436), so para o dono. Menu lateral no modelo do
// AxiaMarketing e do AxiaGestao.
import React, { useEffect, useState } from 'react'
import { Icone } from './components/ui/icones/icones.jsx'
import { aoPerderSessao, mandar, pegar } from './api.js'
import { alternarTema, temaAtual } from './tema.js'
import Entrar from './Entrar.jsx'
import Recepcao from './Recepcao.jsx'
import Envios from './Envios.jsx'
import Destinos from './Destinos.jsx'
import Custos from './Custos.jsx'
import Chaves from './Chaves.jsx'

const MENU = [
  { aba: 'recepcao', rotulo: 'Recepção', icone: 'whatsapp' },
  { aba: 'envios', rotulo: 'Envios', icone: 'enviar' },
  { aba: 'destinos', rotulo: 'Destinos', icone: 'pessoal' },
]
// #1223: a tela Custos so entra no menu de quem o servidor libera; para os outros ela nao existe.
const CUSTOS = { aba: 'custos', rotulo: 'Custos', icone: 'contas-pagar' }
// #2436: a tela Chaves, do mesmo jeito: so para quem esta em AXIAATENDE_CHAVES_LOGINS.
const CHAVES = { aba: 'chaves', rotulo: 'Chaves', icone: 'configuracao' }

export default function App() {
  const [eu, setEu] = useState(undefined) // undefined = ainda perguntando
  const [aba, setAba] = useState('recepcao')
  const [tema, setTema] = useState(temaAtual)   // #1200: so para o icone do botao sol/lua
  const [custos, setCustos] = useState(false)
  const [chaves, setChaves] = useState(false)

  useEffect(() => { pegar('/eu').then(setEu).catch(() => setEu(null)) }, [])
  useEffect(() => {
    if (eu) pegar('/custos/permitido').then((r) => setCustos(!!r.permitido)).catch(() => setCustos(false))
    if (eu) pegar('/chaves/permitido').then((r) => setChaves(!!r.permitido)).catch(() => setChaves(false))
  }, [eu])
  useEffect(() => {
    aoPerderSessao(() => setEu(null))
    return () => aoPerderSessao(null)
  }, [])

  async function sair() {
    try { await mandar('POST', '/sair') } finally { setEu(null) }
  }

  if (eu === undefined) return <div className="carregando">Abrindo…</div>
  if (!eu) return <Entrar aoEntrar={setEu} />

  return (
    <div className="casa">
      <aside className="lateral">
        <div className="marca">
          <img src="/marca/atende-balao.svg" alt="" width="30" height="30" />
          <span>AxiaAtende</span>
        </div>
        <nav>
          {[...MENU, ...(custos ? [CUSTOS] : []), ...(chaves ? [CHAVES] : [])].map(({ aba: a, rotulo, icone }) => (
            <button key={a} className={aba === a ? 'ativa' : ''} onClick={() => setAba(a)}>
              <Icone nome={icone} size={18} />
              <span>{rotulo}</span>
            </button>
          ))}
        </nav>
        <div className="quem">
          <span>{eu.nome}</span>
          <button className="link" onClick={() => setTema(alternarTema())}
                  title={tema === 'dark' ? 'Tema claro' : 'Tema escuro'}>
            <Icone nome={tema === 'dark' ? 'verao' : 'lua'} size={16} />
          </button>
          <button className="link" onClick={sair} title="Sair"><Icone nome="sair" size={16} /></button>
        </div>
      </aside>
      <main>
        {aba === 'recepcao' && <Recepcao />}
        {aba === 'envios' && <Envios />}
        {aba === 'destinos' && <Destinos />}
        {aba === 'custos' && custos && <Custos />}
        {aba === 'chaves' && chaves && <Chaves eu={eu} />}
      </main>
    </div>
  )
}
