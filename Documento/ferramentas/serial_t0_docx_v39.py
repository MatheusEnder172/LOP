"""Gera a v39 a partir da `RELATÓRIO FINAL LOP_v38_limpo.docx` (que não é alterada).

Pedido de 26/11/2026, só nas partes do híbrido serial (Seção 5.5, Seção A.8/A.9 e Seções B.5/B.6):
1. métricas só RMSE e R² (saem MAE e erro máximo);
2. sem resultados da validação cruzada (dobras), da dispersão do comitê e da taxa de retração contra o problema
   inverso; o foco é o teste cego e os quatro ensaios novos (a linha de treino fica na Tabela 5.5.1 e as tabelas
   do Apêndice B continuam com os 16 ensaios, por decisão do usuário);
3. em todo gráfico, tabela e métrica, o ponto t = 10⁻⁶ min com conversão medida igual a zero (o instante inicial;
   10⁻⁶ e não 0 porque algumas modelagens do grupo usam ln(t)).
A Seção 5.6, a Conclusão e a Seção 4.1.4 (comum) não são tocadas (decisão do usuário).

Números e figuras: `serial_t0_v39.py` (Documento/figuras_v39/). Rodar esse antes.
Saídas: `RELATÓRIO FINAL LOP_v39.docx` (alterações controladas, autor "Atualização v39") e `..._v39_limpo.docx`.
Uso: python serial_t0_docx_v39.py
"""

from __future__ import annotations

import copy
import re
import sys
from pathlib import Path

import pandas as pd
from docx.oxml.ns import qn
from lxml import etree
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adequar_grupo4_v24 as v24  # noqa: E402
import apendice_b_v31 as v31  # noqa: E402
import marcar_grupo_v21 as m  # noqa: E402

DOC_DIR = v24.DOC_DIR
BASE = DOC_DIR / "RELATÓRIO FINAL LOP_v38_limpo.docx"
MARCADO = DOC_DIR / "RELATÓRIO FINAL LOP_v39.docx"
LIMPO = DOC_DIR / "RELATÓRIO FINAL LOP_v39_limpo.docx"
FIG = DOC_DIR / "figuras_v39"
DADOS = FIG / "dados"
W_P, W_TBL, W_R, W_T = v24.W_P, v24.W_TBL, v24.W_R, v24.W_T
W_INS = v31.W_INS
M_OMATH = qn("m:oMath")
A_BLIP = qn("a:blip")
R_EMBED = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"
texto = v24.texto
v31.AUTOR, v31.DATA = "Atualização v39", "2026-11-26T12:00:00Z"


# ------------------------------------------------------------------------------------------------- números
def num(x: float, casas: int = 3) -> str:
    s = f"{x:.{casas}f}".replace(".", ",")
    return s.replace("-", "−")


def r2(x: float) -> str:
    """R² com 3 casas; abaixo de 1 mas arredondado para 1,000, sai como "> 0,999"."""
    return "> 0,999" if num(x) == "1,000" and x < 1 else num(x)


def carregar() -> dict:
    c = pd.read_csv(DADOS / "metricas_conjuntos.csv").set_index(["modelo", "conjunto"])
    e16 = pd.read_csv(DADOS / "metricas_por_ensaio_16.csv")
    en = pd.read_csv(DADOS / "metricas_por_ensaio_novos.csv")
    p16 = pd.read_csv(DADOS / "pontos_16_ensaios.csv")
    pn = pd.read_csv(DADOS / "pontos_ensaios_novos.csv")
    return {"c": c, "e16": e16.set_index(["modelo", "ensaio"]), "en": en.set_index(["modelo", "ensaio"]), "p16": p16, "pn": pn}


D = carregar()


def C(modelo, conjunto, col, casas=3):
    if col == "R2":
        return r2(D["c"].loc[(modelo, conjunto), col])
    return num(D["c"].loc[(modelo, conjunto), col], casas)


def E(modelo, ensaio, col, casas=3):
    tab = D["en"] if isinstance(ensaio, str) else D["e16"]
    if col == "R2":
        return r2(tab.loc[(modelo, ensaio), col])
    return num(tab.loc[(modelo, ensaio), col], casas)


