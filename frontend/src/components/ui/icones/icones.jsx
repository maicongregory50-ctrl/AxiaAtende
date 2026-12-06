/* CÓPIA GERADA de C:\AxiaGestao\design\icones-2419\conjunto-solido\icones.jsx — o conjunto Sólido (#2419), a peça única de ícones da casa.
   Regenerar lá (fonte versionada em C:\AxiaGestao\docs\design\icones\fonte) e copiar para cá. */
/* AxiaGestão — ícones da direção "Sólido" (chamado #2419).
   ARQUIVO GERADO por design/icones-2419/fonte/gerar_solido.py — não editar à mão.
   Regras em design/icones-2419/conjunto-solido/REGRAS.md.

   Mesma API do conjunto Circuito (conjunto/icones.jsx): troca 1 por 1.
   Uso:  <IconeExcluir size={16} />   ·   <Icone nome="excluir" size={16} title="Excluir" />
   Cor:  herda currentColor. O ponto do núcleo acende quando um ancestral define
         --ax-icone-acento (ex.: var(--ax-verde-nucleo)); sem a variável o furo fica vazado.
   Tamanho: abaixo de 20 px o componente usa sozinho a variante "pequeno"
         (recortes 30 % mais largos e furos 15 % maiores).
   Classe do svg: ax-ic-s (o Circuito usa ax-ic) — os dois conjuntos convivem.            */
import React, { useId } from "react";

const LIMITE_PEQUENO = 20;
const PEQ_RECORTE = 1.3;
const PEQ_FURO = 1.15;
const VAZA = { K: 1, KF: 1, H: 1, A: 1 };

/* o = operações na ordem de pintura:
   ["F", d, borda] forma cheia · ["S", d, peso] traço cheio · ["P", x, y, r] ponto fixo
   ["K", d, peso] recorte em traço · ["KF", d] recorte em forma · ["H", x, y, r] furo
   ["A", x, y, r] furo com o ponto do núcleo · ["D", x, y, r] ponto do núcleo solto        */
