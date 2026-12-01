"""Gera a v32 a partir da `RELATÓRIO FINAL LOP - GRUPO-8.docx` (que não é alterada).

Pedido de 19/11/2026: padrão novo para as tabelas e figuras do Apêndice B, nos três modelos do usuário (white-box,
black-box e híbrido serial), tanto nos 16 ensaios de Bortot Coelho (2017) quanto nos quatro ensaios novos:
  figura -> tabela da conversão medida e prevista em cada instante -> tabela de métricas por ensaio
  (Ensaio, CA0, η, RMSE, MAE, Erro máximo, R²).
Decisões do usuário no mesmo dia: R² calculado em cada ensaio, como sai (com a média das medições do próprio
ensaio), e uma frase explicando os valores muito negativos; tabelas de métricas só com as sete colunas do padrão
(saem Conjunto, RMSE na validação cruzada e RMSE do white-box); figura nova dos ensaios novos em cada modelo.
Com isso, as Seções B.5–B.10 viram B.1–B.6 (como a introdução do apêndice já dizia) e as figuras e tabelas
desses modelos passam a B.1–B.6 e B.1–B.12. As seções dos colegas (paralela e PINN) não são tocadas.

Números: lidos dos CSV congelados em `Código/outputs/resultados_por_modelagem/` e conferidos contra as tabelas
de conversão que já estão no documento (as métricas antigas também são conferidas antes de serem trocadas).
Figuras: `figuras_apendice_b_v32.py` (rodar antes).

Saídas: `RELATÓRIO FINAL LOP_v32.docx` (alterações controladas do Word, autor "Atualização v32") e
`..._v32_limpo.docx` (tudo aplicado).
Uso: python apendice_b_v32.py
"""

from __future__ import annotations

import copy
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from docx.oxml.ns import qn
from docx.shared import Emu
from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adequar_grupo4_v24 as v24  # noqa: E402
import apendice_b_v31 as v31  # noqa: E402
import marcar_grupo_v21 as m  # noqa: E402

DOC_DIR = v24.DOC_DIR
BASE = DOC_DIR / "RELATÓRIO FINAL LOP - GRUPO-8.docx"
MARCADO = DOC_DIR / "RELATÓRIO FINAL LOP_v32.docx"
LIMPO = DOC_DIR / "RELATÓRIO FINAL LOP_v32_limpo.docx"
FIGS = DOC_DIR / "figuras_v32"
RES = DOC_DIR.parent / "Código" / "outputs" / "resultados_por_modelagem"
W_P, W_TBL, W_R, W_T = v24.W_P, v24.W_TBL, v24.W_R, v24.W_T
texto = v24.texto
v31.AUTOR, v31.DATA = "Atualização v32", "2026-11-19T12:00:00Z"
DIF_3A_CASA: list = []
LARGURA_FIG = Emu(5760000)   # mesma largura das Figuras 5.2.2 e 5.5.2 (2x2 dos ensaios novos)

R2_FRASE = (" O R² de cada ensaio é calculado com a média das medições do próprio ensaio e, onde a conversão medida "
            "quase não varia, como nos ensaios que atingem o patamar logo no início, assume valores muito negativos "
            "mesmo com erros pequenos; nesses casos, o RMSE e o MAE são as métricas de referência.")

