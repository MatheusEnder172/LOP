"""Tabela de comparação (formato da Tabela 5.6.1) regerada só com as tabelas das Seções 5.1-5.4
do RELATÓRIO FINAL LOP_GRUPO 12 (white-box, black-box, híbrido paralelo e híbrido serial).
Lê os valores direto do documento (texto aceito: w:t e m:t, sem w:delText); nada é recalculado.
Coluna "Conjunto" entre "Modelo" e "R²" (pedido de um membro do grupo, 27/11/2026)."""
import sys
import docx
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

sys.stdout.reconfigure(encoding='utf-8')
BASE = r'C:\us trem\Doc\UFMG\9\Lop\Codigo_v4\Documento'
SRC = BASE + r'\RELATÓRIO FINAL LOP_GRUPO 12.docx'
OUT = BASE + r'\tabela_consolidada\Tabela 5.6.1 regerada - GRUPO 12.docx'
W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
M = '{http://schemas.openxmlformats.org/officeDocument/2006/math}'


def txt(e):
    return ''.join(x.text or '' for x in e.iter() if x.tag in (W + 't', M + 't')).strip()


# ---------- leitura das tabelas das Seções 5.1-5.4 (para antes da Comparação) ----------
d = docx.Document(SRC)
seq, inres, cap = [], False, None
for el in d.element.body.iter():
    if el.tag == W + 'p':
        t = txt(el)
        if t == 'RESULTADOS E DISCUSSÃO':
            inres = True
        if t.startswith('COMPARAÇÃO ENTRE AS MODELAGENS'):
            inres = False
        if inres and t.startswith('Tabela 5'):
            cap = t
    elif inres and el.tag == W + 'tbl' and el.find('.//' + W + 'tbl') is None:
        rows = [[txt(tc) for tc in tr.findall(W + 'tc')] for tr in el.findall(W + 'tr')]
        seq.append((cap, rows))


def modelo(c):
    c = c.lower()
    if 'white-box' in c:
        return 'White-box'
    if 'paralelo' in c:
        return 'Híbrido paralelo'
    if 'serial' in c:
        return 'Híbrido serial'
    return 'Black-box'  # "puramente orientado por dados" e "MLP"


dados, cond = {}, {}  # (conjunto, modelo) -> (R², RMSE, erro máximo)
for c, rows in seq:
    assert rows[0][-2:] == ['RMSE', 'Erro máximo'], rows[0]
    mod = modelo(c)
    for r in rows[1:]:
        if r[0] in ('Teste cego', 'Global') or r[0].startswith('E'):
            dados[(r[0], mod)] = tuple(r[-3:])
        if r[0].startswith('E'):
            cond[r[0]] = (r[1], r[2])

MODS = ['White-box', 'Black-box', 'Híbrido paralelo', 'Híbrido serial']
GRUPOS = [('Teste cego', ['Teste cego', '(Ensaios 7, 8 e 14; 24 pontos)']),
          ('Global', ['16 ensaios', '(128 pontos)'])]
for e in ['E1', 'E2', 'E3', 'E4']:
    ca, eta = cond[e]
    GRUPOS.append((e, [f'Ensaio {e}', f'(CA0 = {ca} mol/L; η = {eta})']))
for g, _ in GRUPOS:
    for m in MODS:
        assert (g, m) in dados, (g, m)
        print(g, m, dados[(g, m)])

# ---------- documento ----------
out = docx.Document()
sec = out.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(3), Cm(2), Cm(3), Cm(2)
st = out.styles['Normal']
st.font.name = 'Arial'
st.font.size = Pt(10)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
st.paragraph_format.space_after = Pt(0)
CENTRO, ESQ = WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT


def par(texto, size=10, after=0):
    p = out.add_paragraph()
    p.alignment = CENTRO
    p.paragraph_format.space_after = Pt(after)
    p.add_run(texto).font.size = Pt(size)


def borda(cell, lados, sz):
    tcPr = cell._tc.get_or_add_tcPr()
    b = tcPr.find(qn('w:tcBorders'))
    if b is None:
        b = OxmlElement('w:tcBorders')
        tcPr.append(b)
    for lado in lados:
        e = OxmlElement(f'w:{lado}')
        e.set(qn('w:val'), 'single'); e.set(qn('w:sz'), str(sz)); e.set(qn('w:color'), '000000')
        b.append(e)


def cel(cell, linhas, bold=False, italic=False, align=CENTRO):
    if isinstance(linhas, str):
        linhas = [linhas]
    cell.text = ''
    p = cell.paragraphs[0]
    p.alignment = align
    for k, linha in enumerate(linhas):
        if k:
            p.add_run().add_break()
        partes = [(linha, False)]
        if 'CA0' in linha:
            a, b_ = linha.split('CA0', 1)
            partes = [(a, False), ('C', False), ('A0', True), (b_, False)]
        for t_, sub in partes:
            r = p.add_run(t_)
            r.bold, r.italic, r.font.subscript = bold, italic, sub


par('Tabela 5.6.1 – Desempenho das quatro modelagens na previsão da conversão de zinco nos ensaios '
    'de teste cego, nos 16 ensaios do planejamento original e em cada ensaio novo: coeficiente de '
    'determinação, RMSE e erro máximo', after=6)
larg = [Cm(3.2), Cm(5.5), Cm(2.1), Cm(2.1), Cm(2.9)]
t = out.add_table(rows=1, cols=5)
t.alignment = WD_TABLE_ALIGNMENT.CENTER
t.autofit = False
lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); t._tbl.tblPr.append(lay)
for gc, w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), larg):
    gc.set(qn('w:w'), str(int(w.twips)))
for i, h in enumerate(['Modelo', 'Conjunto', 'R²', 'RMSE', 'Erro máximo']):
    cel(t.rows[0].cells[i], h, bold=True, align=ESQ if i == 0 else CENTRO)
    borda(t.rows[0].cells[i], ['top', 'bottom'], 12)
for gi, (g, rotulo) in enumerate(GRUPOS):
    linhas = []
    for m in MODS:
        row = t.add_row()
        linhas.append(row)
        cel(row.cells[0], m, align=ESQ)
        for i, v in enumerate(dados[(g, m)]):
            cel(row.cells[i + 2], v)
    c = linhas[0].cells[1].merge(linhas[-1].cells[1])
    cel(c, rotulo, italic=True)
    c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    ultimo = gi == len(GRUPOS) - 1
    # borda nos w:tc reais da última linha (inclui a continuação da célula mesclada)
    from docx.table import _Cell
    for tc in linhas[-1]._tr.tc_lst:
        borda(_Cell(tc, t), ['bottom'], 12 if ultimo else 4)
for row in t.rows:
    for i, c in enumerate(row.cells):
        c.width = larg[i]
# linha vertical entre "Modelo" e "Conjunto" (pedido do usuário, 27/11/2026), em todos os w:tc
from docx.table import _Cell as _C
for tr in t._tbl.tr_lst:
    # linhas verticais entre todas as colunas (laterais externas abertas, como nas tabelas do relatório)
    for tc in tr.tc_lst[1:]:
        borda(_C(tc, t), ['left'], 4)
par('Fonte: Elaborado pelos autores (2026)', size=9, after=6)
out.save(OUT)
print('salvo', OUT)
