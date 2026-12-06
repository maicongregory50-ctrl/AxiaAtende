// CÓPIA de C:\AxiaGestao\frontend\src\components\ui\Abas.jsx (#2432): o mesmo componente, sem roteador (`para` vira <a href>).
import { Icone } from './icones/icones'

// A peça de abas do padrão (#2417, docs/specs/2026-12-04-abas-padrao.md).
//
// TRÊS REGRAS, e as três existem porque trocar de aba fazia a tela "mexer" (dono, 04/12):
//   1. Nada muda de tamanho entre a aba escolhida e as outras: borda, peso, fonte e espaçamento são iguais;
//      só a cor e o fundo mudam (D2).
//   2. O cabeçalho (título e ações) tem altura fixa e o mesmo contêiner em toda página (CabecalhoComAbas).
//   3. Texto ou controle que só existe numa aba fica ABAIXO das abas, ou com o lugar reservado.
//
// Duas variantes (D1):
//   pasta       a barra principal, logo abaixo do título da página.
//   segmentado  o seletor de segundo nível (dentro de aba, cartão, modal ou barra de filtros): botões compactos
//               do #2418, o escolhido em verde. Aceita grupos com rótulo (Impostos: Recolher / Apurar / Cadastro).
//
// itens: [{ chave, rotulo, para?, extra?, icone? }]  — `para` navega (rota); sem ele, `onChange(chave)`.
// Aba escondida por permissão: a tela filtra a lista antes de passar.

export const CONTEINER_DA_PAGINA = { padding: '20px 28px', maxWidth: 'none', margin: '0 auto' }

export function CabecalhoComAbas({ titulo, acoes = null }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', height: 38, marginBottom: 16, gap: 12 }}>
      <h1 style={{ fontSize: 17, fontWeight: 600, margin: 0, lineHeight: '38px', whiteSpace: 'nowrap' }}>{titulo}</h1>
      <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>{acoes}</div>
    </div>
  )
}

function Rotulo({ item, tamanhoIcone }) {
  return (
    <>
      {item.icone && <Icone nome={item.icone} size={tamanhoIcone} />}
      {item.rotulo}
      {item.extra}
    </>
  )
}

function abaPasta(item, on, onChange) {
  const estilo = {
    display: 'inline-flex', alignItems: 'center', gap: 8, height: 46, boxSizing: 'border-box', flex: 'none',
    padding: '10px 22px', fontSize: 15, fontWeight: 600, textDecoration: 'none', whiteSpace: 'nowrap',
    borderRadius: '8px 8px 0 0', border: '1px solid var(--border)',
    borderBottom: `3px solid ${on ? 'var(--primary)' : 'transparent'}`,
    background: on ? 'var(--surface)' : 'var(--bg)',
    color: on ? 'var(--primary)' : 'var(--text)',
    cursor: 'pointer', fontFamily: 'inherit',
  }
  const props = { role: 'tab', 'aria-selected': on, className: 'ax-fx', style: estilo }
  if (item.para) return <a key={item.chave} href={item.para} {...props}><Rotulo item={item} tamanhoIcone={16} /></a>
  return <button key={item.chave} type="button" onClick={() => onChange?.(item.chave)} {...props}><Rotulo item={item} tamanhoIcone={16} /></button>
}

function abaSegmento(item, on, onChange, larguraIgual) {
  const classe = `btn btn-compacto ${on ? 'btn-verde' : 'btn-contorno'}${item.icone ? ' ax-fx' : ''}`
  const estilo = larguraIgual ? { flex: '1 1 0', minWidth: 0 } : { flex: 'none' }
  const props = { role: 'tab', 'aria-selected': on, className: classe, style: estilo }
  if (item.para) return <a key={item.chave} href={item.para} {...props}><Rotulo item={item} tamanhoIcone={14} /></a>
  return <button key={item.chave} type="button" onClick={() => onChange?.(item.chave)} {...props}><Rotulo item={item} tamanhoIcone={14} /></button>
}

export default function Abas({
  variante = 'pasta', itens = [], grupos = null, ativa, onChange, acoes = null, larguraIgual = false, style,
}) {
  if (variante === 'segmentado') {
    const lista = (xs) => (
      <div role="tablist" style={{ display: 'inline-flex', gap: 4, alignItems: 'center', ...(larguraIgual ? { width: '100%' } : {}) }}>
        {xs.map((it) => abaSegmento(it, it.chave === ativa, onChange, larguraIgual))}
      </div>
    )
    return (
      <div style={{ display: 'flex', alignItems: 'flex-end', gap: 14, flexWrap: 'nowrap', overflowX: 'auto', ...style }}>
        {grupos
          ? grupos.map((g) => (
            <div key={g.rotulo} style={{ display: 'inline-flex', flexDirection: 'column', gap: 4, flex: 'none' }}>
              <span style={{ fontSize: 10.5, color: 'var(--muted)', textTransform: 'uppercase', letterSpacing: '.04em' }}>{g.rotulo}</span>
              {lista(g.itens)}
            </div>
          ))
          : lista(itens)}
        {acoes && <div style={{ marginLeft: 'auto', display: 'flex', gap: 8, alignItems: 'center', flex: 'none' }}>{acoes}</div>}
      </div>
    )
  }
  return (
    <div style={{ display: 'flex', alignItems: 'flex-end', gap: 6, borderBottom: '1px solid var(--border)', marginBottom: 16, ...style }}>
      {/* a fileira desce 1 px sobre a linha de baixo: a aba escolhida "abre" para o conteúdo */}
      <div role="tablist" style={{ display: 'flex', gap: 6, flexWrap: 'nowrap', marginBottom: -1 }}>
        {itens.map((it) => abaPasta(it, it.chave === ativa, onChange))}
      </div>
      {acoes && <div style={{ marginLeft: 'auto', display: 'flex', gap: 8, alignItems: 'center', paddingBottom: 6 }}>{acoes}</div>}
    </div>
  )
}