# ------------------------------------------------------------------------------------------------- textos
# *x* = itálico. Cada seção: (título antigo, título novo, intro antiga (início) ou None, intro nova,
#                             figura nova (arquivo, legenda) ou None)
SECOES = [
    ("B.5 Modelo white-box: ensaios do planejamento original", "B.1", "A Figura B.13 apresenta as curvas previstas",
     "A Figura B.1 apresenta as curvas previstas pelo modelo *white-box* nos 16 ensaios de Bortot Coelho (2017). "
     "A Tabela B.1 lista a conversão medida e a prevista em cada instante de amostragem, e a Tabela B.2 reúne as "
     "métricas de cada ensaio.", None),
    ("B.6 Modelo white-box: ensaios novos", "B.2", "A Tabela B.16 lista a conversão prevista pelo modelo white-box",
     "A Figura B.2 apresenta as curvas previstas pelo modelo *white-box* nos quatro ensaios novos. A Tabela B.3 lista "
     "a conversão medida e a prevista em cada instante de amostragem, e a Tabela B.4 reúne as métricas de cada "
     "ensaio.",
     ("fig_whitebox_2x2_ensaios_novos.png",
      "Figura B.2 – |Conversão de zinco medida e prevista pelo modelo *white-box* nos quatro ensaios novos")),
    ("B.7 Modelo black-box: ensaios do planejamento original", "B.3", "A Figura B.12 apresenta as curvas previstas",
     "A Figura B.3 apresenta as curvas previstas pelo modelo *black-box* nos 16 ensaios, a partir de 0,5 min, ao "
     "lado das do modelo *white-box*. A Tabela B.5 lista a conversão medida e a prevista em cada instante de "
     "amostragem, e a Tabela B.6 reúne as métricas de cada ensaio.", None),
    ("B.8 Modelo black-box: ensaios novos", "B.4", None,
     "A Figura B.4 apresenta as curvas previstas pelo modelo *black-box* nos quatro ensaios novos, a partir de "
     "0,5 min, ao lado das do modelo *white-box*. A Tabela B.7 lista a conversão medida e a prevista em cada "
     "instante de amostragem, e a Tabela B.8 reúne as métricas de cada ensaio.",
     ("fig_mlp_pura_2x2_ensaios_novos.png",
      "Figura B.4 – |Conversão de zinco medida e prevista pelo modelo *black-box* (MLP pura) e pelo modelo "
      "*white-box* nos quatro ensaios novos")),
    ("B.9 Modelo híbrido serial: ensaios do planejamento original", "B.5", "A Figura B.11 apresenta as curvas previstas",
     "A Figura B.5 apresenta as curvas previstas pelo modelo híbrido serial nos 16 ensaios, ao lado das do modelo "
     "*white-box*. A Tabela B.9 lista a conversão medida e a prevista em cada instante de amostragem, e a "
     "Tabela B.10 reúne as métricas de cada ensaio.", None),
    ("B.10 Modelo híbrido serial: ensaios novos", "B.6", "A Tabela B.16 lista a conversão prevista pelo modelo híbrido",
     "A Figura B.6 apresenta as curvas previstas pelo modelo híbrido serial nos quatro ensaios novos, ao lado das do "
     "modelo *white-box*. A Tabela B.11 lista a conversão medida e a prevista em cada instante de amostragem, e a "
     "Tabela B.12 reúne as métricas de cada ensaio.",
     ("fig_serial_2x2_ensaios_novos.png",
      "Figura B.6 – |Conversão de zinco medida e prevista pelo modelo híbrido serial e pelo modelo *white-box* "
      "nos quatro ensaios novos")),
]

# legendas que ficam (rótulo antigo -> novo; trechos que saem)
LEGENDAS = [
    (0, "Figura B.13 –", "Figura B.1 –", []),
    (0, "Tabela B.19 –", "Tabela B.1 –", []),
    (1, "Tabela B.21 –", "Tabela B.3 –", [" (rótulos de E2 e E3 trocados em relação à planilha)"]),
    (2, "Figura B.12 –", "Figura B.3 –", []),
    (2, "Tabela B.15 –", "Tabela B.5 –", []),
    (3, "Tabela B.16 –", "Tabela B.7 –", []),
    (4, "Figura B.11 –", "Figura B.5 –", []),
    (4, "Tabela B.11 –", "Tabela B.9 –", []),
    (5, "Tabela B.12 –", "Tabela B.11 –", [" e pelo modelo white-box"]),
]
# legendas das tabelas de métricas antigas (saem com a tabela e a fonte)
METRICAS_ANTIGAS = {0: "Tabela B.18 –", 2: "Tabela B.14 –", 4: "Tabela B.10 –"}
# tabelas de métricas novas: (seção, legenda)
METRICAS_NOVAS = [
    (0, "Tabela B.2 – |Métricas do modelo *white-box* em cada ensaio do planejamento original (sete pontos por "
        "ensaio); o asterisco indica ensaio de teste cego"),
    (1, "Tabela B.4 – |Métricas do modelo *white-box* em cada ensaio novo (seis pontos por ensaio)"),
    (2, "Tabela B.6 – |Métricas do modelo *black-box* em cada ensaio do planejamento original (sete pontos por "
        "ensaio); o asterisco indica ensaio de teste cego"),
    (3, "Tabela B.8 – |Métricas do modelo *black-box* em cada ensaio novo (seis pontos por ensaio)"),
    (4, "Tabela B.10 – |Métricas do modelo híbrido serial em cada ensaio do planejamento original (sete pontos por "
        "ensaio); o asterisco indica ensaio de teste cego"),
    (5, "Tabela B.12 – |Métricas do modelo híbrido serial em cada ensaio novo (seis pontos por ensaio)"),
]


