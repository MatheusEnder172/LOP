"""Teste de sensibilidade em η: conversão prevista em t = 15 min para η = 0; 0,1; ...; 5,0.

Uma figura por modelagem (white-box com α = 0, black-box = comitê de 10 MLPs puras, híbrido serial = comitê
MLP v2 + balanço populacional), cada uma com quatro curvas, uma por nível de C_A0 do planejamento
(0,1; 0,5; 1,0; 1,5 mol/L). Também aparecem a faixa de η do treino (0,5 a 3,1), o limite min(1, η) e as
medições dos 16 ensaios em t = 15 min.

η = 0 (sem ácido): o white-box e o serial não aceitam η <= 0 como entrada; nesse ponto vale X = 0, que é o
limite min(1, η) que os dois impõem. O black-box é avaliado em η = 0 como está, sem nenhuma correção.

Uso: python sensibilidade_eta.py [--t 0.5] [--sobreposta | --ca0]   (padrão t = 15 min)
Saída: Documento/figuras_sensibilidade_eta/ (figuras com sufixo _t<t>min quando t != 15; CSV sensibilidade_*_<t>min.csv)
"""

from __future__ import annotations

import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
DOC_DIR = Path(__file__).resolve().parents[1]
BASE = DOC_DIR.parent
COD = BASE / "Código"
for p in (DOC_DIR / "padrao_graficos", COD, COD / "etapas/etapa_3_2/subetapa_3_2_6_mlp_otimizacao",
          COD / "etapas/etapa_3_2/subetapa_3_2_7_mlp_puro_xzn"):
    sys.path.insert(0, str(p))

import padrao_graficos_lop as pg  # noqa: E402
import mlp_puro_xzn as mp  # noqa: E402
from src.physics.pbm_batch import BatchPBMSolver  # noqa: E402
from src.hybrid.serial_hybrid import SerialHybridModel  # noqa: E402

SAIDA = DOC_DIR / "figuras_sensibilidade_eta"
T_FINAL = float(sys.argv[sys.argv.index("--t") + 1]) if "--t" in sys.argv else 15.0   # instante avaliado (min)
T_TXT = f"{T_FINAL:g}".replace(".", ",")            # "15" ou "0,5", para rótulos e nomes de arquivo
SUF = "" if T_FINAL == 15.0 else f"_t{T_TXT}min"   # figuras de 15 min mantêm o nome original
ETAS = np.round(np.arange(0.0, 5.0 + 1e-9, 0.1), 1)
CA0S = (0.1, 0.5, 1.0, 1.5)
ETA_TREINO = (0.5, 3.1)
# curvas de C_A0 dentro de cada figura: mesma cor do modelo, distinguidas por linha, marcador e tom
LINHAS = ((0, (1, 1.2)), (0, (4, 1.5)), (0, (7, 1.5, 1.5, 1.5)), "-")
MARCADORES = ("v", "s", "D", "o")
TONS = (0.45, 0.65, 0.82, 1.0)


def calcular() -> pd.DataFrame:
    wb, sh = BatchPBMSolver(), SerialHybridModel(model_type="mlp_v2")
    membros, conf = mp.carregar_comite()
    t = np.array([0.0, T_FINAL])
    linhas = []
    for ca0 in CA0S:
        bb = mp.prever_comite(membros, conf, pd.DataFrame({"CA0_mol_L": ca0, "razao_molar_eta": ETAS, "t_min": T_FINAL}))
        for i, eta in enumerate(ETAS):
            if eta <= 0:
                x_wb = x_sh = 0.0
            else:
                x_wb = float(wb.simulate(ca0=ca0, eta=eta, t_eval=t, alpha=0.0)["XZn"][-1])
                x_sh = float(sh.simulate(ca0=ca0, eta=eta, t_eval=t)["XZn"][-1])
            linhas.append({"CA0_mol_L": ca0, "eta": eta, "XZn_whitebox": x_wb, "XZn_blackbox": bb[:, i].mean(),
                           "XZn_blackbox_min": bb[:, i].min(), "XZn_blackbox_max": bb[:, i].max(),
                           "XZn_serial": x_sh, "limite_min_1_eta": min(1.0, eta)})
    return pd.DataFrame(linhas)