export const DESENHOS = {
 "fechar": {"o": [["S", "M6.5 6.5L17.5 17.5", 2.5], ["S", "M17.5 6.5L6.5 17.5", 2.5]]},
 "voltar": {"o": [["S", "M19 12H6.5", 2.5], ["S", "M11 6.5L5.5 12L11 17.5", 2.5]]},
 "criar": {"o": [["S", "M12 5.5V18.5", 2.5], ["S", "M5.5 12H18.5", 2.5]]},
 "excluir": {"o": [["F", "M4.9 5.4H19.1A1.4 1.4 0 0 1 20.5 6.8V6.8A1.4 1.4 0 0 1 19.1 8.2H4.9A1.4 1.4 0 0 1 3.5 6.8V6.8A1.4 1.4 0 0 1 4.9 5.4Z", 0], ["S", "M9.6 5.6V3.9H14.4V5.6", 1.8], ["F", "M5.8 10H18.2L17.3 19.4A2 2 0 0 1 15.3 21.2H8.7A2 2 0 0 1 6.7 19.4Z", 0], ["K", "M10 13V17.8", 1.7], ["K", "M14 13V17.8", 1.7]]},
 "editar": {"o": [["F", "M14.6 4.8L19.2 9.4L9.4 19.2L4.4 19.6L4.8 14.6Z", 1.2], ["K", "M12.4 7.4L16.6 11.6", 1.5]]},
 "baixar": {"o": [["S", "M12 4V14", 2.5], ["S", "M7 9.5L12 14.5L17 9.5", 2.5], ["S", "M5 19.6H19", 2.5]]},
 "pdf": {"o": [["F", "M6.6 4H13.4L17.6 8.2V20H6.6Z", 1.2], ["K", "M13.2 3.6V8.4H18", 1.3], ["K", "M9.5 12.6H14.6", 1.5], ["K", "M9.5 16.2H12.4", 1.5]]},
 "planilha-csv": {"o": [["F", "M4.6 6H19.4V18H4.6Z", 1.2], ["K", "M4 10.2H20", 1.5], ["K", "M10 10.2V18.6", 1.5], ["K", "M10 14.3H20", 1.5]]},
 "imprimir": {"o": [["F", "M4.7 8.6H19.3A2.2 2.2 0 0 1 21.5 10.8V15.4A2.2 2.2 0 0 1 19.3 17.6H4.7A2.2 2.2 0 0 1 2.5 15.4V10.8A2.2 2.2 0 0 1 4.7 8.6Z", 0], ["F", "M8 3H16A1 1 0 0 1 17 4V5.9A1 1 0 0 1 16 6.9H8A1 1 0 0 1 7 5.9V4A1 1 0 0 1 8 3Z", 0], ["KF", "M5.6 12.6H18.4V22.6H5.6Z"], ["F", "M8.1 14.1H15.9A1 1 0 0 1 16.9 15.1V20.2A1 1 0 0 1 15.9 21.2H8.1A1 1 0 0 1 7.1 20.2V15.1A1 1 0 0 1 8.1 14.1Z", 0], ["K", "M9.6 17.7H14.4", 1.4], ["A", 18, 11, 1.1]]},
 "enviar": {"o": [["F", "M20.4 3.6L3.2 10L9.9 13.9L13.8 20.8Z", 1.4], ["K", "M10.3 13.7L19.6 4.4", 1.5]]},
 "whatsapp": {"o": [["F", "M3.4 20.6L4.9 16.2A8.7 8.7 0 1 1 7.8 19.1Z", 0], ["K", "M9.6 9.3C9.6 12.4 11.6 14.4 14.7 14.4", 1.6], ["H", 9.6, 9.3, 1.5], ["A", 14.7, 14.4, 1.5]]},
 "celular": {"o": [["F", "M9.2 3H14.8A2.2 2.2 0 0 1 17 5.2V18.8A2.2 2.2 0 0 1 14.8 21H9.2A2.2 2.2 0 0 1 7 18.8V5.2A2.2 2.2 0 0 1 9.2 3Z", 0], ["K", "M10.6 5.7H13.4", 1.3], ["A", 12, 17.7, 1.25]]},
 "buscar": {"o": [["S", "M4.7 10.5a5.8 5.8 0 1 0 11.6 0a5.8 5.8 0 1 0 -11.6 0Z", 2.5], ["S", "M15.3 15.3L19.5 19.5", 2.8]]},
 "filtro": {"o": [["F", "M4.2 5.2H19.8L14.4 12.2V19.4L9.6 17.4V12.2Z", 1.6]]},
 "limpar-filtro": {"o": [["F", "M3.6 5H16L11.6 10.8V17.6L8.4 16V10.8Z", 1.4], ["S", "M15.6 14.6L19.8 18.8", 2.2], ["S", "M19.8 14.6L15.6 18.8", 2.2]]},
 "aviso": {"o": [["F", "M12 4.8L20.4 19.2H3.6Z", 2.4], ["K", "M12 9.8V13.4", 2], ["H", 12, 16.7, 1.25]], "semAcento": true},
 "erro": {"o": [["F", "M8.7 3.9H15.3L20.1 8.7V15.3L15.3 20.1H8.7L3.9 15.3V8.7Z", 1.2], ["K", "M9 9L15 15", 1.9], ["K", "M15 9L9 15", 1.9]], "semAcento": true},
 "info": {"o": [["F", "M3 12a9 9 0 1 0 18 0a9 9 0 1 0 -18 0Z", 0], ["K", "M12 11.2V16.4", 2], ["H", 12, 7.7, 1.3]], "semAcento": true},
 "confere": {"o": [["S", "M4.8 12.5L9.6 17.3L19.2 7", 2.5]]},
 "abrir-linha": {"o": [["S", "M9 5.5L15.5 12L9 18.5", 2.5]]},
 "fechar-linha": {"o": [["S", "M5.5 9L12 15.5L18.5 9", 2.5]]},
 "ordenar": {"o": [["S", "M8 19V5.5", 2.2], ["S", "M4.5 9L8 5.5L11.5 9", 2.2], ["S", "M16 5V18.5", 2.2], ["S", "M12.5 15L16 18.5L19.5 15", 2.2]]},
 "ordenar-asc": {"o": [["S", "M7 19V5.5", 2.2], ["S", "M3.5 9L7 5.5L10.5 9", 2.2], ["S", "M14 7H15.5", 2.2], ["S", "M14 12H18", 2.2], ["S", "M14 17H20.5", 2.2]]},
 "ordenar-desc": {"o": [["S", "M7 5V18.5", 2.2], ["S", "M3.5 15L7 18.5L10.5 15", 2.2], ["S", "M14 7H20.5", 2.2], ["S", "M14 12H18", 2.2], ["S", "M14 17H15.5", 2.2]]},
 "carregando": {"o": [["S", "M12 4.2A7.8 7.8 0 1 1 4.2 12", 2.5], ["D", 12, 12, 2.2]]},
 "atualizar": {"o": [["S", "M19.3 13.2A7.4 7.4 0 1 1 17 6.6", 2.3], ["F", "M19.4 3.4V9H13.8Z", 0.8]]},
 "desfazer": {"o": [["S", "M5.5 9H14.5A5 5 0 0 1 14.5 19H9.5", 2.3], ["S", "M9 5L5 9L9 13", 2.3]]},
 "recorrente": {"o": [["S", "M4.5 11V10L7.5 7H19", 2.2], ["S", "M16.5 4L19.5 7L16.5 10", 2.2], ["S", "M19.5 13V14L16.5 17H5", 2.2], ["S", "M7.5 14L4.5 17L7.5 20", 2.2]]},
 "bloqueado": {"o": [["F", "M7 10H17A2 2 0 0 1 19 12V18.5A2 2 0 0 1 17 20.5H7A2 2 0 0 1 5 18.5V12A2 2 0 0 1 7 10Z", 0], ["S", "M8.5 10.5V8A3.5 3.5 0 0 1 15.5 8V10.5", 2.2], ["A", 12, 15.2, 1.7]]},
 "desbloqueado": {"o": [["F", "M7 10H17A2 2 0 0 1 19 12V18.5A2 2 0 0 1 17 20.5H7A2 2 0 0 1 5 18.5V12A2 2 0 0 1 7 10Z", 0], ["S", "M8.5 10.5V8A3.5 3.5 0 0 1 15.2 6.6", 2.2], ["A", 12, 15.2, 1.7]]},
 "anexo": {"o": [["S", "M19 11.5L12 18.5A4.25 4.25 0 0 1 6 12.5L13 5.5A2.83 2.83 0 0 1 17 9.5L10.2 16.3A1.42 1.42 0 0 1 8.2 14.3L14.5 8", 2]]},
 "ver": {"o": [["F", "M2.4 12C5.4 7 8.7 4.9 12 4.9S18.6 7 21.6 12C18.6 17 15.3 19.1 12 19.1S5.4 17 2.4 12Z", 0], ["H", 12, 12, 3.5], ["D", 12, 12, 1.7]]},
 "copiar": {"o": [["F", "M11 9H18.5A2 2 0 0 1 20.5 11V18.5A2 2 0 0 1 18.5 20.5H11A2 2 0 0 1 9 18.5V11A2 2 0 0 1 11 9Z", 0], ["S", "M15.5 5.5H7A1.5 1.5 0 0 0 5.5 7V15.5", 2.2]]},
 "link": {"o": [["S", "M10 14L14 10", 2.2], ["S", "M11 7L13 5A4.25 4.25 0 0 1 19 11L17 13", 2.2], ["S", "M13 17L11 19A4.25 4.25 0 0 1 5 13L7 11", 2.2]]},
 "link-externo": {"o": [["S", "M11 5.5H5.5V18.5H18.5V13", 2.2], ["S", "M12 12L19 5", 2.2], ["S", "M14 4.8H19.2V10", 2.2]]},
 "enviar-arquivo": {"o": [["S", "M12 15V5", 2.5], ["S", "M7 9.5L12 4.5L17 9.5", 2.5], ["S", "M5 19.6H19", 2.5]]},
 "calendario": {"o": [["F", "M6.2 5.5H17.8A2.2 2.2 0 0 1 20 7.7V18.3A2.2 2.2 0 0 1 17.8 20.5H6.2A2.2 2.2 0 0 1 4 18.3V7.7A2.2 2.2 0 0 1 6.2 5.5Z", 0], ["S", "M8.5 3.7V7", 2], ["S", "M15.5 3.7V7", 2], ["K", "M4 10.5H20", 1.4], ["A", 15.5, 15.2, 1.6]]},
 "configuracao": {"o": [["S", "M4.5 7H19.5", 2], ["S", "M4.5 12H19.5", 2], ["S", "M4.5 17H19.5", 2], ["P", 9, 7, 2.7], ["P", 15.5, 12, 2.7], ["P", 8, 17, 2.7], ["A", 15.5, 12, 1.2]]},
 "sair": {"o": [["S", "M10 4.8H5.5V19.2H10", 2.2], ["S", "M10.5 12H19.5", 2.2], ["S", "M16 8L20 12L16 16", 2.2]]},
 "ajuda": {"o": [["F", "M3 12a9 9 0 1 0 18 0a9 9 0 1 0 -18 0Z", 0], ["K", "M9.6 9.6A2.5 2.5 0 1 1 13.3 11.6C12.4 12.1 12 12.7 12 13.6", 1.9], ["A", 12, 16.8, 1.25]]},
 "mais-acoes": {"o": [["P", 5.5, 12, 1.9], ["P", 12, 12, 1.9], ["P", 18.5, 12, 1.9]]},
 "trocar": {"o": [["S", "M4.5 8.5H19", 2.2], ["S", "M16 5L19.5 8.5L16 12", 2.2], ["S", "M19.5 15.5H5", 2.2], ["S", "M8 12L4.5 15.5L8 19", 2.2]]},
 "menu": {"o": [["S", "M4.5 7H19.5", 2.3], ["S", "M4.5 12H19.5", 2.3], ["S", "M4.5 17H14", 2.3]]},
 "inverno": {"o": [["S", "M12 3.4V20.6", 2], ["S", "M4.6 7.7L19.4 16.3", 2], ["S", "M4.6 16.3L19.4 7.7", 2], ["S", "M9.7 4.6L12 6.8L14.3 4.6", 1.8], ["S", "M9.7 19.4L12 17.2L14.3 19.4", 1.8], ["D", 12, 12, 2]]},
 "verao": {"o": [["P", 12, 12, 4.6], ["A", 12, 12, 1.6], ["S", "M12 2.8V4.8", 2.2], ["S", "M12 19.2V21.2", 2.2], ["S", "M2.8 12H4.8", 2.2], ["S", "M19.2 12H21.2", 2.2], ["S", "M5.5 5.5L6.9 6.9", 2.2], ["S", "M17.1 17.1L18.5 18.5", 2.2], ["S", "M5.5 18.5L6.9 17.1", 2.2], ["S", "M17.1 6.9L18.5 5.5", 2.2]]},
 "pix": {"o": [["F", "M4.9 3.4H9.3A1.5 1.5 0 0 1 10.8 4.9V9.3A1.5 1.5 0 0 1 9.3 10.8H4.9A1.5 1.5 0 0 1 3.4 9.3V4.9A1.5 1.5 0 0 1 4.9 3.4Z", 0], ["KF", "M6.3 5.8H7.9A0.5 0.5 0 0 1 8.4 6.3V7.9A0.5 0.5 0 0 1 7.9 8.4H6.3A0.5 0.5 0 0 1 5.8 7.9V6.3A0.5 0.5 0 0 1 6.3 5.8Z"], ["F", "M14.7 3.4H19.1A1.5 1.5 0 0 1 20.6 4.9V9.3A1.5 1.5 0 0 1 19.1 10.8H14.7A1.5 1.5 0 0 1 13.2 9.3V4.9A1.5 1.5 0 0 1 14.7 3.4Z", 0], ["KF", "M16.1 5.8H17.7A0.5 0.5 0 0 1 18.2 6.3V7.9A0.5 0.5 0 0 1 17.7 8.4H16.1A0.5 0.5 0 0 1 15.6 7.9V6.3A0.5 0.5 0 0 1 16.1 5.8Z"], ["F", "M4.9 13.2H9.3A1.5 1.5 0 0 1 10.8 14.7V19.1A1.5 1.5 0 0 1 9.3 20.6H4.9A1.5 1.5 0 0 1 3.4 19.1V14.7A1.5 1.5 0 0 1 4.9 13.2Z", 0], ["KF", "M6.3 15.6H7.9A0.5 0.5 0 0 1 8.4 16.1V17.7A0.5 0.5 0 0 1 7.9 18.2H6.3A0.5 0.5 0 0 1 5.8 17.7V16.1A0.5 0.5 0 0 1 6.3 15.6Z"], ["F", "M13.9 13.2H15.5A0.7 0.7 0 0 1 16.2 13.9V15.5A0.7 0.7 0 0 1 15.5 16.2H13.9A0.7 0.7 0 0 1 13.2 15.5V13.9A0.7 0.7 0 0 1 13.9 13.2Z", 0], ["F", "M18.3 17.6H19.9A0.7 0.7 0 0 1 20.6 18.3V19.9A0.7 0.7 0 0 1 19.9 20.6H18.3A0.7 0.7 0 0 1 17.6 19.9V18.3A0.7 0.7 0 0 1 18.3 17.6Z", 0], ["P", 19.1, 14.7, 1.5], ["D", 14.7, 19.1, 1.5]]},
 "carimbo": {"o": [["P", 12, 6.4, 3.5], ["F", "M10.3 8.6H13.7L14.8 13.8H9.2Z", 0], ["F", "M5.9 13.2H18.1A1.5 1.5 0 0 1 19.6 14.7V16.3A1.5 1.5 0 0 1 18.1 17.8H5.9A1.5 1.5 0 0 1 4.4 16.3V14.7A1.5 1.5 0 0 1 5.9 13.2Z", 0], ["S", "M5.2 20.6H18.8", 1.9], ["A", 12, 6.4, 1.25]]},
 "assinado": {"o": [["F", "M12 3.2L19.4 5.9V11.4C19.4 15.9 16.3 19.2 12 20.8C7.7 19.2 4.6 15.9 4.6 11.4V5.9Z", 0.8], ["K", "M8.6 12L11 14.4L15.6 9.6", 1.9]]},
 "desvincular": {"o": [["S", "M11 7L13 5A4.25 4.25 0 0 1 19 11L17 13", 2.2], ["S", "M13 17L11 19A4.25 4.25 0 0 1 5 13L7 11", 2.2], ["S", "M4.4 7.6H6.6", 1.8], ["S", "M7.6 4.4V6.6", 1.8], ["S", "M19.6 16.4H17.4", 1.8], ["S", "M16.4 19.6V17.4", 1.8]]},
 "proibido": {"o": [["S", "M4.1 12a7.9 7.9 0 1 0 15.8 0a7.9 7.9 0 1 0 -15.8 0Z", 2.5], ["S", "M6.5 6.5L17.5 17.5", 2.5]], "semAcento": true},
 "seta": {"o": [["S", "M4.5 12H18.5", 2.5], ["S", "M13.5 6.5L19 12L13.5 17.5", 2.5]]},
 "derivar": {"o": [["S", "M5.5 4.8V11.5A2.5 2.5 0 0 0 8 14H18", 2.4], ["S", "M14.5 9.5L19 14L14.5 18.5", 2.4]]},
 "revistoria": {"o": [["F", "M3 12a9 9 0 1 0 18 0a9 9 0 1 0 -18 0Z", 0], ["K", "M7.8 12H16.2", 2.2]], "semAcento": true},
 "floracao": {"o": [["P", 12.0, 6.9, 3.2], ["P", 17.04, 10.56, 3.2], ["P", 15.12, 16.49, 3.2], ["P", 8.88, 16.49, 3.2], ["P", 6.96, 10.56, 3.2], ["A", 12, 12.2, 2.1]]},
 "camera": {"o": [["F", "M5.4 7.2H18.6A2.6 2.6 0 0 1 21.2 9.8V17.2A2.6 2.6 0 0 1 18.6 19.8H5.4A2.6 2.6 0 0 1 2.8 17.2V9.8A2.6 2.6 0 0 1 5.4 7.2Z", 0], ["F", "M8.2 7.6L9.7 4.8H14.3L15.8 7.6Z", 0], ["KF", "M7.7 13.4a4.3 4.3 0 1 0 8.6 0a4.3 4.3 0 1 0 -8.6 0Z"], ["A", 12, 13.4, 1.7]]},
 "imagens": {"o": [["S", "M7.4 3.6H18.6A2 2 0 0 1 20.6 5.6V15.4", 1.9], ["F", "M5.4 7H15.8A2 2 0 0 1 17.8 9V18A2 2 0 0 1 15.8 20H5.4A2 2 0 0 1 3.4 18V9A2 2 0 0 1 5.4 7Z", 0], ["KF", "M5.4 17.6L9.4 12.8L12.2 15.6L13.8 14L16 17.6Z"], ["D", 13.4, 10.6, 1.4]]},
 "lua": {"o": [["F", "M14.6 3.4A8.8 8.8 0 1 0 20.6 15.4A7 7 0 0 1 14.6 3.4Z", 0], ["D", 18.4, 6.4, 1.5]]},
 "colheita": {"o": [["S", "M12 20.8V8.5", 2], ["S", "M12 17L8.3 14", 2.7], ["S", "M12 17L15.7 14", 2.7], ["S", "M12 12.8L8.3 9.8", 2.7], ["S", "M12 12.8L15.7 9.8", 2.7], ["S", "M12 8.4V6.4", 2.7], ["D", 12, 4.3, 1.8]]},
 "portal": {"o": [["F", "M5.5 4H9.5A1.5 1.5 0 0 1 11 5.5V9.5A1.5 1.5 0 0 1 9.5 11H5.5A1.5 1.5 0 0 1 4 9.5V5.5A1.5 1.5 0 0 1 5.5 4Z", 0], ["F", "M14.5 4H18.5A1.5 1.5 0 0 1 20 5.5V9.5A1.5 1.5 0 0 1 18.5 11H14.5A1.5 1.5 0 0 1 13 9.5V5.5A1.5 1.5 0 0 1 14.5 4Z", 0], ["F", "M5.5 13H9.5A1.5 1.5 0 0 1 11 14.5V18.5A1.5 1.5 0 0 1 9.5 20H5.5A1.5 1.5 0 0 1 4 18.5V14.5A1.5 1.5 0 0 1 5.5 13Z", 0], ["F", "M14.5 13H18.5A1.5 1.5 0 0 1 20 14.5V18.5A1.5 1.5 0 0 1 18.5 20H14.5A1.5 1.5 0 0 1 13 18.5V14.5A1.5 1.5 0 0 1 14.5 13Z", 0], ["A", 16.5, 16.5, 1.6]]},
 "contratos-campo": {"o": [["F", "M7.6 3.4H16.4A1.8 1.8 0 0 1 18.2 5.2V19A1.8 1.8 0 0 1 16.4 20.8H7.6A1.8 1.8 0 0 1 5.8 19V5.2A1.8 1.8 0 0 1 7.6 3.4Z", 0], ["K", "M9 8.5H15", 1.5], ["K", "M8.5 15.8L10 14.3L11.5 15.8L13 14.3L14.5 15.8", 1.4]]},
 "campos-sigef": {"o": [["F", "M5.2 8.2L13 4.8L19.2 9.6L16.8 18.3L7.2 19.2Z", 1.2], ["A", 12.2, 12.2, 1.9]]},
 "vistoria": {"o": [["F", "M7.5 4.6H16.5A2 2 0 0 1 18.5 6.6V19A2 2 0 0 1 16.5 21H7.5A2 2 0 0 1 5.5 19V6.6A2 2 0 0 1 7.5 4.6Z", 0], ["KF", "M9.5 2.4H14.5A1.3 1.3 0 0 1 15.8 3.7V5.8A1.3 1.3 0 0 1 14.5 7.1H9.5A1.3 1.3 0 0 1 8.2 5.8V3.7A1.3 1.3 0 0 1 9.5 2.4Z"], ["F", "M10.4 2.8H13.6A1 1 0 0 1 14.6 3.8V4.9A1 1 0 0 1 13.6 5.9H10.4A1 1 0 0 1 9.4 4.9V3.8A1 1 0 0 1 10.4 2.8Z", 0], ["K", "M9 13.6L11.2 15.8L15.2 11.4", 1.7]]},
 "entrada-nf-campo": {"o": [["F", "M6 3.6H18V20.5L15 18.5L12 20.5L9 18.5L6 20.5Z", 0.6], ["KF", "M9.2 14.8C9.2 10.6 11.2 8.4 14.8 8.4C14.8 12.6 12.8 14.8 9.2 14.8Z"]]},
 "entrada-compra-livre": {"o": [["F", "M5 8.6H19L17.9 19.2A1.8 1.8 0 0 1 16.1 20.8H7.9A1.8 1.8 0 0 1 6.1 19.2Z", 0], ["S", "M9 8.8V7A3 3 0 0 1 15 7V8.8", 2], ["A", 12, 14.4, 1.7]]},
 "estoques-campo": {"o": [["F", "M7 19.4V9.6L12 5.2L17 9.6V19.4Z", 1.2], ["S", "M4.5 20.2H19.5", 2], ["K", "M6 13H18", 1.3], ["A", 12, 16.6, 1.4]]},
 "qualidade": {"o": [["F", "M10.4 4.6H13.6V9.8L18.4 18.2L17.4 19.8H6.6L5.6 18.2L10.4 9.8Z", 1.2], ["S", "M9.2 4.4H14.8", 2], ["A", 12, 15.8, 1.6]]},
 "ordem-producao": {"o": [["F", "M4.6 19.6V10.6L10 13.6V10.6L15.4 13.6V5.2H19.4V19.6Z", 1.2], ["A", 8.8, 16.4, 1.4], ["H", 13.6, 16.4, 1.4]]},
 "estoque": {"o": [["F", "M5.2 12.6H10.2A1.2 1.2 0 0 1 11.4 13.8V18.8A1.2 1.2 0 0 1 10.2 20H5.2A1.2 1.2 0 0 1 4 18.8V13.8A1.2 1.2 0 0 1 5.2 12.6Z", 0], ["F", "M13.8 12.6H18.8A1.2 1.2 0 0 1 20 13.8V18.8A1.2 1.2 0 0 1 18.8 20H13.8A1.2 1.2 0 0 1 12.6 18.8V13.8A1.2 1.2 0 0 1 13.8 12.6Z", 0], ["F", "M9.5 4.2H14.5A1.2 1.2 0 0 1 15.7 5.4V10.4A1.2 1.2 0 0 1 14.5 11.6H9.5A1.2 1.2 0 0 1 8.3 10.4V5.4A1.2 1.2 0 0 1 9.5 4.2Z", 0], ["A", 12, 7.9, 1.5]]},
 "ciclos-externos": {"o": [["F", "M5.5 6.5H9.5A1.5 1.5 0 0 1 11 8V18A1.5 1.5 0 0 1 9.5 19.5H5.5A1.5 1.5 0 0 1 4 18V8A1.5 1.5 0 0 1 5.5 6.5Z", 0], ["S", "M12.6 10H16.5A3 3 0 0 1 16.5 16H13.8", 2.2], ["S", "M16 13.5L13.5 16L16 18.5", 2.2]]},
 "pedidos-compra": {"o": [["F", "M7 8.4H19.2L18 14.6H8.2Z", 1.2], ["S", "M3.5 5H6L7 9", 2.2], ["P", 9.6, 18.8, 1.9], ["P", 16.6, 18.8, 1.9], ["A", 13.1, 11.5, 1.4]]},
 "pedidos-venda": {"o": [["F", "M7.5 4.6H16.5A2 2 0 0 1 18.5 6.6V19A2 2 0 0 1 16.5 21H7.5A2 2 0 0 1 5.5 19V6.6A2 2 0 0 1 7.5 4.6Z", 0], ["KF", "M9.5 2.4H14.5A1.3 1.3 0 0 1 15.8 3.7V5.8A1.3 1.3 0 0 1 14.5 7.1H9.5A1.3 1.3 0 0 1 8.2 5.8V3.7A1.3 1.3 0 0 1 9.5 2.4Z"], ["F", "M10.4 2.8H13.6A1 1 0 0 1 14.6 3.8V4.9A1 1 0 0 1 13.6 5.9H10.4A1 1 0 0 1 9.4 4.9V3.8A1 1 0 0 1 10.4 2.8Z", 0], ["K", "M9.5 11.4H14.5", 1.5], ["K", "M9.5 15.4H12.5", 1.5]]},
 "relacionamento": {"o": [["F", "M4.6 5.2H19.4V15.6H11.2L7.2 19.2V15.6H4.6Z", 1.2], ["K", "M8.3 10.4H12.6", 1.5], ["A", 15.6, 10.4, 1.4]]},
 "carregamentos": {"o": [["F", "M3.4 5.4H12.2A1.6 1.6 0 0 1 13.8 7V14.8A1.6 1.6 0 0 1 12.2 16.4H3.4A1.6 1.6 0 0 1 1.8 14.8V7A1.6 1.6 0 0 1 3.4 5.4Z", 0], ["F", "M15.2 9H18.2L21.8 12.6V16H15.2Z", 0.8], ["H", 7, 17.7, 3.4], ["H", 18, 17.7, 3.4], ["P", 7, 17.7, 2.1], ["P", 18, 17.7, 2.1], ["A", 7.8, 10.2, 1.5]]},
 "fretes": {"o": [["S", "M6 6V9L9 12H15L18 15V18", 2.2], ["P", 6, 5.6, 2.4], ["D", 18, 18.4, 2.4]]},
 "prontidao": {"o": [["S", "M3.6 6.6L5.6 8.6L9 4.8", 2.2], ["S", "M12.5 6.6H20.5", 2.2], ["S", "M3.6 12.6L5.6 14.6L9 10.8", 2.2], ["S", "M12.5 12.6H20.5", 2.2], ["D", 6.2, 18.6, 1.9], ["S", "M12.5 18.6H17", 2.2]]},
 "nf-entradas": {"o": [["F", "M6 3.6H18V20.5L15 18.5L12 20.5L9 18.5L6 20.5Z", 0.6], ["K", "M12 7.4V13.6", 1.7], ["K", "M9.5 11.2L12 13.7L14.5 11.2", 1.7]]},
 "nf-saidas": {"o": [["F", "M6 3.6H18V20.5L15 18.5L12 20.5L9 18.5L6 20.5Z", 0.6], ["K", "M12 14V8", 1.7], ["K", "M9.5 10.3L12 7.8L14.5 10.3", 1.7]]},
 "contas-pagar": {"o": [["F", "M4.8 11.2H19.2A1.8 1.8 0 0 1 21 13V18.7A1.8 1.8 0 0 1 19.2 20.5H4.8A1.8 1.8 0 0 1 3 18.7V13A1.8 1.8 0 0 1 4.8 11.2Z", 0], ["A", 12, 15.85, 1.8], ["S", "M12 8.3V3.8", 2.2], ["S", "M9.3 6.3L12 3.6L14.7 6.3", 2.2]]},
 "contas-receber": {"o": [["P", 12, 6.6, 3.5], ["A", 12, 6.6, 1.3], ["F", "M3 12.6H8.2L9.6 15H14.4L15.8 12.6H21V18.6A1.8 1.8 0 0 1 19.2 20.4H4.8A1.8 1.8 0 0 1 3 18.6Z", 0]]},
 "encontro-contas": {"o": [["S", "M3.5 12H8.5", 2.2], ["S", "M6.5 9L9.3 12L6.5 15", 2.2], ["S", "M20.5 12H15.5", 2.2], ["S", "M17.5 9L14.7 12L17.5 15", 2.2], ["D", 12, 12, 1.6]]},
 "tesouraria": {"o": [["F", "M6 4H18A2 2 0 0 1 20 6V17A2 2 0 0 1 18 19H6A2 2 0 0 1 4 17V6A2 2 0 0 1 6 4Z", 0], ["S", "M7.5 19V20.6", 2], ["S", "M16.5 19V20.6", 2], ["H", 12, 11.5, 4.3], ["P", 12, 11.5, 2.9], ["A", 12, 11.5, 1.2]]},
 "tributos": {"o": [["S", "M6.5 17.5L17.5 6.5", 2.3], ["P", 7.2, 7.2, 2.8], ["H", 7.2, 7.2, 1.2], ["P", 16.8, 16.8, 2.8], ["A", 16.8, 16.8, 1.2]]},
 "pessoal": {"o": [["P", 12, 7.6, 3.4], ["F", "M5.6 20.4V18.4A5 5 0 0 1 10.6 13.4H13.4A5 5 0 0 1 18.4 18.4V20.4Z", 0], ["P", 4.9, 10.6, 1.9], ["P", 19.1, 10.6, 1.9], ["A", 12, 17.2, 1.3]]},
 "bi": {"o": [["F", "M6.3 13H7.7A1 1 0 0 1 8.7 14V19A1 1 0 0 1 7.7 20H6.3A1 1 0 0 1 5.3 19V14A1 1 0 0 1 6.3 13Z", 0], ["F", "M11.3 8H12.7A1 1 0 0 1 13.7 9V19A1 1 0 0 1 12.7 20H11.3A1 1 0 0 1 10.3 19V9A1 1 0 0 1 11.3 8Z", 0], ["F", "M16.3 11H17.7A1 1 0 0 1 18.7 12V19A1 1 0 0 1 17.7 20H16.3A1 1 0 0 1 15.3 19V12A1 1 0 0 1 16.3 11Z", 0], ["D", 12, 4.6, 1.7]]},
 "inteligencia-mercado": {"o": [["S", "M4.8 4.5V19.2H19.5", 2.2], ["S", "M8.5 15L11.5 12L14 14.5L18 9.6", 2.2], ["D", 18.6, 8.8, 2.1]]},
 "resultado": {"o": [["F", "M3.2 12a8.8 8.8 0 1 0 17.6 0a8.8 8.8 0 1 0 -17.6 0Z", 0], ["K", "M12 12V3", 1.6], ["K", "M12 12L19.4 17.2", 1.6], ["A", 12, 12, 1.9]]},
 "contabilidade": {"o": [["S", "M12 5V19.5", 2.2], ["S", "M7.5 19.8H16.5", 2.2], ["S", "M5.5 7.5H18.5", 2.2], ["F", "M5.5 9L3.6 13.4H7.4Z", 1.2], ["F", "M18.5 9L16.6 13.4H20.4Z", 1.2], ["D", 12, 4.7, 1.9]]},
 "relatorios": {"o": [["F", "M6.6 4H13.4L17.6 8.2V20H6.6Z", 1.2], ["K", "M13.2 3.6V8.4H18", 1.3], ["K", "M9.6 17V14.5", 1.6], ["K", "M12 17V11.6", 1.6], ["K", "M14.4 17V13.4", 1.6]]},
 "cadastros": {"o": [["F", "M6.1 4H17.9A1.6 1.6 0 0 1 19.5 5.6V9.6A1.6 1.6 0 0 1 17.9 11.2H6.1A1.6 1.6 0 0 1 4.5 9.6V5.6A1.6 1.6 0 0 1 6.1 4Z", 0], ["F", "M6.1 12.8H17.9A1.6 1.6 0 0 1 19.5 14.4V18.4A1.6 1.6 0 0 1 17.9 20H6.1A1.6 1.6 0 0 1 4.5 18.4V14.4A1.6 1.6 0 0 1 6.1 12.8Z", 0], ["A", 12, 7.6, 1.4], ["H", 12, 16.4, 1.4]]},
 "suporte": {"o": [["S", "M6 13V11.5A6 6 0 0 1 18 11.5V13", 2.2], ["F", "M5.3 12.6H6.7A1.3 1.3 0 0 1 8 13.9V17.3A1.3 1.3 0 0 1 6.7 18.6H5.3A1.3 1.3 0 0 1 4 17.3V13.9A1.3 1.3 0 0 1 5.3 12.6Z", 0], ["F", "M17.3 12.6H18.7A1.3 1.3 0 0 1 20 13.9V17.3A1.3 1.3 0 0 1 18.7 18.6H17.3A1.3 1.3 0 0 1 16 17.3V13.9A1.3 1.3 0 0 1 17.3 12.6Z", 0], ["S", "M18 18.4V19L16.6 20.4H14.4", 1.8], ["D", 13.6, 20.4, 1.6]]},
 "contas-bancarias": {"o": [["F", "M12 3L21.2 8.3V10.4H2.8V8.3Z", 0.8], ["F", "M4.8 12.2H7.8V17.4H4.8Z", 0], ["F", "M10.5 12.2H13.5V17.4H10.5Z", 0], ["F", "M16.2 12.2H19.2V17.4H16.2Z", 0], ["F", "M3.8 19H20.2A1.2 1.2 0 0 1 21.4 20.2V20.4A1.2 1.2 0 0 1 20.2 21.6H3.8A1.2 1.2 0 0 1 2.6 20.4V20.2A1.2 1.2 0 0 1 3.8 19Z", 0], ["A", 12, 7.2, 1.4]]},
 "cartoes": {"o": [["F", "M5.2 5.5H18.8A2.2 2.2 0 0 1 21 7.7V16.3A2.2 2.2 0 0 1 18.8 18.5H5.2A2.2 2.2 0 0 1 3 16.3V7.7A2.2 2.2 0 0 1 5.2 5.5Z", 0], ["K", "M3 9.8H21", 1.8], ["K", "M6.5 14.6H9.5", 1.5], ["A", 17, 14.6, 1.4]]},
 "condicoes-pagamento": {"o": [["F", "M5.4 5.4H15.6A2 2 0 0 1 17.6 7.4V16A2 2 0 0 1 15.6 18H5.4A2 2 0 0 1 3.4 16V7.4A2 2 0 0 1 5.4 5.4Z", 0], ["S", "M7.4 3.6V6.6", 2], ["S", "M13.6 3.6V6.6", 2], ["K", "M3.4 9.8H17.6", 1.3], ["H", 7.2, 13.8, 1.15], ["H", 10.5, 13.8, 1.15], ["A", 13.8, 13.8, 1.15], ["S", "M20.6 9.4V19A1.6 1.6 0 0 1 19 20.6H8.4", 2]]},
 "plano-contas": {"o": [["S", "M6 6V18H9.5", 2.2], ["S", "M6 11.5H9.5", 2.2], ["S", "M10.5 5H19.5", 2.2], ["S", "M13.5 11.5H19.5", 2.2], ["S", "M13.5 18H19.5", 2.2], ["D", 6, 5, 2]]},
 "emissores-fatura": {"o": [["F", "M6 3.6H18V20.5L15 18.5L12 20.5L9 18.5L6 20.5Z", 0.6], ["K", "M9 8H15", 1.5], ["A", 12, 13.2, 1.9]]},
 "operacoes-fiscais": {"o": [["F", "M5.2 5H10.3A1.2 1.2 0 0 1 11.5 6.2V9.8A1.2 1.2 0 0 1 10.3 11H5.2A1.2 1.2 0 0 1 4 9.8V6.2A1.2 1.2 0 0 1 5.2 5Z", 0], ["S", "M12.6 8H15.5V11", 2], ["F", "M15.5 12.6L19 16.1L15.5 19.6L12 16.1Z", 0.8], ["A", 15.5, 16.1, 1.3]]},
 "regras-retencao": {"o": [["F", "M6.6 4H13.4L17.6 8.2V20H6.6Z", 1.2], ["K", "M13.2 3.6V8.4H18", 1.3], ["K", "M9.6 17L14.4 11.2", 1.5], ["H", 9.7, 11.8, 1.2], ["A", 14.3, 16.4, 1.2]]},
 "comissao-representante": {"o": [["F", "M5.5 7.6H18.5A2 2 0 0 1 20.5 9.6V17.6A2 2 0 0 1 18.5 19.6H5.5A2 2 0 0 1 3.5 17.6V9.6A2 2 0 0 1 5.5 7.6Z", 0], ["S", "M9 7.6V5H15V7.6", 2], ["K", "M3.5 12.8H20.5", 1.3], ["A", 12, 12.8, 1.8]]},
 "tabela-industrializacao": {"o": [["F", "M6 14.2H18A2.8 2.8 0 0 1 18 19.8H6A2.8 2.8 0 0 1 6 14.2Z", 0], ["H", 6.3, 17, 1.2], ["A", 17.7, 17, 1.2], ["F", "M9.8 7.2H14.2A1 1 0 0 1 15.2 8.2V11.8A1 1 0 0 1 14.2 12.8H9.8A1 1 0 0 1 8.8 11.8V8.2A1 1 0 0 1 9.8 7.2Z", 0]]},
 "produtos-sku": {"o": [["F", "M12 3L20 7.5V16.5L12 21L4 16.5V7.5Z", 1.6], ["K", "M3.6 7.3L12 12L20.4 7.3", 1.9], ["K", "M12 12V21.6", 1.9], ["A", 12, 12, 2]]},
 "formulas-misturas": {"o": [["S", "M6 6V9L12 14", 2.2], ["S", "M18 6V9L12 14", 2.2], ["S", "M12 6V18.5", 2.2], ["S", "M9.3 16L12 18.8L14.7 16", 2.2], ["P", 6, 5.4, 2], ["P", 18, 5.4, 2], ["D", 12, 5.4, 2]]},
 "culturas-cultivares": {"o": [["S", "M12 20V11.5", 2.2], ["F", "M12 13.8C12 10 9.5 7.8 5.2 7.8C5.2 11.6 7.8 13.8 12 13.8Z", 0.6], ["F", "M12 11.2C12 7.4 14.5 4.8 18.8 4.8C18.8 8.6 16.2 11.2 12 11.2Z", 0.6], ["D", 12, 20, 1.7]]},
 "empresas-responsaveis": {"o": [["F", "M6.2 4H13.3A1.2 1.2 0 0 1 14.5 5.2V19.3A1.2 1.2 0 0 1 13.3 20.5H6.2A1.2 1.2 0 0 1 5 19.3V5.2A1.2 1.2 0 0 1 6.2 4Z", 0], ["F", "M15.7 9.6H19V20.5H15.7Z", 0], ["S", "M3.5 20.4H20.5", 2], ["K", "M8 8.4H11.5", 1.5], ["K", "M8 12.2H11.5", 1.5], ["A", 9.75, 16.2, 1.3]]},
 "municipios": {"o": [["F", "M12 21C8 16.5 5.4 13.4 5.4 10A6.6 6.6 0 0 1 18.6 10C18.6 13.4 16 16.5 12 21Z", 0], ["A", 12, 10, 2.3]]},
 "clientes-fornecedores": {"o": [["P", 9, 7.4, 3.6], ["F", "M2.4 20.6V18.6A5.2 5.2 0 0 1 7.6 13.4H10.4A5.2 5.2 0 0 1 15.6 18.6V20.6Z", 0], ["P", 17.5, 8.6, 2.7], ["F", "M16.4 13.6H17.4A4.3 4.3 0 0 1 21.7 17.9V20.6H17.6V18.6A7 7 0 0 0 16.4 13.6Z", 0], ["A", 9, 17.4, 1.3]]},
 "motoristas": {"o": [["S", "M4.3 12a7.7 7.7 0 1 0 15.4 0a7.7 7.7 0 1 0 -15.4 0Z", 2.4], ["S", "M4.8 11L12 12.4L19.2 11", 2.2], ["S", "M12 12.4V19.4", 2.2], ["D", 12, 12.2, 2.5]]},
 "mapa-atividades": {"o": [["S", "M12 6V11.5", 2.2], ["S", "M6 17.5V11.5H18V17.5", 2.2], ["S", "M12 11.5V17.5", 2.2], ["D", 12, 5.6, 2.1], ["P", 6, 18, 2.1], ["P", 12, 18, 2.1], ["P", 18, 18, 2.1]]},
 "dre": {"o": [["S", "M4.5 19H9V14.5H13.5V10H18V7", 2.4], ["D", 18, 5.2, 2.1]]},
 "bens-imobilizado": {"o": [["F", "M4.4 19.8V9.8L12 5.4L19.6 9.8V19.8Z", 1.2], ["KF", "M9 20.8V14H15V20.8Z"], ["A", 12, 10.2, 1.3]]},
 "balancete": {"o": [["S", "M5 6.5H19", 2.2], ["S", "M12 6.5V19.5", 2.2], ["S", "M6.5 11H9.5", 1.8], ["S", "M14.5 11H17.5", 1.8], ["S", "M14.5 15H17.5", 1.8]]},
 "de-para": {"o": [["S", "M6 8H9.5L14 16H19.5", 2], ["S", "M6 16H9.5L14 8H19.5", 2], ["S", "M17 5.5L19.5 8L17 10.5", 2], ["S", "M17 13.5L19.5 16L17 18.5", 2], ["D", 4.9, 8, 1.8], ["P", 4.9, 16, 1.8]]},
 "confronto": {"o": [["F", "M5 4.5H8.6A1.4 1.4 0 0 1 10 5.9V18.1A1.4 1.4 0 0 1 8.6 19.5H5A1.4 1.4 0 0 1 3.6 18.1V5.9A1.4 1.4 0 0 1 5 4.5Z", 0], ["F", "M15.4 4.5H19A1.4 1.4 0 0 1 20.4 5.9V18.1A1.4 1.4 0 0 1 19 19.5H15.4A1.4 1.4 0 0 1 14 18.1V5.9A1.4 1.4 0 0 1 15.4 4.5Z", 0], ["D", 12, 12, 1.3]]},
 "fechamento-estoque": {"o": [["F", "M4.2 4.3H19.8A1.2 1.2 0 0 1 21 5.5V7.5A1.2 1.2 0 0 1 19.8 8.7H4.2A1.2 1.2 0 0 1 3 7.5V5.5A1.2 1.2 0 0 1 4.2 4.3Z", 0], ["F", "M4.8 10.1H19.2V18.4A1.6 1.6 0 0 1 17.6 20H6.4A1.6 1.6 0 0 1 4.8 18.4Z", 0], ["K", "M9.2 14.6L11.3 16.7L15 12.8", 1.7]]},
 "regua-estoque": {"o": [["F", "M4.4 8H19.6A1.4 1.4 0 0 1 21 9.4V14.6A1.4 1.4 0 0 1 19.6 16H4.4A1.4 1.4 0 0 1 3 14.6V9.4A1.4 1.4 0 0 1 4.4 8Z", 0], ["K", "M7.5 7.4V11.4", 1.4], ["K", "M12 7.4V12.6", 1.4], ["K", "M16.5 7.4V11.4", 1.4]]},
 "manual-legal": {"o": [["F", "M11.2 7.3L4.4 5.4V17.2L11.2 19.2Z", 0.8], ["F", "M12.8 7.3L19.6 5.4V17.2L12.8 19.2Z", 0.8]]},
 "extrato-bancario": {"o": [["S", "M9.5 6.5H19.5", 2.2], ["S", "M9.5 12H19.5", 2.2], ["S", "M9.5 17.5H15", 2.2], ["D", 5.2, 6.5, 1.8], ["P", 5.2, 12, 1.8], ["P", 5.2, 17.5, 1.8]]},
 "sped-fiscal": {"o": [["F", "M6.6 4H13.4L17.6 8.2V20H6.6Z", 1.2], ["K", "M13.2 3.6V8.4H18", 1.3], ["K", "M10.2 12L8.6 14.5L10.2 17", 1.5], ["K", "M13.8 12L15.4 14.5L13.8 17", 1.5]]},
 "pacote-mes": {"o": [["F", "M3 6.4A1.6 1.6 0 0 1 4.6 4.8H9.4L11.6 7.2H19.4A1.6 1.6 0 0 1 21 8.8V18A1.6 1.6 0 0 1 19.4 19.6H4.6A1.6 1.6 0 0 1 3 18Z", 0], ["K", "M3 10.8H21", 1.3], ["A", 12, 15.3, 1.6]]},
 "vendas": {"o": [["S", "M4.5 17L10 11.5L13.5 15L18 9.4", 2.4], ["F", "M14.8 7.2H19.8V12.2Z", 0.8]]},
 "auditoria-estoque": {"o": [["S", "M4.7 10.5a5.8 5.8 0 1 0 11.6 0a5.8 5.8 0 1 0 -11.6 0Z", 2.5], ["S", "M15.3 15.3L19.5 19.5", 2.8], ["F", "M9.2 8.6H11.8A0.6 0.6 0 0 1 12.4 9.2V11.8A0.6 0.6 0 0 1 11.8 12.4H9.2A0.6 0.6 0 0 1 8.6 11.8V9.2A0.6 0.6 0 0 1 9.2 8.6Z", 0]]},
 "movimentacao-sku": {"o": [["S", "M5.5 4.8V12.5", 2.2], ["S", "M9.3 4.8V12.5", 1.6], ["S", "M13.2 4.8V12.5", 2.6], ["S", "M17.4 4.8V12.5", 1.6], ["S", "M4.8 18H19", 2.2], ["S", "M16.3 15.2L19.2 18L16.3 20.8", 2.2]]},
 "auditoria-custo": {"o": [["F", "M4.5 17H12A1.5 1.5 0 0 1 13.5 18.5V18.5A1.5 1.5 0 0 1 12 20H4.5A1.5 1.5 0 0 1 3 18.5V18.5A1.5 1.5 0 0 1 4.5 17Z", 0], ["F", "M4.5 13H12A1.5 1.5 0 0 1 13.5 14.5V14.5A1.5 1.5 0 0 1 12 16H4.5A1.5 1.5 0 0 1 3 14.5V14.5A1.5 1.5 0 0 1 4.5 13Z", 0], ["F", "M4.5 9H12A1.5 1.5 0 0 1 13.5 10.5V10.5A1.5 1.5 0 0 1 12 12H4.5A1.5 1.5 0 0 1 3 10.5V10.5A1.5 1.5 0 0 1 4.5 9Z", 0], ["KF", "M9 9.4a6.2 6.2 0 1 0 12.4 0a6.2 6.2 0 1 0 -12.4 0Z"], ["S", "M11.1 9.4a4.1 4.1 0 1 0 8.2 0a4.1 4.1 0 1 0 -8.2 0Z", 2.2], ["S", "M18.3 12.6L21 15.6", 2.6]]},
 "fluxo-caixa": {"o": [["F", "M3.8 3.5H10.6L7.2 8Z", 0.8], ["F", "M13.4 8H20.2L16.8 3.5Z", 0.8], ["F", "M4.8 11H19.2A1.8 1.8 0 0 1 21 12.8V18.4A1.8 1.8 0 0 1 19.2 20.2H4.8A1.8 1.8 0 0 1 3 18.4V12.8A1.8 1.8 0 0 1 4.8 11Z", 0], ["A", 12, 15.6, 1.8]]},
 "adiantamentos": {"o": [["P", 7.6, 12, 4.8], ["A", 7.6, 12, 1.5], ["S", "M14 8.2L17.2 12L14 15.8", 2.2], ["S", "M17.8 8.2L21 12L17.8 15.8", 2.2]]},
 "prestacao-contas-produtor": {"o": [["F", "M6.6 4H13.4L17.6 8.2V20H6.6Z", 1.2], ["K", "M13.2 3.6V8.4H18", 1.3], ["K", "M9.5 10.6H14", 1.5], ["K", "M9.5 13.6H11.2", 1.5], ["KF", "M10.9 16.8a5.5 5.5 0 1 0 11 0a5.5 5.5 0 1 0 -11 0Z"], ["F", "M12.1 16.8a4.3 4.3 0 1 0 8.6 0a4.3 4.3 0 1 0 -8.6 0Z", 0], ["KF", "M14.3 18.9C14.3 16.1 15.8 14.6 18.5 14.6C18.5 17.4 17 18.9 14.3 18.9Z"]]},
 "lista-precos": {"o": [["F", "M4.6 4.6H11.8L19.6 12.4L12.4 19.6L4.6 11.8Z", 1.2], ["A", 8.6, 8.6, 1.6]]},
 "termos-coleta": {"o": [["F", "M9.4 5.4H14.6V17A2.6 2.6 0 0 1 9.4 17Z", 0], ["S", "M8.5 4.6H15.5", 2], ["K", "M9 10.2H15", 1.3], ["A", 12, 15.4, 1.3]]},
 "mapa-producao": {"o": [["F", "M4.2 6.6L9.5 4.7L14.5 6.6L19.8 4.7V17.4L14.5 19.3L9.5 17.4L4.2 19.3Z", 0.8], ["K", "M9.5 4V18", 1.3], ["K", "M14.5 6V20", 1.3], ["A", 12, 11.8, 1.3]]},
 "extrato-comissao": {"o": [["S", "M4.8 9.8L9.2 5.2", 2], ["P", 5, 5.6, 1.3], ["P", 9, 9.4, 1.3], ["S", "M12.8 7.5H19.5", 2.2], ["S", "M4.5 14H19.5", 2.2], ["S", "M4.5 18.5H13.5", 2.2]]},
 "comissao-competencia": {"o": [["F", "M6.2 5.5H17.8A2.2 2.2 0 0 1 20 7.7V18.3A2.2 2.2 0 0 1 17.8 20.5H6.2A2.2 2.2 0 0 1 4 18.3V7.7A2.2 2.2 0 0 1 6.2 5.5Z", 0], ["S", "M8.5 3.7V7", 2], ["S", "M15.5 3.7V7", 2], ["K", "M4 10.5H20", 1.4], ["K", "M9.6 17.2L14.4 12.6", 1.5], ["H", 9.7, 13, 1.15], ["A", 14.3, 16.8, 1.15]]}
};