# ------------------------------------------------------------------------------------------------- números
def dados() -> dict:
    """{secao: DataFrame dos pontos com coluna 'prev'} para as seis seções (0 a 5)."""
    bb = pd.read_csv(RES / "mlp_pura/dados_plotados.csv")
    se = pd.read_csv(RES / "serial/dados_plotados.csv")
    bbn = pd.read_csv(RES / "mlp_pura/ensaios_novos/dados_plotados_ensaios_novos.csv")
    sen = pd.read_csv(RES / "serial/ensaios_novos/dados_plotados_ensaios_novos.csv")
    assert np.allclose(bb.XZn_whitebox_novo, se.XZn_whitebox_novo) and np.allclose(bb.XZn_exp, se.XZn_exp)
    assert np.allclose(bbn.XZn_whitebox_novo, sen.XZn_whitebox_novo) and np.allclose(bbn.XZn_exp, sen.XZn_exp)
    pares = [(bb, "XZn_whitebox_novo"), (bbn, "XZn_whitebox_novo"), (bb, "XZn_mlp_pura"), (bbn, "XZn_mlp_pura"),
             (se, "XZn_serial"), (sen, "XZn_serial")]
    return {k: d.assign(prev=d[c]) for k, (d, c) in enumerate(pares)}


def metricas(d: pd.DataFrame) -> list[dict]:
    linhas = []
    for e, s in d.groupby("ensaio", sort=False):
        err = s["prev"] - s["XZn_exp"]
        sst = ((s["XZn_exp"] - s["XZn_exp"].mean()) ** 2).sum()
        cego = "particao" in s and s["particao"].iloc[0] == "teste cego"
        linhas.append({"ensaio": f"{e}*" if cego else str(e), "CA0": s["CA0_mol_L"].iloc[0], "eta": s["eta"].iloc[0],
                       "RMSE": float(np.sqrt((err ** 2).mean())), "MAE": float(err.abs().mean()),
                       "Emax": float(err.abs().max()), "R2": float(1 - (err ** 2).sum() / sst)})
    return linhas


def num(x: float, casas: int = 3) -> str:
    s = f"{x:.{casas}f}".replace(".", ",")
    return s.replace("-", "−") if s.lstrip("-").strip("0,") else s.lstrip("-")


def cond(x: float, novos: bool) -> str:
    return num(x, 2) if novos else num(x, 1)


# ------------------------------------------------------------------------------------------------- docx
def celulas(tr) -> list:
    return tr.findall(qn("w:tc"))


def texto_celula(tc) -> str:
    return "".join(t.text or "" for t in tc.iter(W_T)).strip()


def por_na_celula(tc, txt: str, rpr_modelo) -> None:
    p = tc.find(W_P)
    runs = [r for r in p if r.tag == W_R]
    rpr = copy.deepcopy(rpr_modelo)   # a célula vazia do R² no GRUPO-8 tem outro corpo de letra
    for r in runs:
        p.remove(r)
    r = etree.SubElement(p, W_R)
    r.append(rpr)
    t = etree.SubElement(r, W_T)
    t.text = txt
    t.set(v31.XML_SPACE, "preserve")