def medicoes_15min() -> pd.DataFrame:
    meta = pd.read_csv(BASE / "Base de dados/raw/bancada_batelada_A1_1.csv")
    serie = pd.read_csv(BASE / "Base de dados/raw/cinetica_batelada_A1_4.csv")
    s = serie[np.isclose(serie["t_min"], T_FINAL)][["ensaio", "XZn"]]
    return meta[["ensaio", "CA0_mol_L", "razao_molar_eta"]].merge(s, on="ensaio")


def _tom(cor: str, f: float) -> tuple:
    import matplotlib.colors as mc
    r, g, b = mc.to_rgb(cor)
    return (1 - f * (1 - r), 1 - f * (1 - g), 1 - f * (1 - b))


def figura(d: pd.DataFrame, med: pd.DataFrame, chave: str, coluna: str, nome: str) -> None:
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    e = pg.estilo_de(chave)
    fig, gs = pg.nova_figura(9.5, n_linhas_legenda=2)
    ax = fig.add_subplot(gs[0, 0])
    ax.axvspan(*ETA_TREINO, color="#000000", alpha=0.06, lw=0, zorder=0)
    ax.plot(ETAS, np.minimum(1.0, ETAS), color=pg.COR_REFERENCIA, lw=pg.LW_REFERENCIA, ls=pg.LS_REFERENCIA, zorder=1)
    itens = []
    for k, ca0 in enumerate(CA0S):
        cor = _tom(e.cor, TONS[k])
        s = d[d["CA0_mol_L"] == ca0]
        ax.plot(s["eta"], s[coluna], color=cor, ls=LINHAS[k], lw=1.7, marker=MARCADORES[k], ms=3.2, markevery=5, zorder=3)
        m = med[np.isclose(med["CA0_mol_L"], ca0)]
        ax.scatter(m["razao_molar_eta"], m["XZn"], marker=MARCADORES[k], s=30, facecolors="white", edgecolors="black",
                   linewidths=0.9, zorder=5)
        itens.append(Line2D([], [], color=cor, ls=LINHAS[k], lw=1.7, marker=MARCADORES[k], ms=4,
                            label=f"$C_{{\\mathrm{{A0}}}}$ = {pg.num(ca0, 1)} mol/L"))
    itens += [Line2D([], [], color="black", ls="none", marker="o", mfc="white", ms=5, label="Experimental (16 ensaios)"),
              Line2D([], [], color=pg.COR_REFERENCIA, ls=pg.LS_REFERENCIA, lw=pg.LW_REFERENCIA, label="min(1, η)"),
              Patch(facecolor="#000000", alpha=0.06, label="Faixa de η do treino")]
    fig.legend(handles=itens, loc="upper center", ncol=4, bbox_to_anchor=(0.5, 0.995), frameon=False)
    ax.set_xlim(0, 5)
    ax.set_xticks(np.arange(0, 5.01, 0.5))
    lo = min(0.0, d[coluna].min() - 0.03)
    hi = max(1.05, d[coluna].max() + 0.03)
    ax.set_ylim(lo, hi)
    ax.xaxis.set_major_formatter(pg.FormatadorVirgula())
    ax.yaxis.set_major_formatter(pg.FormatadorVirgula())
    ax.set_xlabel(pg.ROTULOS["eta"])
    ax.set_ylabel(rf"$X_{{\mathrm{{Zn}}}}$ em $t$ = {T_TXT} min (–)")
    ax.set_title(nome, fontsize=plt_fonte())
    SAIDA.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(SAIDA / f"sensibilidade_eta_{chave}{SUF}.{ext}", dpi=pg.DPI)
    import matplotlib.pyplot as plt
    plt.close(fig)