/* mesmo conceito = mesmo desenho */
export const APELIDOS = {
  "mov-entrada": "nf-entradas",
  "mov-saida": "nf-saidas",
  "duplicatas-pagas": "contas-pagar",
  "duplicatas-recebidas": "contas-receber",
  "pedidos": "pedidos-venda",
  "campos-inscritos": "campos-sigef",
  "estoque-relatorio": "estoque"
};

export function Icone({ nome, size = 16, className, title, ...resto }) {
  const idBruto = useId();
  const d = DESENHOS[APELIDOS[nome] || nome];
  if (!d) return null;
  const pequeno = size < LIMITE_PEQUENO;
  const kr = pequeno ? PEQ_RECORTE : 1;
  const kh = pequeno ? PEQ_FURO : 1;
  const mascara = d.o.some((o) => VAZA[o[0]]);
  const cor = mascara ? "#fff" : "currentColor";
  const idMascara = "axs" + idBruto.replace(/[^a-zA-Z0-9_-]/g, "");
  const base = [];
  const topo = [];
  d.o.forEach((o, i) => {
    const t = o[0];
    if (t === "F") {
      base.push(o[2]
        ? <path key={i} d={o[1]} fill={cor} stroke={cor} strokeWidth={o[2]} strokeLinejoin="round" />
        : <path key={i} d={o[1]} fill={cor} />);
    } else if (t === "S") {
      base.push(<path key={i} d={o[1]} fill="none" stroke={cor} strokeWidth={o[2]} strokeLinecap="round" strokeLinejoin="round" />);
    } else if (t === "P") {
      base.push(<circle key={i} cx={o[1]} cy={o[2]} r={o[3]} fill={cor} />);
    } else if (t === "K") {
      base.push(<path key={i} d={o[1]} fill="none" stroke="#000" strokeWidth={+(o[2] * kr).toFixed(2)} strokeLinecap="round" strokeLinejoin="round" />);
    } else if (t === "KF") {
      base.push(<path key={i} d={o[1]} fill="#000" />);
    } else if (t === "H" || t === "A") {
      const r = +(o[3] * kh).toFixed(2);
      base.push(<circle key={i} cx={o[1]} cy={o[2]} r={r} fill="#000" />);
      if (t === "A" && !d.semAcento) {
        topo.push(<circle key={"n" + i} className="n v" cx={o[1]} cy={o[2]} r={r} style={{ fill: "var(--ax-icone-acento, transparent)" }} />);
      }
    } else if (t === "D") {
      topo.push(d.semAcento
        ? <circle key={"n" + i} cx={o[1]} cy={o[2]} r={o[3]} fill="currentColor" />
        : <circle key={"n" + i} className="n c" cx={o[1]} cy={o[2]} r={o[3]} style={{ fill: "var(--ax-icone-acento, currentColor)" }} />);
    }
  });
  return (
    <svg
      xmlns="http://www.w3.org/2000/svg"
      viewBox="0 0 24 24"
      width={size}
      height={size}
      fill="none"
      className={"ax-ic-s" + (className ? " " + className : "")}
      role={title ? "img" : undefined}
      aria-hidden={title ? undefined : true}
      {...resto}
    >
      {title ? <title>{title}</title> : null}
      {mascara ? (
        <>
          <mask id={idMascara} maskUnits="userSpaceOnUse" x="0" y="0" width="24" height="24">
            {base}
          </mask>
          <rect width="24" height="24" fill="currentColor" mask={"url(#" + idMascara + ")"} />
        </>
      ) : (
        base
      )}
      {topo}
    </svg>
  );
}

