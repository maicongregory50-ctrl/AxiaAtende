"""#2436 (D3): O CONFERIDOR DA LISTA DAS CHAVES. Reprova:

1. chave que o codigo de `backend\\` le e nao tem ficha em `backend/chaves.py`;
2. ficha de chave que ninguem le (o nome nao aparece em lugar nenhum de `backend\\` fora da lista);
3. linha de liga/desliga num banco recem-migrado sem ficha.

E o que impede a tela Chaves de ficar desatualizada: chave nova sem ficha nao passa na bateria. Ao reprovar,
o teste nomeia a chave; o conserto e escrever a ficha dela em `backend/chaves.py` (nome, o que faz, grupo,
tipo, padrao, chamado e, se for de liga/desliga, as frases da confirmacao).

As formas de leitura que ele reconhece (a casa le chave de varios jeitos, e cada um entrou aqui medido em
06/12/2026): `_ajuste(con, "x")` e `motor._ajuste(con, "x")`; `_ajuste(con, CONSTANTE)` e
`_ajuste(con, modulo.CONSTANTE)`; `atendimento.ajustes WHERE chave = 'x'`; `INSERT INTO atendimento.ajustes
(chave, valor) VALUES ('x'`; os ajudantes `_horas(con, "x"`, `hora("x"`, `aj("x"` e `_gravar_ajuste(con, "x"`;
o ultimo argumento de `Canal(...)` e os valores de `PARA = {...}`. Leitura com o nome montado em variavel nao
e vista: ela teria de passar por uma constante.
"""
import importlib
import re
from pathlib import Path

from backend import chaves
from backend.banco import conexao

BACKEND = Path(__file__).resolve().parents[1] / "backend"
NOME = r"([a-z][a-z0-9_.]*)"

LITERAIS = [
    re.compile(r"""_ajuste\(\s*con\s*,\s*["']%s["']""" % NOME),
    re.compile(r"""atendimento\.ajustes\s+WHERE\s+chave\s*=\s*'%s'""" % NOME),
    re.compile(r"""INSERT INTO atendimento\.ajustes\s*\(chave,\s*valor\)\s*VALUES\s*\('%s'""" % NOME),
    re.compile(r"""\b(?:_horas|hora|aj|_gravar_ajuste)\(\s*(?:con\s*,\s*)?["']%s["']""" % NOME),
    re.compile(r"""\bCanal\([^\n]*["']%s["']\s*(?:,\s*precisa_erp=\w+\s*)?\)""" % NOME),
]
CONSTANTE = re.compile(r"""_ajuste\(\s*con\s*,\s*(?:(\w+)\.)?([A-Z][A-Z0-9_]*)(?![A-Z0-9_\[])""")  # PARA[...] e lido abaixo
PARA = re.compile(r"""^\s*PARA\s*=\s*\{([^}]*)\}""", re.M)


def chaves_lidas(pasta: Path = BACKEND) -> dict[str, set[str]]:
    """Cada chave que o codigo le, com os arquivos onde aparece."""
    lidas: dict[str, set[str]] = {}
    for arq in sorted(pasta.glob("*.py")):
        if arq.name == "chaves.py":
            continue
        texto = arq.read_text(encoding="utf-8")
        nomes = set()
        for rx in LITERAIS:
            nomes.update(m.group(1) for m in rx.finditer(texto))
        for bloco in PARA.finditer(texto):
            nomes.update(re.findall(r""":\s*["']%s["']""" % NOME, bloco.group(1)))
        modulo = importlib.import_module("backend." + arq.stem)
        for m in CONSTANTE.finditer(texto):
            dono = getattr(modulo, m.group(1)) if m.group(1) else modulo
            valor = getattr(dono, m.group(2), None)
            assert isinstance(valor, str), "%s: %s nao e o nome de uma chave" % (arq.name, m.group(0))
            nomes.add(valor)
        for n in nomes:
            lidas.setdefault(n, set()).add(arq.name)
    return lidas


def sem_ficha(fichas=None) -> list[str]:
    fichas = chaves.FICHAS if fichas is None else fichas
    return sorted("%s (lida em %s)" % (k, ", ".join(sorted(a))) for k, a in chaves_lidas().items() if k not in fichas)


def fichas_que_ninguem_le() -> list[str]:
    textos = "\n".join(a.read_text(encoding="utf-8") for a in BACKEND.glob("*.py") if a.name != "chaves.py")
    return sorted(f.chave for f in chaves.FICHAS_LISTA
                  if not re.search(r"""["']%s["']""" % re.escape(f.chave), textos))


def test_toda_chave_lida_tem_ficha():
    assert sem_ficha() == [], "chave lida pelo codigo sem ficha em backend/chaves.py"


def test_o_conferidor_reprova_nomeando_a_chave_sem_ficha():
    """A prova de que ele enxerga: tirando uma ficha de cada forma de leitura, reprova pelo nome."""
    for chave in ("olivia.conduz_vaga", "boletos.receber", "campo.ligado", "olivia.vaga_toque_h",
                  "painel_para", "status_do_dia_para", "pendencias.antivirus_fora_desde"):
        sem = {k: f for k, f in chaves.FICHAS.items() if k != chave}
        achados = sem_ficha(sem)
        assert len(achados) == 1 and achados[0].startswith(chave + " "), (chave, achados)


def test_toda_ficha_e_lida_por_alguem():
    assert fichas_que_ninguem_le() == [], "ficha em backend/chaves.py de chave que o codigo nao le"


def test_toda_linha_de_liga_desliga_do_banco_tem_ficha(cfg):
    with conexao(cfg) as con:
        booleanas = [r["chave"] for r in con.execute(
            "SELECT chave FROM atendimento.ajustes WHERE jsonb_typeof(valor) = 'boolean' ORDER BY chave")]
    assert booleanas
    assert [k for k in booleanas if k not in chaves.FICHAS] == []
    assert [k for k in booleanas if chaves.FICHAS[k].tipo != chaves.LIGA] == []