# conferências mínimas do que o texto afirma
assert D["p16"].groupby("ensaio")["t_min"].min().eq(1e-6).all() and D["pn"].groupby("ensaio")["t_min"].min().eq(1e-6).all()
assert D["p16"]["X_hib"][D["p16"]["t_min"] == 1e-6].abs().max() < 1e-5
assert D["pn"]["X_hib"][D["pn"]["t_min"] == 1e-6].abs().max() < 1e-5
_ganho = 1 - D["c"].loc[("hib", "Teste cego"), "RMSE"] / D["c"].loc[("novo", "Teste cego"), "RMSE"]
assert round(100 * _ganho) == 74, _ganho


def rmse_por_eta(k):
    p = D["p16"]
    return p.groupby("razao_molar_eta").apply(lambda s: ((s[f"X_{k}"] - s["XZn"]) ** 2).mean() ** 0.5)


_hib_eta, _wb_eta = rmse_por_eta("hib"), rmse_por_eta("novo")

# ------------------------------------------------------------------------------------------------- textos
# marcação: ⟨m:chave⟩ = cópia da equação (OMML) do documento; ⟨sup:x⟩ sobrescrito; ⟨i:x⟩ itálico
T6 = "⟨i:t⟩ = 10⟨sup:−6⟩ min"

P_INTRO = (
    "Esta seção apresenta os resultados do modelo híbrido serial (Seção 4.6), em que a rede neural estima apenas a "
    "taxa de retração das partículas, ⟨m:ν(t)⟩, e a conversão é calculada pelos balanços populacional e de ácido. A "
    "versão final é a média de dez redes treinadas com os 13 ensaios de treino, e o desempenho é avaliado pelo RMSE e "
    "pelo ⟨m:R2⟩, na mesma escala da conversão de zinco, adimensional e entre 0 e 1. Além dos instantes de "
    "amostragem, cada ensaio inclui o instante inicial, em que a conversão medida é nula. Como algumas das modelagens "
    "do grupo dependem de ln(t), que não é definido em ⟨i:t⟩ = 0, esse instante foi representado por " + T6 + ", e o "
    "ponto entra nas figuras, nas tabelas e no cálculo das métricas. Nesse instante, a conversão prevista pelo modelo "
    "serial é inferior a 10⟨sup:−5⟩, ou seja, praticamente nula, como esperado.")

P_TESTE = (
    f"Nos Ensaios 7, 8 e 14, reservados para o teste cego, o RMSE foi de {C('hib', 'Teste cego', 'RMSE')} e o ⟨m:R2⟩, "
    f"de {C('hib', 'Teste cego', 'R2')} (Tabela 5.5.1), frente a {C('novo', 'Teste cego', 'RMSE')} e "
    f"{C('novo', 'Teste cego', 'R2')} do modelo ⟨i:white-box⟩ nos mesmos 24 pontos, o que representa um erro cerca de "
    f"{round(100 * _ganho)}% menor. Com o instante inicial, o ⟨m:R2⟩ passa a considerar toda a subida da conversão, "
    "de zero até o patamar, e fica próximo de 1 para os dois modelos, de modo que a diferença entre eles aparece "
    f"sobretudo no RMSE. Nos 13 ensaios de treino, o RMSE foi de {C('hib', 'Treino', 'RMSE')}, valor que mede a "
    "reprodução das curvas usadas no ajuste, e não a capacidade de previsão.")

LEG_551 = "Desempenho do modelo híbrido serial na previsão da conversão de zinco: coeficiente de determinação e RMSE"

LEG_552 = "Desempenho do modelo híbrido serial nos ensaios novos: RMSE e coeficiente de determinação"

P_FIM = (
    "Portanto, o modelo híbrido serial superou o ⟨i:white-box⟩ nas condições em que ele apresenta desvio sistemático e "
    "manteve a coerência física que está ausente no ⟨i:black-box⟩. As suas limitações se originam do que a rede aprende, "
    "em que a taxa de retração é estimada como função de ⟨m:CA0⟩, ⟨m:η⟩ e ⟨m:t⟩, e não da concentração de ácido em "
    "cada instante, de modo que o modelo reproduz a desaceleração da dissolução, mas não identifica a sua causa, cujos "
    "mecanismos prováveis são discutidos na Seção 5.1. Assim, a previsão é mais confiável nas condições próximas às "
    "dos ensaios de treino, visto que o maior erro ocorreu no Ensaio E1 (η = 0,75), situado entre dois níveis de "
    "razão molar de treino.")

