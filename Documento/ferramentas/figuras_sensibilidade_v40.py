"""Gráficos de sensibilidade ao η do híbrido serial (15 min e 0,5 min), versão alternativa para a v40.

Pedido de 26/11/2026: os gráficos de `sensibilidade_eta.py` (sensibilidade_eta_hib*.png) têm o título "Híbrido serial"
dentro da imagem e um único círculo na legenda para as medições, embora cada C_A0 use um símbolo próprio. Esta
versão (i) não tem título dentro da imagem e (ii) liga, na legenda, cada C_A0 à sua curva e ao seu símbolo de medição
(símbolo cheio na curva do modelo, vazio na medição). Os dados são os mesmos: lidos dos CSV gravados por
`sensibilidade_eta.py`, nada é recalculado.

Saída: Documento/figuras_v40/sensibilidade_eta_serial_15min.png e ..._0,5min.png (+ PDF)
Uso:   python figuras_sensibilidade_v40.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.legend_handler import HandlerTuple  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

DOC_DIR = Path(__file__).resolve().parents[1]
BASE = DOC_DIR.parent
sys.path.insert(0, str(DOC_DIR / "padrao_graficos"))
import padrao_graficos_lop as pg  # noqa: E402

ENTRADA = DOC_DIR / "figuras_sensibilidade_eta"
SAIDA = DOC_DIR / "figuras_v40"
CA0S = (0.1, 0.5, 1.0, 1.5)
ETA_TREINO = (0.5, 3.1)
LINHAS = ((0, (1, 1.2)), (0, (4, 1.5)), (0, (7, 1.5, 1.5, 1.5)), "-")   # as mesmas de sensibilidade_eta.py
MARCADORES = ("v", "s", "D", "o")
TONS = (0.45, 0.65, 0.82, 1.0)


def tom(cor: str, f: float) -> tuple:
    r, g, b = mc.to_rgb(cor)
    return (1 - f * (1 - r), 1 - f * (1 - g), 1 - f * (1 - b))


def medicoes(t: float) -> pd.DataFrame:
    meta = pd.read_csv(BASE / "Base de dados/raw/bancada_batelada_A1_1.csv")
    serie = pd.read_csv(BASE / "Base de dados/raw/cinetica_batelada_A1_4.csv")
    s = serie[np.isclose(serie["t_min"], t)][["ensaio", "XZn"]]
    return meta[["ensaio", "CA0_mol_L", "razao_molar_eta"]].merge(s, on="ensaio")


def figura(t: float, t_txt: str) -> list[Path]:
    d = pd.read_csv(ENTRADA / f"sensibilidade_eta_{t_txt}min.csv")
    med = medicoes(t)
    assert len(med) == 16
    cor_modelo = pg.estilo_de("hib").cor
    fig, gs = pg.nova_figura(9.0, n_linhas_legenda=2, top=1 - 1.45 / 9.0)   # sem título: menos espaço no topo
    ax = fig.add_subplot(gs[0, 0])
    ax.axvspan(*ETA_TREINO, color="#000000", alpha=0.06, lw=0, zorder=0)
    etas = np.sort(d["eta"].unique())
    ax.plot(etas, np.minimum(1.0, etas), color=pg.COR_REFERENCIA, lw=pg.LW_REFERENCIA, ls=pg.LS_REFERENCIA, zorder=1)
    itens = []
    for k, ca0 in enumerate(CA0S):
        cor = tom(cor_modelo, TONS[k])
        s = d[np.isclose(d["CA0_mol_L"], ca0)].sort_values("eta")
        ax.plot(s["eta"], s["XZn_serial"], color=cor, ls=LINHAS[k], lw=1.7, marker=MARCADORES[k], ms=3.2, markevery=5,
                zorder=3)
        m = med[np.isclose(med["CA0_mol_L"], ca0)]
        ax.scatter(m["razao_molar_eta"], m["XZn"], marker=MARCADORES[k], s=30, facecolors="white", edgecolors="black",
                   linewidths=0.9, zorder=5, clip_on=False)
        curva = Line2D([], [], color=cor, ls=LINHAS[k], lw=1.7, marker=MARCADORES[k], ms=4)
        medida = Line2D([], [], color="black", ls="none", marker=MARCADORES[k], mfc="white", ms=5)
        itens.append(((curva, medida), f"$C_{{\\mathrm{{A0}}}}$ = {pg.num(ca0, 1)} mol/L"))
    vazios = tuple(Line2D([], [], color="black", ls="none", marker=mk, mfc="white", ms=5) for mk in MARCADORES)
    itens += [(vazios, "Medições (símbolos vazios)"),
              (Line2D([], [], color=pg.COR_REFERENCIA, ls=pg.LS_REFERENCIA, lw=pg.LW_REFERENCIA), "min(1, η)"),
              (Patch(facecolor="#000000", alpha=0.06), "Faixa de η do treino")]
    fig.legend([h for h, _ in itens], [r for _, r in itens], loc="upper center", ncol=4, bbox_to_anchor=(0.5, 0.995),
               frameon=False, columnspacing=1.2, handler_map={tuple: HandlerTuple(ndivide=None, pad=0.3)},
               handlelength=3.2)
    ax.set_xlim(0, 5)
    ax.set_xticks(np.arange(0, 5.01, 0.5))
    ax.set_ylim(min(0.0, d["XZn_serial"].min() - 0.03), 1.05)
    ax.xaxis.set_major_formatter(pg.FormatadorVirgula())
    ax.yaxis.set_major_formatter(pg.FormatadorVirgula())
    ax.set_xlabel(pg.ROTULOS["eta"])
    ax.set_ylabel(rf"$X_{{\mathrm{{Zn}}}}$ em $t$ = {t_txt} min (–)")
    return pg.salvar(fig, SAIDA / f"sensibilidade_eta_serial_{t_txt}min")[:1]


if __name__ == "__main__":
    SAIDA.mkdir(exist_ok=True)
    for t, t_txt in ((15.0, "15"), (0.5, "0,5")):
        for p in figura(t, t_txt):
            print("gravado:", p.relative_to(DOC_DIR))
