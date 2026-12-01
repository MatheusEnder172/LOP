"""Gera a v37 a partir da `RELATÓRIO FINAL LOP - GRUPO-9.docx` (que não é alterada).

Pedido de 20/11/2026: faltava o R² nas tabelas dos ensaios novos da parte do usuário nos Resultados, a do black-box
(Tabela 5.2.2) e a do híbrido serial (rotulada 5.4.2 no documento, na Seção 5.5). Entra uma coluna R² no fim, como na
Tabela 5.1.2 do white-box e nas tabelas do Apêndice B, com os mesmos valores das Tabelas B.8 e B.12 (R² de cada ensaio,
com a média das medições do próprio ensaio). As legendas passam a citar o coeficiente de determinação; a do serial,
que citava colunas que a tabela não tem (limite estequiométrico, conversão em 15 min), fica como a do black-box.

Saídas: `RELATÓRIO FINAL LOP_v37.docx` (alterações controladas, autor "Atualização v37"; a coluna nova aparece com o
texto marcado como inserido) e `..._v37_limpo.docx`.
Uso: python r2_resultados_v37.py
"""

from __future__ import annotations

import copy
import sys
from pathlib import Path

from docx.oxml.ns import qn

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adequar_grupo4_v24 as v24  # noqa: E402
import apendice_b_v31 as v31  # noqa: E402
import apendice_b_v32 as v32  # noqa: E402
import marcar_grupo_v21 as m  # noqa: E402

DOC_DIR = v24.DOC_DIR
BASE = DOC_DIR / "RELATÓRIO FINAL LOP - GRUPO-9.docx"
MARCADO = DOC_DIR / "RELATÓRIO FINAL LOP_v37.docx"
LIMPO = DOC_DIR / "RELATÓRIO FINAL LOP_v37_limpo.docx"
W_P, W_TBL, W_R, W_T = v24.W_P, v24.W_TBL, v24.W_R, v24.W_T
texto = v24.texto
v31.AUTOR, v31.DATA = "Atualização v37", "2026-11-20T12:00:00Z"

# (início da legenda, seção de dados de apendice_b_v32.dados(), trocas na legenda)
TABELAS = [
    ("Tabela 5.2.2 – Desempenho do modelo black-box nos ensaios novos", 3,
     [("RMSE, erro absoluto médio (MAE) e erro máximo nos seis instantes de amostragem",
       "RMSE, erro absoluto médio (MAE), erro máximo e coeficiente de determinação nos seis instantes de amostragem")]),
    ("Tabela 5.4.2 – Ensaios novos: condições, limite estequiométrico, conversão de zinco medida e prevista pelo modelo "
     "híbrido serial", 5,
     [("Ensaios novos: condições, limite estequiométrico, conversão de zinco medida e prevista pelo modelo híbrido "
       "serial em 15 min e erros da previsão nos seis instantes de amostragem",
       "Desempenho do modelo híbrido serial nos ensaios novos: RMSE, erro absoluto médio (MAE), erro máximo e "
       "coeficiente de determinação nos seis instantes de amostragem")]),
]


def celulas(tr):
    return tr.findall(qn("w:tc"))


def acrescentar_coluna(ed, tb, cabecalho: str, valores: dict) -> None:
    """Nova coluna no fim: cópia da última célula de cada linha, com o texto trocado; a largura sai das outras."""
    grid = tb.find(qn("w:tblGrid"))
    cols = grid.findall(qn("w:gridCol"))
    larg = [float(c.get(qn("w:w"))) for c in cols]
    total = sum(larg)
    # a tabela é estreita: a coluna nova alarga a tabela (até ~16 cm) em vez de apertar as outras
    alvo = max(total + total / len(larg), min(9000.0, total * 1.45))
    fator = (alvo - 1300.0) / total
    nova = 1300.0
    tblw = tb.find(qn("w:tblPr")).find(qn("w:tblW"))
    if tblw is not None and tblw.get(qn("w:type")) == "dxa":
        tblw.set(qn("w:w"), str(round(alvo)))
    for c, w in zip(cols, larg):
        c.set(qn("w:w"), str(round(w * fator)))
    novo_col = copy.deepcopy(cols[-1])
    novo_col.set(qn("w:w"), str(round(nova)))
    cols[-1].addnext(novo_col)
    for chg in grid.iter(qn("w:tblGridChange")):
        chg.getparent().remove(chg)
    for i, tr in enumerate(tb.findall(qn("w:tr"))):
        tcs = celulas(tr)
        for tc in tcs:
            w = tc.find(qn("w:tcPr")).find(qn("w:tcW")) if tc.find(qn("w:tcPr")) is not None else None
            if w is not None and w.get(qn("w:type")) == "dxa":
                w.set(qn("w:w"), str(round(float(w.get(qn("w:w"))) * fator)))
        ult = tcs[-1]
        tc = copy.deepcopy(ult)
        v31.limpar_copia(tc, sem_comentarios=True)
        w = tc.find(qn("w:tcPr")).find(qn("w:tcW")) if tc.find(qn("w:tcPr")) is not None else None
        if w is not None and w.get(qn("w:type")) == "dxa":
            w.set(qn("w:w"), str(round(nova)))
        p = tc.find(W_P)
        runs = [r for r in p if r.tag == W_R and texto(r)]
        modelo = runs[0]
        for r in [r for r in p if r.tag in (W_R, v31.W_INS, v31.W_DEL)]:
            p.remove(r)
        chave = texto(tcs[0]).strip()
        txt = cabecalho if i == 0 else valores[chave]
        r = v31.Editor._run_novo(modelo, txt)
        p.append(r)
        ult.addnext(tc)
        if ed.marcado:
            ed._envolver(r, v31.W_INS)
    ed.log.append(f"   + coluna {cabecalho}: {valores}")


def gerar(marcado: bool):
    log: list[str] = []
    ed = v31.Editor(marcado, log)
    ed.rid = 970000
    doc = m.abrir(BASE)
    body = doc.element.body
    m.desembrulhar(body)
    m.garantir_rpr(body)
    log.append(f"(marcas de comentário repetidas retiradas: {v31.tirar_marcas_repetidas(body)})")
    comentarios = v24.ids_de_comentario(body)
    G = [el for el in body if el.tag in (W_P, W_TBL)]
    D = v32.dados()
    for inicio, k, trocas in TABELAS:
        hits = [el for el in G if texto(el).strip().startswith(inicio)]
        assert len(hits) == 1, (inicio, len(hits))
        leg = hits[0]
        tb = leg.getnext()
        assert tb.tag == W_TBL
        met = {L["ensaio"]: L for L in v32.metricas(D[k])}
        # a tabela do documento tem os mesmos RMSE, MAE e erro máximo dos CSV
        for tr in tb.findall(qn("w:tr"))[1:]:
            v = [texto(c).strip() for c in celulas(tr)]
            L = met[v[0]]
            assert v[3:6] == [v32.num(L["RMSE"]), v32.num(L["MAE"]), v32.num(L["Emax"])], (v, L)
        log.append(f"== {inicio[:40]}")
        for a, b in trocas:
            ed.trocar(leg, a, b)
        acrescentar_coluna(ed, tb, "R²", {e: v32.num(L["R2"]) for e, L in met.items()})
    if not marcado:
        assert v24.ids_de_comentario(body) == comentarios, "marca de comentário perdida"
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