NOVOS_JUNTOS = (
    f" Nos quatro ensaios novos juntos, o RMSE dos dois modelos foi praticamente o mesmo "
    f"({C('hib', 'Ensaios novos', 'RMSE')} no serial e {C('novo', 'Ensaios novos', 'RMSE')} no ⟨i:white-box⟩), pois o "
    "ganho em E2 e E3 é compensado pelo erro maior em E1.")

A_METRICAS = (
    "O desempenho do modelo híbrido foi quantificado pelo coeficiente de determinação (⟨m:R2⟩) e pela raiz do erro "
    "quadrático médio (RMSE), calculados conforme a Seção 4.1.4 (Chicco; Warrens; Jurman, 2021), sobre a conversão "
    "de zinco, comparando a previsão do modelo com a conversão medida. Além dos instantes de amostragem, entra em "
    "cada ensaio o instante inicial, representado por " + T6 + " com conversão medida nula, pois algumas modelagens "
    "do grupo usam ln(t), que não é definido em ⟨i:t⟩ = 0.")

A_TREINO = (
    "As métricas dos ensaios de treino medem a reprodução das curvas usadas no ajuste, e a capacidade de previsão é "
    "avaliada pelo teste cego e pelos quatro ensaios novos.")

A_TESTE = (
    "O modelo híbrido serial final, formado pelo comitê de dez redes escolhidas, foi avaliado uma única vez nos três "
    f"ensaios de teste cego (24 pontos, com o instante inicial), e o RMSE na conversão foi de "
    f"{C('hib', 'Teste cego', 'RMSE', 4)} (⟨m:R2⟩ = {C('hib', 'Teste cego', 'R2')}), contra "
    f"{C('v1', 'Teste cego', 'RMSE', 4)} (⟨m:R2⟩ = {C('v1', 'Teste cego', 'R2')}) da configuração de referência e "
    f"{C('novo', 'Teste cego', 'RMSE', 4)} (⟨m:R2⟩ = {C('novo', 'Teste cego', 'R2')}) do modelo ⟨i:white-box⟩ "
    f"(Tabela A.12 e Figura A.11). Nos ensaios de treino, os erros foram de {C('hib', 'Treino', 'RMSE', 4)}, "
    f"{C('v1', 'Treino', 'RMSE', 4)} e {C('novo', 'Treino', 'RMSE', 4)}, respectivamente. A configuração de "
    "referência, indicada como MLP de referência (v1) nas Tabelas A.12 e A.13, é a primeira versão da rede, definida "
    "antes da busca de hiperparâmetros, com duas camadas ocultas de 64 e 32 neurônios, ativação GELU, normalização "
    "de camada e parada antecipada.")

LEG_A12 = ("Desempenho na conversão de zinco do modelo ⟨i:white-box⟩, da configuração de referência e do modelo híbrido "
           "serial final")

A_7 = (
    "O modelo final foi melhor que a referência nos Ensaios 8 e 14 e pior no Ensaio 7, o de maior excesso de ácido "
    f"(⟨m:η=3,1⟩), com erros de {E('hib', 7, 'RMSE')} contra {E('v1', 7, 'RMSE')}. Como o teste cego tem apenas três "
    "ensaios, diferenças pequenas de erro entre o modelo final e a configuração de referência não são conclusivas.")

B_INTRO = (
    " Nas Seções B.5 e B.6, do modelo híbrido serial, cada ensaio inclui também o instante inicial, representado por "
    + T6 + " com conversão medida nula, e as métricas são o RMSE e o ⟨m:R2⟩, que, com esse ponto, deixa de assumir "
    "valores negativos.")

B5_INTRO = (
    "A Figura B.5 apresenta as curvas previstas pelo modelo híbrido serial nos 16 ensaios, ao lado das do modelo "
    "⟨i:white-box⟩. A Tabela B.9 lista a conversão medida e a prevista no instante inicial (" + T6 + ") e em cada instante "
    "de amostragem, e a Tabela B.10 reúne o RMSE e o ⟨m:R2⟩ de cada ensaio.")

