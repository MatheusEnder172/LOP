"""Figura A.12 da v43: igual à fig_b8 de `gerar_figuras_apendices_v28.py`, mas o painel (b) segue a Seção 4.1.4.

O painel (a) é o critério da validação cruzada (91 pontos fora da dobra, t > 0, Equação 4.XX.22) e não muda.
O painel (b) passa a incluir o instante inicial (t = 10⁻⁶ min, X = 0): 104 pontos no treino e 24 no teste cego,
com os valores de `figuras_v39/dados/metricas_conjuntos.csv` (os mesmos da Tabela A.12 da v41).
Saída: Documento/figuras_v43/fig_A12_evolucao_do_erro.png (e .pdf).
Uso: python figura_a12_v43.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_figuras_apendices_v28 as g  # noqa: E402

pg = g.pg
SAIDA = g.DOC_DIR / "figuras_v43"
CONJ = g.DOC_DIR / "figuras_v39" / "dados" / "metricas_conjuntos.csv"


def main() -> None:
    SAIDA.mkdir(exist_ok=True)
    fin = pd.read_csv(g.SUB / "fase_b2" / "tabela_fase_b2_finalistas.csv").set_index("config")
    conj = pd.read_csv(CONJ).set_index(["modelo", "conjunto"])
    assert int(conj.loc[("hib", "Treino"), "n"]) == 104 and int(conj.loc[("hib", "Teste cego"), "n"]) == 24
    fig, gs = pg.nova_figura(altura_cm=7.8, nlin=1, ncol=2, width_ratios=[1.25, 1], wspace=0.3, bottom=1.9 / 7.8)
    a, b = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
    etapas = [("Configuração\nde referência", "v1 (MLP-B, parada interna)", g.REF),
              ("Escolhida do\nprimeiro estágio", "Fase B (Tentativa 211)", g.EST1),
              ("Escolhida do\nsegundo estágio", "B2 – tentativa 511", g.FINAL)]
    for i, (rot, chave, est) in enumerate(etapas):
        m, d = fin.loc[chave, "RMSE_X_media"], fin.loc[chave, "RMSE_X_dp"]
        a.bar(i, m, 0.6, yerr=d, capsize=3, facecolor=est.cor, hatch=est.hachura, edgecolor="black", lw=0.6,
              error_kw={"lw": 0.8}, zorder=3)
        a.text(i, m + d + 0.004, f"{pg.num(m, 4)}\n± {pg.num(d, 4)}", ha="center", va="bottom", fontsize=8.2)
    a.axhline(g.TETO_RMSE, color=g.TETO.cor, ls=g.TETO.ls, lw=g.TETO.lw)
    a.set_xticks(range(3), [e[0] for e in etapas], fontsize=7.8)
    a.set_ylabel(g.ROT_RMSE_CV)
    a.set_ylim(0, 0.30)
    a.grid(axis="x", visible=False)
    modelos = [("White-box", "novo", pg.MODELOS["novo"]), ("Configuração\nde referência", "v1", g.REF),
               ("Modelo final\n(comitê)", "hib", g.FINAL)]
    for i, (rot, chave, est) in enumerate(modelos):
        tr, te = conj.loc[(chave, "Treino"), "RMSE"], conj.loc[(chave, "Teste cego"), "RMSE"]
        b.bar(i - 0.19, tr, 0.36, facecolor="white", edgecolor=est.cor, hatch="///", lw=1.0, zorder=3)
        b.bar(i + 0.19, te, 0.36, facecolor=est.cor, edgecolor="black", lw=0.6, zorder=3)
        for dx, v in ((-0.19, tr), (0.19, te)):
            b.text(i + dx, v + 0.0012, pg.num(v, 3), ha="center", va="bottom", fontsize=8)
    b.set_xticks(range(3), [m[0] for m in modelos], fontsize=7.8)
    b.set_ylabel(g.ROT_RMSE)
    b.set_ylim(0, 0.09)
    b.grid(axis="x", visible=False)
    pg.rotular_paineis([a, b])
    fig.legend(handles=[Line2D([], [], color="black", ls=g.TETO.ls, lw=1.0, label=g.TETO.nome),
                        Patch(facecolor="white", hatch="///", edgecolor="black", label="Treino (104 pontos)"),
                        Patch(facecolor="#BBBBBB", edgecolor="black", label="Teste cego (24 pontos)")],
               loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.54, 0.995))
    for p in pg.salvar(fig, SAIDA / "fig_A12_evolucao_do_erro"):
        print("gravado:", p)


if __name__ == "__main__":
    main()