def tabela_metricas(modelo, linhas: list[dict], novos: bool):
    """Cópia da tabela de métricas do white-box (GRUPO-8) com as linhas e os números dados."""
    tb = copy.deepcopy(modelo)
    v31.limpar_copia(tb, sem_comentarios=True)
    trs = tb.findall(qn("w:tr"))
    cab, corpo = trs[0], trs[1:]
    # cabeçalho: η sem "(–)" e subscrito de C_A0 no mesmo corpo (o GRUPO-8 o tem em 17 pt)
    for t in cab.iter(W_T):
        if t.text and "(–)" in t.text:
            t.text = t.text.replace(" (–)", "")
    for sz in cab.iter(qn("w:sz"), qn("w:szCs")):
        if sz.get(qn("w:val")) == "34":
            sz.set(qn("w:val"), "20")
    assert [texto_celula(c) for c in celulas(cab)] == ["Ensaio", "CA0 (mol/L)", "η", "RMSE", "MAE", "Erro máximo", "R²"]
    rpr = copy.deepcopy(next(corpo[0].iter(W_R)).find(qn("w:rPr")))
    # o modelo tem 16 linhas; a última tem a borda de baixo
    for tr in corpo[len(linhas) - 1:-1]:
        tb.remove(tr)
    corpo = tb.findall(qn("w:tr"))[1:]
    assert len(corpo) == len(linhas)
    for tr, L in zip(corpo, linhas):
        vals = [L["ensaio"], cond(L["CA0"], novos), cond(L["eta"], novos), num(L["RMSE"]), num(L["MAE"]),
                num(L["Emax"]), num(L["R2"])]
        for tc, v in zip(celulas(tr), vals):
            por_na_celula(tc, v, rpr)
    return tb


def conferir_conversao(tb, d: pd.DataFrame, novos: bool) -> None:
    """A tabela de conversão medida/prevista do documento bate com o CSV (3 casas; medida dos 16 com 2)."""
    linhas = [[texto_celula(c) for c in celulas(tr)] for tr in tb.findall(qn("w:tr"))[1:]]
    ensaios = list(d["ensaio"].unique())
    assert len(linhas) == 2 * len(ensaios), len(linhas)
    for i, e in enumerate(ensaios):
        s = d[d["ensaio"] == e]
        med, prev = linhas[2 * i][2:], linhas[2 * i + 1][2:]
        assert linhas[2 * i][0].rstrip("*") == str(e), (linhas[2 * i][0], e)
        assert med == [num(x, 3 if novos else 2) for x in s["XZn_exp"]], (e, med)
        # a tabela do white-box nos 16 ensaios veio da simulação do colega: difere na 3ª casa em poucos pontos
        doc = np.array([float(x.replace(",", ".")) for x in prev])
        assert np.abs(doc - s["prev"].to_numpy()).max() <= 0.0011, (e, prev)
        DIF_3A_CASA.extend((e, a, b) for a, b in zip(prev, s["prev"]) if a != num(b))


def conferir_metricas_antigas(tb, linhas: list[dict]) -> None:
    """RMSE, MAE e erro máximo das tabelas que saem são os mesmos que entram (só muda o formato)."""
    trs = tb.findall(qn("w:tr"))
    cab = [texto_celula(c) for c in celulas(trs[0])]
    i_rmse = cab.index("RMSE")
    for tr, L in zip(trs[1:], linhas):
        v = [texto_celula(c) for c in celulas(tr)]
        assert v[0] == L["ensaio"], (v[0], L["ensaio"])
        assert v[i_rmse:i_rmse + 3] == [num(L["RMSE"]), num(L["MAE"]), num(L["Emax"])], (v, L)


def paragrafo(modelo, marcado: str):
    """Parágrafo com o pPr de `modelo`; `marcado`: 'Rótulo – |texto com *itálico*' (rótulo em negrito) ou só texto."""
    p = etree.Element(W_P)
    ppr = modelo.find(qn("w:pPr"))
    if ppr is not None:
        ppr = copy.deepcopy(ppr)
        for x in list(ppr.iter(v31.W_INS, v31.W_DEL)):
            x.getparent().remove(x)
        p.append(ppr)
    base = next(r for r in modelo if r.tag == W_R and texto(r))
    rotulo, _, corpo = marcado.rpartition("|")
    pedacos = ([(rotulo, "b")] if rotulo else []) + [(s, "i" if k % 2 else "") for k, s in enumerate(corpo.split("*"))]
    for s, fmt in pedacos:
        if not s:
            continue
        r = v31.Editor._run_novo(base, s)
        rpr = r.find(qn("w:rPr"))
        if rpr is None:
            rpr = etree.Element(qn("w:rPr"))
            r.insert(0, rpr)
        for x in list(rpr):
            if x.tag in (qn("w:b"), qn("w:bCs"), qn("w:i"), qn("w:iCs"), qn("w:color")):
                rpr.remove(x)
        for tag in ((qn("w:b"), qn("w:bCs")) if fmt == "b" else (qn("w:i"), qn("w:iCs")) if fmt == "i" else ()):
            el = etree.Element(tag)
            el.set(qn("w:val"), "1")
            rpr.insert(0, el)
        p.append(r)
    return p