B6_INTRO = (
    "A Figura B.6 apresenta as curvas previstas pelo modelo híbrido serial nos quatro ensaios novos, ao lado das do "
    "modelo ⟨i:white-box⟩. A Tabela B.11 lista a conversão medida e a prevista no instante inicial (" + T6 + ") e em cada "
    "instante de amostragem, e a Tabela B.12 reúne o RMSE e o ⟨m:R2⟩ de cada ensaio.")


# ------------------------------------------------------------------------------------------------- construção
class Construtor:
    def __init__(self, ed, maths: dict):
        self.ed, self.maths = ed, maths

    @staticmethod
    def _run(modelo, txt: str, fmt: str | None = None):
        r = v31.Editor._run_novo(modelo, txt)
        rpr = r.find(qn("w:rPr"))
        if rpr is None:
            rpr = etree.Element(qn("w:rPr"))
            r.insert(0, rpr)
        for x in list(rpr):
            if x.tag in (qn("w:vertAlign"), qn("w:i"), qn("w:iCs")) or x.tag in (v31.W_INS, v31.W_DEL):
                rpr.remove(x)
        if fmt == "i":
            rpr.insert(0, etree.Element(qn("w:i")))
        elif fmt == "sup":
            va = etree.SubElement(rpr, qn("w:vertAlign"))
            va.set(qn("w:val"), "superscript")
        return r

    def pecas(self, modelo_run, s: str) -> list:
        out = []
        pos = 0
        for k in re.finditer(r"⟨(\w+):([^⟩]*)⟩", s):
            if k.start() > pos:
                out.append(self._run(modelo_run, s[pos:k.start()]))
            tipo, val = k.group(1), k.group(2)
            if tipo == "m":
                assert val in self.maths, f"equação não encontrada: {val}"
                out.append(copy.deepcopy(self.maths[val]))
            else:
                out.append(self._run(modelo_run, val, tipo))
            pos = k.end()
        if pos < len(s):
            out.append(self._run(modelo_run, s[pos:]))
        return out

    def paragrafo(self, modelo_p, s: str):
        """Parágrafo novo com o pPr de `modelo_p` e a formatação do primeiro run de texto dele."""
        p = v31.novo_paragrafo(modelo_p, "")
        run_modelo = next(r for r in modelo_p if r.tag == W_R and texto(r))
        for r in list(p):
            if r.tag == W_R:
                p.remove(r)
        for x in self.pecas(run_modelo, s):
            p.append(x)
        return p

    def reescrever(self, p, s: str):
        novo = self.paragrafo(p, s)
        p.addnext(novo)
        self.ed.inserido(novo)
        self.ed.apagar(p)
        return novo

    def legenda(self, p, titulo: str):
        """Mesma legenda (rótulo em negrito e travessão), com o título trocado."""
        novo = copy.deepcopy(p)
        v31.limpar_copia(novo, sem_comentarios=True)
        modelo_titulo, cortar = None, False
        for ch in list(novo):
            if ch.tag == qn("w:pPr"):
                continue
            if cortar:
                novo.remove(ch)
                continue
            t = texto(ch)
            if "–" in t:
                cortar = True
                assert ch.tag == W_R, ch.tag
                a = t.index("–") + 1
                cab, resto = t[:a] + " ", t[a:].strip()
                ch.find(W_T).text = cab
                ch.find(W_T).set(v31.XML_SPACE, "preserve")
                if resto:
                    modelo_titulo = ch
                else:
                    seg = ch.getnext()
                    while seg is not None and not (seg.tag == W_R and texto(seg).strip()):
                        seg = seg.getnext()
                    modelo_titulo = seg
        assert cortar and modelo_titulo is not None, texto(p)[:50]
        for x in self.pecas(modelo_titulo, titulo):
            novo.append(x)
        p.addnext(novo)
        self.ed.inserido(novo)
        self.ed.apagar(p)
        return novo

    def acrescentar(self, p, s: str):
        """Texto (com marcação) no fim do parágrafo, com a formatação do último run de texto."""
        ult = [r for r in p if r.tag == W_R and texto(r)][-1]
        for x in self.pecas(ult, s):
            p.append(x)
            if self.ed.marcado:
                if x.tag == W_R:
                    self.ed._envolver(x, W_INS)
                else:
                    self.ed._marca_tudo(x, W_INS)
        self.ed.log.append(f"   + «{re.sub('⟨[^⟩]*⟩', '…', s).strip()[:80]}»")

    # --- tabelas
    def celula(self, tc, s: str, modelo=None) -> None:
        run = modelo if modelo is not None else next((r for r in tc.iter(W_R) if texto(r).strip()), None)
        run = run if run is not None else next(tc.iter(W_R))
        ps = tc.findall(W_P)
        for p in ps[1:]:
            tc.remove(p)
        p = ps[0]
        for ch in list(p):
            if ch.tag != qn("w:pPr"):
                p.remove(ch)
        for x in self.pecas(run, s):
            p.append(x)

    def trocar_tabela(self, tb, nova):
        tb.addnext(nova)
        self.ed.inserido(nova)
        self.ed.apagar(tb)