const fabrica = (nome) => {
  const C = (props) => <Icone nome={nome} {...props} />;
  C.displayName = "Icone(" + nome + ")";
  return C;
};

/* ---- interface ---- */
export const IconeFechar = fabrica("fechar");
export const IconeVoltar = fabrica("voltar");
export const IconeCriar = fabrica("criar");
export const IconeExcluir = fabrica("excluir");
export const IconeEditar = fabrica("editar");
export const IconeBaixar = fabrica("baixar");
export const IconePdf = fabrica("pdf");
export const IconePlanilhaCsv = fabrica("planilha-csv");
export const IconeImprimir = fabrica("imprimir");
export const IconeEnviar = fabrica("enviar");
export const IconeWhatsapp = fabrica("whatsapp");
export const IconeCelular = fabrica("celular");
export const IconeBuscar = fabrica("buscar");
export const IconeFiltro = fabrica("filtro");
export const IconeLimparFiltro = fabrica("limpar-filtro");
export const IconeAviso = fabrica("aviso");
export const IconeErro = fabrica("erro");
export const IconeInfo = fabrica("info");
export const IconeConfere = fabrica("confere");
export const IconeAbrirLinha = fabrica("abrir-linha");
export const IconeFecharLinha = fabrica("fechar-linha");
export const IconeOrdenar = fabrica("ordenar");
export const IconeOrdenarAsc = fabrica("ordenar-asc");
export const IconeOrdenarDesc = fabrica("ordenar-desc");
export const IconeCarregando = fabrica("carregando");
export const IconeAtualizar = fabrica("atualizar");
export const IconeDesfazer = fabrica("desfazer");
export const IconeRecorrente = fabrica("recorrente");
export const IconeBloqueado = fabrica("bloqueado");
export const IconeDesbloqueado = fabrica("desbloqueado");
export const IconeAnexo = fabrica("anexo");
export const IconeVer = fabrica("ver");
export const IconeCopiar = fabrica("copiar");
export const IconeLink = fabrica("link");
export const IconeLinkExterno = fabrica("link-externo");
export const IconeEnviarArquivo = fabrica("enviar-arquivo");
export const IconeCalendario = fabrica("calendario");
export const IconeConfiguracao = fabrica("configuracao");
export const IconeSair = fabrica("sair");
export const IconeAjuda = fabrica("ajuda");
export const IconeMaisAcoes = fabrica("mais-acoes");
export const IconeTrocar = fabrica("trocar");
export const IconeMenu = fabrica("menu");
export const IconeInverno = fabrica("inverno");
export const IconeVerao = fabrica("verao");
export const IconePix = fabrica("pix");
export const IconeCarimbo = fabrica("carimbo");
export const IconeAssinado = fabrica("assinado");
export const IconeDesvincular = fabrica("desvincular");
export const IconeProibido = fabrica("proibido");
export const IconeSeta = fabrica("seta");
export const IconeDerivar = fabrica("derivar");
export const IconeRevistoria = fabrica("revistoria");
export const IconeFloracao = fabrica("floracao");
export const IconeCamera = fabrica("camera");
export const IconeImagens = fabrica("imagens");
export const IconeLua = fabrica("lua");
export const IconeColheita = fabrica("colheita");