def paragrafo_figura(doc, modelo, arquivo: Path):
    p = etree.Element(W_P)
    ppr = modelo.find(qn("w:pPr"))
    if ppr is not None:
        p.append(copy.deepcopy(ppr))
    inline = doc.part.new_pic_inline(str(arquivo), LARGURA_FIG, None)
    r = etree.SubElement(p, W_R)
    dr = etree.SubElement(r, qn("w:drawing"))
    dr.append(inline)
    return p


# ------------------------------------------------------------------------------------------------- principal
def gerar(marcado: bool) -> tuple:
    log: list[str] = []
    ed = v31.Editor(marcado, log)
    ed.rid = 920000
    doc = m.abrir(BASE)
    body = doc.element.body
    m.desembrulhar(body)
    m.garantir_rpr(body)
    log.append(f"(marcas de comentário repetidas retiradas: {v31.tirar_marcas_repetidas(body)})")
    comentarios = v24.ids_de_comentario(body)
    G = [el for el in body if el.tag in (W_P, W_TBL)]
    D = dados()
    MET = {k: metricas(d) for k, d in D.items()}

    i_apB = v31.achar(G, "APÊNDICE B - RESULTADOS COMPLEMENTARES")
    i_par = v31.achar(G, "B.10 Modelo híbrido paralelo cooperativo", i_apB)
    ini = [v31.achar(G, s[0], i_apB) for s in SECOES]
    assert ini == sorted(ini) and ini[-1] < i_par
    fim = ini[1:] + [i_par]
    bloco = [G[a:b] for a, b in zip(ini, fim)]

    def no_bloco(k, inicio):
        hits = [el for el in bloco[k] if texto(el).strip().startswith(inicio)]
        assert len(hits) == 1, (k, inicio, len(hits))
        return hits[0]

    def tabela_depois(el):
        tb = el.getnext()
        assert tb.tag == W_TBL, texto(el)[:50]
        return tb

    def fonte_depois(tb):
        f = tb.getnext()
        assert texto(f).strip().startswith("Fonte:"), texto(f)[:50]
        return f

    # ---- guardar referências antes de mexer
    fonte_modelo = copy.deepcopy(no_bloco(0, "Fonte:") if False else fonte_depois(tabela_depois(no_bloco(0, "Tabela B.18 –"))))
    leg_modelo = copy.deepcopy(no_bloco(0, "Tabela B.18 –"))
    tab_modelo = copy.deepcopy(tabela_depois(no_bloco(0, "Tabela B.18 –")))
    intro_modelo = copy.deepcopy(no_bloco(0, "A Figura B.13 apresenta"))
    img_modelo = next(el for el in bloco[2] if el.find(".//" + qn("w:drawing")) is not None)
    leg_fig_modelo = copy.deepcopy(no_bloco(2, "Figura B.12 –"))
    conv = {0: "Tabela B.19 –", 1: "Tabela B.21 –", 2: "Tabela B.15 –", 3: "Tabela B.16 –", 4: "Tabela B.11 –",
            5: "Tabela B.12 –"}
    conv_leg = {k: no_bloco(k, s) for k, s in conv.items()}
    conv_tab = {k: tabela_depois(p) for k, p in conv_leg.items()}

    # ---- conferências dos números
    for k in range(6):
        if k == 5:   # a tabela da serial nos novos diz "Prevista (serial)"; confere depois de trocar
            continue
        conferir_conversao(conv_tab[k], D[k], novos=k % 2 == 1)
    for k, leg in METRICAS_ANTIGAS.items():
        conferir_metricas_antigas(tabela_depois(no_bloco(k, leg)), MET[k])

    # ---- introdução do apêndice
    log.append("== Apêndice B: introdução")
    ed.acrescentar(G[i_apB + 1], None, R2_FRASE)

    for k, (titulo, novo_num, intro_antiga, intro_nova, fig) in enumerate(SECOES):
        log.append(f"== Seção {titulo[:5].strip()} -> {novo_num}")
        h = G[ini[k]]
        ed.trocar_em(h, 0, len(titulo.split(" ")[0]), novo_num)
        # texto de abertura
        if intro_antiga:
            p_old = no_bloco(k, intro_antiga)
            p_new = paragrafo(p_old, intro_nova)
            p_old.addnext(p_new)
            ed.apagar(p_old)
        else:
            p_new = paragrafo(intro_modelo, intro_nova)
            h.addnext(p_new)
        ed.inserido(p_new)
        # figura nova (ensaios novos)
        if fig:
            arq, legenda = fig
            els = [paragrafo_figura(doc, img_modelo, FIGS / arq), paragrafo(leg_fig_modelo, legenda),
                   copy.deepcopy(fonte_modelo)]
            anc = p_new
            for el in els:
                anc.addnext(el)
                anc = el
                ed.inserido(el)
        # tabela de métricas antiga sai
        if k in METRICAS_ANTIGAS:
            leg = no_bloco(k, METRICAS_ANTIGAS[k])
            tb = tabela_depois(leg)
            fo = fonte_depois(tb)
            for el in (leg, tb, fo):
                ed.apagar(el)

    # ---- legendas que ficam e tabela da serial
    log.append("== Legendas renumeradas")
    for k, antigo, novo, sai in LEGENDAS:
        p = no_bloco(k, antigo)
        ed.trocar(p, antigo, novo)
        for s in sai:
            ed.trocar(p, s, "")
    for tr in conv_tab[5].findall(qn("w:tr")):
        tc = celulas(tr)[1]
        if texto_celula(tc) == "Prevista (serial)":
            ed.trocar(tc.find(W_P), " (serial)", "")
    if not marcado:
        conferir_conversao(conv_tab[5], D[5], novos=True)

    # ---- tabelas de métricas novas, depois da fonte da tabela de conversão
    log.append("== Tabelas de métricas novas")
    for k, legenda in METRICAS_NOVAS:
        anc = fonte_depois(conv_tab[k])
        els = [paragrafo(leg_modelo, legenda), tabela_metricas(tab_modelo, MET[k], novos=k % 2 == 1),
               copy.deepcopy(fonte_modelo)]
        for el in els:
            anc.addnext(el)
            anc = el
            ed.inserido(el)

    # ---- conferências finais
    if not marcado:
        assert v24.ids_de_comentario(body) == comentarios, "marca de comentário perdida"
        H = [el for el in body if el.tag in (W_P, W_TBL)]
        a = v31.achar(H, "APÊNDICE B - RESULTADOS COMPLEMENTARES")
        b = v31.achar(H, "B.10 Modelo híbrido paralelo cooperativo", a)
        parte = "\n".join(texto(el) for el in H[a:b])
        rot = re.findall(r"^(Figura|Tabela) B\.(\d+) –", parte, flags=re.M)
        assert [int(n) for t, n in rot if t == "Figura"] == list(range(1, 7)), rot
        assert [int(n) for t, n in rot if t == "Tabela"] == list(range(1, 13)), rot
        assert [re.match(r"B\.(\d+) ", texto(el).strip()).group(1) for el in H[a:b]
                if re.match(r"B\.\d+ Modelo", texto(el).strip())] == [str(i) for i in range(1, 7)]
        for proibido in ("rótulos de E2 e E3", "validação cruzada", "RMSE do white-box", "(serial)"):
            assert proibido not in parte, proibido
        assert sum(1 for el in H[a:b] if el.find(".//" + qn("w:drawing")) is not None) == 6
    return doc, log


def main() -> None:
    doc, log = gerar(marcado=True)
    doc.save(MARCADO)
    print(f"gravado: {MARCADO.name}")
    doc, _ = gerar(marcado=False)
    doc.save(LIMPO)
    print(f"gravado: {LIMPO.name}")
    print("\n".join(log))
    print("\nTabela de conversão vs CSV, diferenças na 3ª casa (ensaio, documento, CSV):",
          sorted({(str(e), a, round(float(b), 5)) for e, a, b in DIF_3A_CASA}))
    D = dados()
    print("\nMétricas (RMSE, MAE, Emax, R²):")
    for k in range(6):
        print(f"  seção B.{k + 1}:", "; ".join(f"{L['ensaio']} {num(L['RMSE'])}/{num(L['MAE'])}/{num(L['Emax'])}/"
                                              f"{num(L['R2'])}" for L in metricas(D[k])))


if __name__ == "__main__":
    main()