def run_de(tc):
    return copy.deepcopy(next(r for r in tc.iter(W_R) if texto(r).strip()))


def copia_tabela(tb):
    n = copy.deepcopy(tb)
    v31.limpar_copia(n, sem_comentarios=True)
    for g in list(n.iter(qn("w:tblGridChange"))):
        g.getparent().remove(g)
    return n


def linhas(tb):
    return tb.findall(qn("w:tr"))


def tcs(tr):
    return tr.findall(qn("w:tc"))


def _grid(tb):
    return tb.find(qn("w:tblGrid")).findall(qn("w:gridCol"))


def _reescalar(tb, total: int) -> None:
    cols = _grid(tb)
    soma = sum(int(g.get(qn("w:w"))) for g in cols)
    for g in cols:
        g.set(qn("w:w"), str(round(int(g.get(qn("w:w"))) * total / soma)))


def tirar_colunas(tb, idxs) -> None:
    total = sum(int(g.get(qn("w:w"))) for g in _grid(tb))
    for tr in linhas(tb):
        cs = tcs(tr)
        for i in sorted(idxs, reverse=True):
            tr.remove(cs[i])
    cols = _grid(tb)
    for i in sorted(idxs, reverse=True):
        cols[i].getparent().remove(cols[i])
    _reescalar(tb, total)


def inserir_coluna(tb, idx: int, largura_rel: float = 1.0) -> None:
    """Coluna nova (cópia da coluna `idx`) inserida antes dela."""
    total = sum(int(g.get(qn("w:w"))) for g in _grid(tb))
    for tr in linhas(tb):
        c = tcs(tr)[idx]
        c.addprevious(copy.deepcopy(c))
    g = _grid(tb)[idx]
    n = copy.deepcopy(g)
    n.set(qn("w:w"), str(round(int(g.get(qn("w:w"))) * largura_rel)))
    g.addprevious(n)
    _reescalar(tb, total)


LARGURA_TEXTO = 9070   # twips (16 cm)


