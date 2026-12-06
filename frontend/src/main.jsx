import React from 'react'
import { createRoot } from 'react-dom/client'
import App from './App.jsx'
import './fontes.css'
import './tokens.css'
import './estilo.css'
import './atende.css'
import './components/ui/icones/icones.css'  // #2432: o efeito e o acento dos ícones Sólido
import { aplicarTema } from './tema.js'

aplicarTema()

createRoot(document.getElementById('raiz')).render(<App />)
