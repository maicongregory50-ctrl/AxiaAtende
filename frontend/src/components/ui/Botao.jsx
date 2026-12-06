// CÓPIA de C:\AxiaGestao\frontend\src\components\ui\Botao.jsx (#2432): o mesmo componente, sem roteador (`para` vira <a href>).
import { useLayoutEffect, useRef, useState } from 'react'
import { Icone } from './icones/icones'

// A peça de botão do padrão (#2418, docs/specs/2026-12-04-botoes-padrao.md, D6).
//
//   <Botao variante="verde" icone="criar" para="/estoque/cadastro/novo">Novo produto</Botao>
//   <Botao variante="perigo" icone="excluir" onClick={...}>Excluir produto</Botao>
//   <Botao tamanho="compacto" icone="criar" onClick={addItem}>Item</Botao>
//   <Botao carregando={salvando} textoCarregando="Salvando…">Salvar</Botao>
//   <Botao desabilitado dica="Escolha o mês antes de gerar" icone="pdf">Gerar PDF</Botao>
//   <Botao soIcone icone="editar" dica="Editar" tamanho="compacto" onClick={...} />
//
// - variante: verde (a principal, uma por área) · contorno (as outras; padrão) · texto (leve) ·
//   perigo (contorno vermelho na tela) · perigo-cheio (só o botão que CONFIRMA a destruição) (D2).
// - tamanho: normal (34 px, ações da página) · compacto (28 px, tabela, linha, filtro, cartão) (D1).
// - icone: nome do conjunto Sólido (#2419). Só em criar, excluir, baixar, imprimir, enviar, voltar (D4);
//   16 px no normal e 14 no compacto, à esquerda.
// - carregando: o ícone vira o giro e o texto o gerúndio, SEM mudar a largura, e o botão trava (D5).
// - desabilitado: meio apagado, e `dica` diz o porquê ao passar o mouse (D5).
// - para: navega como link, sem aninhar <button> dentro de <a>.
// - soIcone: o quadrado só com ícone, para a linha da tabela; exige `dica`.
export default function Botao({
  variante = 'contorno', tamanho = 'normal', icone = null, carregando = false, textoCarregando,
  desabilitado = false, disabled = false, dica, para, soIcone = false, type = 'button', className = '', children, style,
  ...resto
}) {
  const ref = useRef(null)
  const [largura, setLargura] = useState(null)
  // Mede a largura ANTES de trocar o texto pelo gerúndio, para o botão não mudar de tamanho.
  useLayoutEffect(() => {
    if (carregando && ref.current && largura == null) setLargura(ref.current.offsetWidth)
    if (!carregando && largura != null) setLargura(null)
  }, [carregando]) // eslint-disable-line react-hooks/exhaustive-deps

  const compacto = tamanho === 'compacto'
  const tam = compacto ? 14 : 16
  const classes = [
    'btn', `btn-${variante}`, compacto ? 'btn-compacto' : '', soIcone ? 'btn-so-icone' : '',
    icone ? 'ax-fx' : '', variante.startsWith('perigo') ? 'ax-sem-acento' : '', className,
  ].filter(Boolean).join(' ')
  const desenho = carregando
    ? <Icone nome="carregando" size={tam} className="ax-gira" />
    : (icone ? <Icone nome={icone} size={tam} /> : null)
  const rotulo = carregando ? (textoCarregando || children) : children
  const travado = desabilitado || disabled || carregando
  const estilo = largura ? { ...style, minWidth: largura } : style
  const comum = {
    ref, className: classes, style: estilo, title: dica, 'aria-label': soIcone ? dica : undefined,
    'aria-busy': carregando || undefined, ...resto,
  }

  if (para && !travado) {
    return <a href={para} {...comum}>{desenho}{!soIcone && rotulo}</a>
  }
  return (
    <button type={type} {...comum} disabled={travado}>
      {desenho}{!soIcone && rotulo}
    </button>
  )
}