def larguras_conversao(tb) -> None:
    """Ensaio com a largura original e Conversão um pouco mais larga; as colunas de tempo dividem o resto da largura do texto."""
    cols = _grid(tb)
    cols[1].set(qn("w:w"), "1450")   # "Conversão" em negrito cabe numa linha
    fixas = sum(int(g.get(qn("w:w"))) for g in cols[:2])
    for g in cols[2:]:
        g.set(qn("w:w"), str((LARGURA_TEXTO - fixas) // (len(cols) - 2)))
    tblpr = tb.find(qn("w:tblPr"))
    tblw = tblpr.find(qn("w:tblW"))
    if tblw is not None and tblw.get(qn("w:type")) == "dxa":
        tblw.set(qn("w:w"), str(LARGURA_TEXTO))


def nova_imagem(doc, ed, p_img, arquivo: Path):
    novo = copy.deepcopy(p_img)
    v31.limpar_copia(novo, sem_comentarios=True)
    blips = list(novo.iter(A_BLIP))
    assert len(blips) == 1
    rid, _ = doc.part.get_or_add_image(str(arquivo))
    blips[0].set(R_EMBED, rid)
    w, h = Image.open(arquivo).size
    exts = list(novo.iter(qn("wp:extent"))) + list(novo.iter(qn("a:ext")))
    cx = int(exts[0].get("cx"))
    for ext in exts:
        ext.set("cx", str(cx))
        ext.set("cy", str(int(cx * h / w)))
    ids = [int(d.get("id")) for d in doc.element.body.iter(qn("wp:docPr"))]
    for d in novo.iter(qn("wp:docPr")):
        d.set("id", str(max(ids) + 1))
        d.set("name", arquivo.name)
    p_img.addnext(novo)
    ed.inserido(novo)
    ed.apagar(p_img)


# ------------------------------------------------------------------------------------------------- geração
def gerar(marcado: bool):
    log: list[str] = []
    ed = v31.Editor(marcado, log)
    ed.rid = 990000
    doc = m.abrir(BASE)
    body = doc.element.body
    m.desembrulhar(body)
    m.garantir_rpr(body)
    comentarios = v24.ids_de_comentario(body)
    G = [el for el in body if el.tag in (W_P, W_TBL)]

    inicio_serial = [None]

    def unico(inicio: str, depois=None):
        hits = [el for el in G if texto(el).strip().startswith(inicio)]
        depois = depois if depois is not None else inicio_serial[0]
        if depois is not None:
            k = G.index(depois)
            hits = [el for el in hits if G.index(el) > k]
        assert len(hits) == 1, (inicio, len(hits))
        return hits[0]

    def seguinte(el, tag=None):
        n = el.getnext()
        while n is not None and n.tag not in (W_P, W_TBL):
            n = n.getnext()
        assert tag is None or n.tag == tag, (texto(el)[:40], n.tag)
        return n

    # equações reaproveitadas (as da Seção 5.5 e do Apêndice A)
    sec55 = unico("Esta seção apresenta os resultados do modelo híbrido serial (Seção 4.6)")
    inicio_serial[0] = G[G.index(sec55) - 1]
    a9 = unico("A.9 Desempenho do modelo final no teste cego")
    maths = {}
    for el in G[G.index(sec55):G.index(a9) + 20]:
        for mm in el.iter(M_OMATH):
            maths.setdefault("".join(t.text or "" for t in mm.iter(qn("m:t"))), mm)
    k = Construtor(ed, maths)

    # ---------------------------------------------------------------- Seção 5.5
    log.append("== Seção 5.5")
    k.reescrever(sec55, P_INTRO)
    k.reescrever(unico("Nos Ensaios 7, 8 e 14, reservados para o teste cego, o RMSE foi de", depois=sec55), P_TESTE)

    leg = unico("Tabela 5.5.1 –")
    tb = seguinte(leg, W_TBL)
    k.legenda(leg, LEG_551)
    nova = copia_tabela(tb)
    assert [texto(c).strip() for c in tcs(linhas(nova)[0])][3:] == ["R2", "RMSE", "MAE", "Erro máximo"]
    tirar_colunas(nova, [5, 6])
    for tr, conj in zip(linhas(nova)[1:], ("Treino", "Teste cego", "Global")):
        cs = tcs(tr)
        assert texto(cs[0]).strip() == conj
        mod = run_de(cs[2])
        k.celula(cs[2], str(int(D["c"].loc[("hib", conj), "n"])), mod)
        k.celula(cs[3], C("hib", conj, "R2"), mod)
        k.celula(cs[4], C("hib", conj, "RMSE"), mod)
    k.trocar_tabela(tb, nova)

    p = unico("A Figura 5.5.1 compara as curvas previstas")
    ed.trocar(p, "entre 0,014 e 0,018", f"entre {num(_hib_eta.min())} e {num(_hib_eta.max())}")
    ed.trocar(p, "de 0,025 a 0,123", f"de {num(_wb_eta.min())} a {num(_wb_eta.max())}")
    nova_imagem(doc, ed, seguinte(unico("Figura 5.5.1 –")), FIG / "fig_serial_2x2_texto_ensaios_01_07_08_14.png")

    ed.apagar(unico("Como o teste cego contém apenas três ensaios"))
    ed.apagar(unico("Entre as dez redes do comitê, a diferença"))

    leg = unico("Tabela 5.5.2 –")
    tb = seguinte(leg, W_TBL)
    k.legenda(leg, LEG_552)
    nova = copia_tabela(tb)
    assert [texto(c).strip() for c in tcs(linhas(nova)[0])][3:] == ["RMSE", "MAE", "Erro máximo", "R²"]
    tirar_colunas(nova, [4, 5])
    for tr in linhas(nova)[1:]:
        cs = tcs(tr)
        e = texto(cs[0]).strip()
        mod = run_de(cs[3])
        k.celula(cs[3], E("hib", e, "RMSE"), mod)
        k.celula(cs[4], E("hib", e, "R2"), mod)
    k.trocar_tabela(tb, nova)

    p = unico("O erro em E2 e E3 foi inferior ao do modelo white-box")
    ed.trocar(p, "(0,117 e 0,072;", f"({E('novo', 'E2', 'RMSE')} e {E('novo', 'E3', 'RMSE')};")
    ed.trocar(p, "em todos os instantes,", "em todos os instantes de amostragem,")
    p = unico("Nessas condições, um modelo que respeita o balanço de ácido")
    ed.trocar(p, "(0,081 e 0,036)", f"({E('novo', 'E1', 'RMSE')} e {E('novo', 'E4', 'RMSE')})")
    k.acrescentar(p, NOVOS_JUNTOS)
    leg = unico("Figura 5.5.2 –")
    ed.trocar(leg, ", com os rótulos de E2 e E3 trocados em relação à planilha do laboratório", "")
    nova_imagem(doc, ed, seguinte(leg), FIG / "fig_serial_2x2_ensaios_novos.png")
    k.reescrever(unico("Portanto, o modelo híbrido serial superou o white-box"), P_FIM)

    # ---------------------------------------------------------------- Apêndice A (A.8 e A.9)
    log.append("== Apêndice A")
    k.reescrever(unico("O desempenho do modelo híbrido foi quantificado pelo coeficiente"), A_METRICAS)
    k.reescrever(unico("As métricas dos ensaios de treino medem a reprodução"), A_TREINO)
    k.reescrever(unico("O modelo híbrido serial final, formado pelo comitê de dez redes"), A_TESTE)

    leg = unico("Tabela A.12 –")
    tb = seguinte(leg, W_TBL)
    k.legenda(leg, LEG_A12)
    nova = copia_tabela(tb)
    assert [texto(c).strip() for c in tcs(linhas(nova)[0])][3:] == ["R2", "RMSE", "MAE", "Erro máx."]
    tirar_colunas(nova, [5, 6])
    modelo = None
    chaves = {"White-box": "novo", "MLP de referência (v1)": "v1", "MLP final (comitê de dez redes)": "hib"}
    for tr in linhas(nova)[1:]:
        cs = tcs(tr)
        if texto(cs[0]).strip():
            modelo = chaves[texto(cs[0]).strip()]
        conj = texto(cs[1]).strip()
        mod = run_de(cs[2])
        k.celula(cs[2], str(int(D["c"].loc[(modelo, conj), "n"])), mod)
        k.celula(cs[3], C(modelo, conj, "R2"), mod)
        k.celula(cs[4], C(modelo, conj, "RMSE", 4), mod)
    k.trocar_tabela(tb, nova)

    nova_imagem(doc, ed, seguinte(unico("Figura A.11 –")), FIG / "fig_A11_teste_cego_curvas.png")

    leg = unico("Tabela A.13 –")
    tb = seguinte(leg, W_TBL)
    nova = copia_tabela(tb)
    assert [texto(c).strip() for c in tcs(linhas(nova)[0])] == ["Ensaio", "White-box", "MLP de referência (v1)", "MLP final"]
    for tr in linhas(nova)[1:]:
        cs = tcs(tr)
        e = int(texto(cs[0]).strip())
        for c, mod in zip(cs[1:], ("novo", "v1", "hib")):
            k.celula(c, E(mod, e, "RMSE", 4))
    k.trocar_tabela(tb, nova)

    k.reescrever(unico("O modelo final foi melhor que a referência nos Ensaios 8 e 14"), A_7)
    ed.apagar(unico("Um ponto de atenção que deve ser analisado"))
    leg = unico("Figura A.12 –")
    img = seguinte(leg)
    fonte = seguinte(img)
    assert texto(fonte).strip().startswith("Fonte"), texto(fonte)
    for el in (leg, img, fonte):
        ed.apagar(el)

    # ---------------------------------------------------------------- Apêndice B (B.5 e B.6)
    log.append("== Apêndice B")
    k.acrescentar(unico("Este apêndice reúne os resultados completos dos modelos"), B_INTRO)
    for sec, intro, fig, tab_conv, tab_met, pontos, chave_pts, arquivo in (
            ("B.5", B5_INTRO, "Figura B.5 –", "Tabela B.9 –", "Tabela B.10 –", ("(sete pontos por ensaio)", "(oito pontos por ensaio, com o instante inicial)"),
             "p16", "fig_serial_4x4_todos.png"),
            ("B.6", B6_INTRO, "Figura B.6 –", "Tabela B.11 –", "Tabela B.12 –", ("(seis pontos por ensaio)", "(sete pontos por ensaio, com o instante inicial)"),
             "pn", "fig_serial_2x2_ensaios_novos.png")):
        k.reescrever(unico(f"A Figura {sec} apresenta as curvas previstas pelo modelo híbrido serial"), intro)
        nova_imagem(doc, ed, seguinte(unico(fig)), FIG / arquivo)

        leg = unico(tab_conv)
        ed.trocar(leg, "em cada instante de amostragem", "no instante inicial e em cada instante de amostragem")
        tb = seguinte(leg, W_TBL)
        nova = copia_tabela(tb)
        cab = [texto(c).strip() for c in tcs(linhas(nova)[0])]
        assert cab[:3] == ["Ensaio", "Conversão", "0,5 min"], cab
        inserir_coluna(nova, 2)
        larguras_conversao(nova)
        pts = D[chave_pts]
        ensaio = None
        for i, tr in enumerate(linhas(nova)):
            cs = tcs(tr)
            if i == 0:
                k.celula(cs[2], "10⟨sup:−6⟩ min")
                continue
            if texto(cs[0]).strip():
                ensaio = texto(cs[0]).strip().rstrip("*")
            tipo = texto(cs[1]).strip()
            e = ensaio if chave_pts == "pn" else int(ensaio)
            s = pts[(pts["ensaio"].astype(str) == str(e)) & (pts["t_min"] == 1e-6)].iloc[0]
            casas_med = len(texto(cs[3]).strip().split(",")[1])   # mesma quantidade de casas da coluna seguinte
            if tipo == "Medida":
                assert s["XZn"] == 0.0
                k.celula(cs[2], num(0.0, casas_med))
            else:
                assert tipo == "Prevista", tipo
                k.celula(cs[2], num(s["X_hib"], 3))
        k.trocar_tabela(tb, nova)

        leg = unico(tab_met)
        ed.trocar(leg, *pontos)
        tb = seguinte(leg, W_TBL)
        nova = copia_tabela(tb)
        assert [texto(c).strip() for c in tcs(linhas(nova)[0])][3:] == ["RMSE", "MAE", "Erro máximo", "R²"]
        tirar_colunas(nova, [4, 5])
        for tr in linhas(nova)[1:]:
            cs = tcs(tr)
            e = texto(cs[0]).strip().rstrip("*")
            e = e if chave_pts == "pn" else int(e)
            mod = run_de(cs[3])
            k.celula(cs[3], E("hib", e, "RMSE"), mod)
            k.celula(cs[4], E("hib", e, "R2"), mod)
        k.trocar_tabela(tb, nova)

    if not marcado:
        assert v24.ids_de_comentario(body) == comentarios, "marca de comentário perdida"
        usados = {b.get(R_EMBED) for b in body.iter(A_BLIP)}
        for rid, rel in list(doc.part.rels.items()):
            if rel.reltype.endswith("/image") and rid not in usados:
                doc.part.drop_rel(rid)
    return doc, log


def main() -> None:
    doc, log = gerar(True)
    doc.save(MARCADO)
    print("gravado:", MARCADO.name)
    doc, _ = gerar(False)
    doc.save(LIMPO)
    print("gravado:", LIMPO.name)
    print("\n".join(log))


if __name__ == "__main__":
    main()