/* ---- módulos (menu lateral e hubs) ---- */
export const IconePortal = fabrica("portal");
export const IconeContratosCampo = fabrica("contratos-campo");
export const IconeCamposSigef = fabrica("campos-sigef");
export const IconeVistoria = fabrica("vistoria");
export const IconeEntradaNfCampo = fabrica("entrada-nf-campo");
export const IconeEntradaCompraLivre = fabrica("entrada-compra-livre");
export const IconeEstoquesCampo = fabrica("estoques-campo");
export const IconeQualidade = fabrica("qualidade");
export const IconeOrdemProducao = fabrica("ordem-producao");
export const IconeEstoque = fabrica("estoque");
export const IconeCiclosExternos = fabrica("ciclos-externos");
export const IconePedidosCompra = fabrica("pedidos-compra");
export const IconePedidosVenda = fabrica("pedidos-venda");
export const IconeRelacionamento = fabrica("relacionamento");
export const IconeCarregamentos = fabrica("carregamentos");
export const IconeFretes = fabrica("fretes");
export const IconeProntidao = fabrica("prontidao");
export const IconeNfEntradas = fabrica("nf-entradas");
export const IconeNfSaidas = fabrica("nf-saidas");
export const IconeContasPagar = fabrica("contas-pagar");
export const IconeContasReceber = fabrica("contas-receber");
export const IconeEncontroContas = fabrica("encontro-contas");
export const IconeTesouraria = fabrica("tesouraria");
export const IconeTributos = fabrica("tributos");
export const IconePessoal = fabrica("pessoal");
export const IconeBi = fabrica("bi");
export const IconeInteligenciaMercado = fabrica("inteligencia-mercado");
export const IconeResultado = fabrica("resultado");
export const IconeContabilidade = fabrica("contabilidade");
export const IconeRelatorios = fabrica("relatorios");
export const IconeCadastros = fabrica("cadastros");
export const IconeSuporte = fabrica("suporte");
export const IconeContasBancarias = fabrica("contas-bancarias");
export const IconeCartoes = fabrica("cartoes");
export const IconeCondicoesPagamento = fabrica("condicoes-pagamento");
export const IconePlanoContas = fabrica("plano-contas");
export const IconeEmissoresFatura = fabrica("emissores-fatura");
export const IconeOperacoesFiscais = fabrica("operacoes-fiscais");
export const IconeRegrasRetencao = fabrica("regras-retencao");
export const IconeComissaoRepresentante = fabrica("comissao-representante");
export const IconeTabelaIndustrializacao = fabrica("tabela-industrializacao");
export const IconeProdutosSku = fabrica("produtos-sku");
export const IconeFormulasMisturas = fabrica("formulas-misturas");
export const IconeCulturasCultivares = fabrica("culturas-cultivares");
export const IconeEmpresasResponsaveis = fabrica("empresas-responsaveis");
export const IconeMunicipios = fabrica("municipios");
export const IconeClientesFornecedores = fabrica("clientes-fornecedores");
export const IconeMotoristas = fabrica("motoristas");
export const IconeMapaAtividades = fabrica("mapa-atividades");
export const IconeDre = fabrica("dre");
export const IconeBensImobilizado = fabrica("bens-imobilizado");
export const IconeBalancete = fabrica("balancete");
export const IconeDePara = fabrica("de-para");
export const IconeConfronto = fabrica("confronto");
export const IconeFechamentoEstoque = fabrica("fechamento-estoque");
export const IconeReguaEstoque = fabrica("regua-estoque");
export const IconeManualLegal = fabrica("manual-legal");
export const IconeExtratoBancario = fabrica("extrato-bancario");
export const IconeSpedFiscal = fabrica("sped-fiscal");
export const IconePacoteMes = fabrica("pacote-mes");
export const IconeVendas = fabrica("vendas");
export const IconeAuditoriaEstoque = fabrica("auditoria-estoque");
export const IconeMovimentacaoSku = fabrica("movimentacao-sku");
export const IconeAuditoriaCusto = fabrica("auditoria-custo");
export const IconeFluxoCaixa = fabrica("fluxo-caixa");
export const IconeAdiantamentos = fabrica("adiantamentos");
export const IconePrestacaoContasProdutor = fabrica("prestacao-contas-produtor");
export const IconeListaPrecos = fabrica("lista-precos");
export const IconeTermosColeta = fabrica("termos-coleta");
export const IconeMapaProducao = fabrica("mapa-producao");
export const IconeExtratoComissao = fabrica("extrato-comissao");
export const IconeComissaoCompetencia = fabrica("comissao-competencia");

/* ---- apelidos ---- */
export const IconeMovEntrada = IconeNfEntradas;
export const IconeMovSaida = IconeNfSaidas;
export const IconeDuplicatasPagas = IconeContasPagar;
export const IconeDuplicatasRecebidas = IconeContasReceber;
export const IconePedidos = IconePedidosVenda;
export const IconeCamposInscritos = IconeCamposSigef;
export const IconeEstoqueRelatorio = IconeEstoque;