def figura_sobreposta(d: pd.DataFrame, med: pd.DataFrame) -> None:
    """2x2, um painel por C_A0, com as três modelagens sobrepostas (cores e linhas do padrão do relatório)."""
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch
    modelos = (("novo", "XZn_whitebox"), ("puro", "XZn_blackbox"), ("hib", "XZn_serial"))
    fig, gs = pg.nova_figura(13.5, nlin=2, ncol=2, n_linhas_legenda=2)
    eixos = []
    for k, ca0 in enumerate(CA0S):
        ax = fig.add_subplot(gs[k // 2, k % 2])
        eixos.append(ax)
        ax.axvspan(*ETA_TREINO, color="#000000", alpha=0.06, lw=0, zorder=0)
        ax.plot(ETAS, np.minimum(1.0, ETAS), color=pg.COR_REFERENCIA, lw=pg.LW_REFERENCIA, ls=pg.LS_REFERENCIA, zorder=1)
        s = d[d["CA0_mol_L"] == ca0]
        for chave, col in modelos:
            pg.linha_modelo(ax, s["eta"], s[col], chave)
        m = med[np.isclose(med["CA0_mol_L"], ca0)]
        pg.pontos_exp(ax, m["razao_molar_eta"], m["XZn"])
        ax.set_xlim(0, 5)
        ax.set_xticks(np.arange(0, 5.01, 1.0))
        ax.set_ylim(0, 1.08)
        ax.xaxis.set_major_formatter(pg.FormatadorVirgula())
        ax.yaxis.set_major_formatter(pg.FormatadorVirgula())
        ax.set_title(f"$C_{{\\mathrm{{A0}}}}$ = {pg.num(ca0, 1)} mol/L")
        if k >= 2:
            ax.set_xlabel(pg.ROTULOS["eta"])
        if k % 2 == 0:
            ax.set_ylabel(rf"$X_{{\mathrm{{Zn}}}}$ em $t$ = {T_TXT} min (–)")
    pg.rotular_paineis(eixos, x=0.88, y=0.16)
    from matplotlib.lines import Line2D
    itens = [Line2D([], [], color=pg.estilo_de(c).cor, ls=pg.estilo_de(c).ls, lw=pg.estilo_de(c).lw, label=n)
             for c, n in (("novo", "White-box"), ("puro", "Black-box"), ("hib", "Híbrido serial"))]
    itens += [Line2D([], [], color="black", ls="none", marker="o", mfc="white", ms=5, label="Experimental"),
              Line2D([], [], color=pg.COR_REFERENCIA, ls=pg.LS_REFERENCIA, lw=pg.LW_REFERENCIA, label="min(1, η)"),
              Patch(facecolor="#000000", alpha=0.06, label="Faixa de η do treino")]
    fig.legend(handles=itens, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 0.995), frameon=False, columnspacing=1.2,
               handlelength=2.2)
    for ext in ("png", "pdf"):
        fig.savefig(SAIDA / f"sensibilidade_eta_sobreposta_2x2{SUF}.{ext}", dpi=pg.DPI)
    plt.close(fig)


def figura_sobreposta_unica(d: pd.DataFrame, med: pd.DataFrame) -> None:
    """Painel único, igual aos gráficos separados: as três modelagens (cor do padrão) x quatro C_A0 (linha e marcador)."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    modelos = (("novo", "XZn_whitebox", "White-box"), ("puro", "XZn_blackbox", "Black-box"),
               ("hib", "XZn_serial", "Híbrido serial"))
    fig, gs = pg.nova_figura(10.5, n_linhas_legenda=2)
    ax = fig.add_subplot(gs[0, 0])
    ax.axvspan(*ETA_TREINO, color="#000000", alpha=0.06, lw=0, zorder=0)
    ax.plot(ETAS, np.minimum(1.0, ETAS), color=pg.COR_REFERENCIA, lw=pg.LW_REFERENCIA, ls=pg.LS_REFERENCIA, zorder=1)
    for j, (chave, col, _) in enumerate(modelos):
        cor = pg.estilo_de(chave).cor
        for k, ca0 in enumerate(CA0S):
            s = d[d["CA0_mol_L"] == ca0]
            ax.plot(s["eta"], s[col], color=cor, ls=LINHAS[k], lw=1.5, marker=MARCADORES[k], ms=3.2,
                    markevery=(3 * j + 2, 10), alpha=0.9, zorder=3 + j)
    for k, ca0 in enumerate(CA0S):
        m = med[np.isclose(med["CA0_mol_L"], ca0)]
        ax.scatter(m["razao_molar_eta"], m["XZn"], marker=MARCADORES[k], s=30, facecolors="white", edgecolors="black",
                   linewidths=0.9, zorder=8)
    itens = [Line2D([], [], color=pg.estilo_de(c).cor, ls="-", lw=2.2, label=n) for c, _, n in modelos]
    itens += [Line2D([], [], color="black", ls=LINHAS[k], lw=1.5, marker=MARCADORES[k], ms=4,
                     label=f"$C_{{\\mathrm{{A0}}}}$ = {pg.num(ca0, 1)} mol/L") for k, ca0 in enumerate(CA0S)]
    itens += [Line2D([], [], color="black", ls="none", marker="o", mfc="white", ms=5, label="Experimental (16 ensaios)"),
              Line2D([], [], color=pg.COR_REFERENCIA, ls=pg.LS_REFERENCIA, lw=pg.LW_REFERENCIA, label="min(1, η)"),
              Patch(facecolor="#000000", alpha=0.06, label="Faixa de η do treino")]
    fig.legend(handles=itens, loc="upper center", ncol=4, bbox_to_anchor=(0.5, 0.995), frameon=False, columnspacing=1.2)
    ax.set_xlim(0, 5)
    ax.set_xticks(np.arange(0, 5.01, 0.5))
    ax.set_ylim(min(0.0, d[[c for _, c, _ in modelos]].min().min() - 0.03), 1.05)
    ax.xaxis.set_major_formatter(pg.FormatadorVirgula())
    ax.yaxis.set_major_formatter(pg.FormatadorVirgula())
    ax.set_xlabel(pg.ROTULOS["eta"])
    ax.set_ylabel(rf"$X_{{\mathrm{{Zn}}}}$ em $t$ = {T_TXT} min (–)")
    for ext in ("png", "pdf"):
        fig.savefig(SAIDA / f"sensibilidade_eta_sobreposta{SUF}.{ext}", dpi=pg.DPI)
    plt.close(fig)


# ----------------------------------------------------------------------------------------------
# Varredura em C_A0 (η fixo nos quatro níveis do planejamento)
# ----------------------------------------------------------------------------------------------
CA0S_VARR = np.unique(np.round(np.concatenate([np.arange(0.0, 0.1, 0.01), np.arange(0.1, 3.0 + 1e-9, 0.1)]), 2))  # malha fina perto de 0
ETAS_NIVEIS = (0.5, 1.0, 1.5, 3.1)
CA0_TREINO = (0.1, 1.5)


def calcular_ca0() -> pd.DataFrame:
    """X(15 min) para C_A0 = 0; 0,1; ...; 3,0 mol/L. C_A0 = 0 (sem ácido): X = 0 no white-box e no serial."""
    wb, sh = BatchPBMSolver(), SerialHybridModel(model_type="mlp_v2")
    membros, conf = mp.carregar_comite()
    t = np.array([0.0, T_FINAL])
    linhas = []
    for eta in ETAS_NIVEIS:
        bb = mp.prever_comite(membros, conf, pd.DataFrame({"CA0_mol_L": CA0S_VARR, "razao_molar_eta": eta, "t_min": T_FINAL}))
        for i, ca0 in enumerate(CA0S_VARR):
            if ca0 <= 0:
                x_wb = x_sh = 0.0
            else:
                x_wb = float(wb.simulate(ca0=ca0, eta=eta, t_eval=t, alpha=0.0)["XZn"][-1])
                x_sh = float(sh.simulate(ca0=ca0, eta=eta, t_eval=t)["XZn"][-1])
            linhas.append({"eta": eta, "CA0_mol_L": ca0, "XZn_whitebox": x_wb, "XZn_blackbox": bb[:, i].mean(),
                           "XZn_blackbox_min": bb[:, i].min(), "XZn_blackbox_max": bb[:, i].max(),
                           "XZn_serial": x_sh, "limite_min_1_eta": min(1.0, eta)})
    return pd.DataFrame(linhas)


def figura_ca0_sobreposta(d: pd.DataFrame, med: pd.DataFrame) -> None:
    """Painel único: as três modelagens (cor) x quatro níveis de η (linha e marcador), C_A0 no eixo x."""
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    modelos = (("novo", "XZn_whitebox", "White-box"), ("puro", "XZn_blackbox", "Black-box"),
               ("hib", "XZn_serial", "Híbrido serial"))
    fig, gs = pg.nova_figura(10.5, n_linhas_legenda=2)
    ax = fig.add_subplot(gs[0, 0])
    ax.axvspan(*CA0_TREINO, color="#000000", alpha=0.06, lw=0, zorder=0)
    for eta in ETAS_NIVEIS:
        if eta < 1:
            ax.axhline(eta, color=pg.COR_REFERENCIA, lw=pg.LW_REFERENCIA, ls=pg.LS_REFERENCIA, zorder=1)
    ax.axhline(1.0, color=pg.COR_REFERENCIA, lw=pg.LW_REFERENCIA, ls=pg.LS_REFERENCIA, zorder=1)
    for j, (chave, col, _) in enumerate(modelos):
        cor = pg.estilo_de(chave).cor
        for k, eta in enumerate(ETAS_NIVEIS):
            s = d[np.isclose(d["eta"], eta)]
            c10 = np.round(s["CA0_mol_L"].to_numpy() * 10, 6)
            marcas = [i for i, v in enumerate(c10) if v >= 1 and v == int(v) and int(v) % 6 == 2 * j + 1]
            ax.plot(s["CA0_mol_L"], s[col], color=cor, ls=LINHAS[k], lw=1.5, marker=MARCADORES[k], ms=3.2,
                    markevery=marcas, alpha=0.9, zorder=3 + j)
    for k, eta in enumerate(ETAS_NIVEIS):
        m = med[np.isclose(med["razao_molar_eta"], eta)]
        ax.scatter(m["CA0_mol_L"], m["XZn"], marker=MARCADORES[k], s=30, facecolors="white", edgecolors="black",
                   linewidths=0.9, zorder=8)
    itens = [Line2D([], [], color=pg.estilo_de(c).cor, ls="-", lw=2.2, label=n) for c, _, n in modelos]
    itens += [Line2D([], [], color="black", ls=LINHAS[k], lw=1.5, marker=MARCADORES[k], ms=4, label=f"η = {pg.num(eta, 1)}")
              for k, eta in enumerate(ETAS_NIVEIS)]
    itens += [Line2D([], [], color="black", ls="none", marker="o", mfc="white", ms=5, label="Experimental (16 ensaios)"),
              Line2D([], [], color=pg.COR_REFERENCIA, ls=pg.LS_REFERENCIA, lw=pg.LW_REFERENCIA, label="min(1, η)"),
              Patch(facecolor="#000000", alpha=0.06, label="Faixa de $C_{\\mathrm{A0}}$ do treino")]
    fig.legend(handles=itens, loc="upper center", ncol=4, bbox_to_anchor=(0.5, 0.995), frameon=False, columnspacing=1.2)
    ax.set_xlim(0, CA0S_VARR[-1])
    ax.set_xticks(np.arange(0, CA0S_VARR[-1] + 0.01, 0.5))
    ax.set_ylim(min(0.0, d[[c for _, c, _ in modelos]].min().min() - 0.03), 1.05)
    ax.xaxis.set_major_formatter(pg.FormatadorVirgula())
    ax.yaxis.set_major_formatter(pg.FormatadorVirgula())
    ax.set_xlabel(pg.ROTULOS["CA0"])
    ax.set_ylabel(rf"$X_{{\mathrm{{Zn}}}}$ em $t$ = {T_TXT} min (–)")
    for ext in ("png", "pdf"):
        fig.savefig(SAIDA / f"sensibilidade_ca0_sobreposta{SUF}.{ext}", dpi=pg.DPI)
    plt.close(fig)


def plt_fonte() -> float:
    import matplotlib
    return matplotlib.rcParams["axes.labelsize"]


def main() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)
    med = medicoes_15min()
    if "--ca0" in sys.argv:   # só a varredura em C_A0
        dc = calcular_ca0()
        dc.to_csv(SAIDA / f"sensibilidade_ca0_{T_TXT}min.csv", index=False)
        figura_ca0_sobreposta(dc, med)
        print(dc.pivot(index="CA0_mol_L", columns="eta", values=["XZn_whitebox", "XZn_blackbox", "XZn_serial"])
              .round(3).to_string())
        return
    if "--sobreposta" in sys.argv:   # só a figura sobreposta, a partir do CSV já calculado
        d = pd.read_csv(SAIDA / f"sensibilidade_eta_{T_TXT}min.csv")
        figura_sobreposta_unica(d, med)
        figura_sobreposta(d, med)
        return
    d = calcular()
    d.to_csv(SAIDA / f"sensibilidade_eta_{T_TXT}min.csv", index=False)
    figura_sobreposta_unica(d, med)
    figura_sobreposta(d, med)
    for chave, col, nome in (("novo", "XZn_whitebox", "White-box"), ("puro", "XZn_blackbox", "Black-box"),
                             ("hib", "XZn_serial", "Híbrido serial")):
        figura(d, med, chave, col, nome)
    print(d.pivot(index="eta", columns="CA0_mol_L", values=["XZn_whitebox", "XZn_blackbox", "XZn_serial"])
          .iloc[::5].round(3).to_string())


if __name__ == "__main__":
    main()
