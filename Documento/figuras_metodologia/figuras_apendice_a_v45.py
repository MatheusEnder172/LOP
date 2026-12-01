"""Figuras do Apêndice A refeitas com o instante inicial (t = 10⁻⁶ min, X = 0; Seção 4.1.4). Pedido de 28/11/2026.

- A.3: reconstrução do problema inverso nos 16 ensaios, agora com o ponto medido em t = 0 (X = 0).
- A.8: esquema da avaliação de uma configuração, com os 8 instantes por ensaio (104 pontos fora da dobra).
- A.12: (a) validação cruzada e teto, e (b) modelos finais, todos com o instante inicial.

Na validação cruzada a conversão prevista no instante inicial é nula por construção em todas as configurações, então
incluir o ponto multiplica o RMSE de todas por √(91/104): os valores de (a) e o teto são os do protocolo original
(91 pontos, t > 0) multiplicados por esse fator, e a ordem entre as configurações não muda.
Saída: Documento/figuras_v45/ (PNG e PDF).
Uso: python figuras_apendice_a_v45.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_figuras_apendices_v28 as g  # noqa: E402
import gerar_figuras_hibrido_serial as h  # noqa: E402

sys.path.insert(0, str(g.DOC_DIR / "ferramentas"))
import serial_t0_v39 as t0  # noqa: E402

pg, rl = g.pg, g.rl
SAIDA = g.DOC_DIR / "figuras_v45"
CONJ = g.DOC_DIR / "figuras_v39" / "dados" / "metricas_conjuntos.csv"
FATOR = math.sqrt(91 / 104)


def fig_a3() -> None:
    exp = t0.com_ponto_inicial(rl.carregar_experimentos())
    dens = pd.read_csv(g.PROC / "alvos_v_treinamento_denso.csv")
    curvas = {}
    for e in range(1, 17):
        s = dens[dens["ensaio"] == e].sort_values("t_min")
        t = np.r_[0.0, s["t_min"].to_numpy(float)]
        x = np.r_[0.0, s["XZn_reconstruido"].to_numpy(float)]
        t_exp = exp.loc[exp["ensaio"] == e, "t_min"].to_numpy(float)
        curvas[e] = rl.Curva(t, x, np.interp(t_exp, t, x))
    pg.MODELOS["inv"] = pg.Estilo("Reconstruída pelo problema inverso", g.FINAL.cor, "-", "", "", 1.8)
    try:
        print("gravado:", pg.salvar(rl.grafico_4x4(exp, {"inv": curvas}), SAIDA / "fig_A3_reconstrucao")[0])
    finally:
        del pg.MODELOS["inv"]


def fig_a8() -> None:
    """Mesmo desenho de `fig_avaliacao_configuracao` (gerar_figuras_hibrido_serial.py), com 8 instantes e 104 pontos."""
    plt = h.plt
    fig, ax = plt.subplots(figsize=(13.0, 7.4))
    ax.set_xlim(0, 26)
    ax.set_ylim(0, 15)
    ax.axis("off")
    h.box(ax, (0.3, 6.2), 3.6, 2.6, "Configuração\ncandidata\n(hiperparâmetros)", fc=h.LIGHTER, fs=10.5)
    ax.add_patch(FancyBboxPatch((4.7, 0.6), 15.6, 13.6, boxstyle="round,pad=0.02,rounding_size=0.2",
                                fc="#F7F9FC", ec=h.GRAY, lw=1.3, ls="--", zorder=0))
    ax.text(5.0, 13.6, "Para cada semente $s$ (3 na busca; 10 nos finalistas)", fontsize=10.5, color=h.GRAY,
            fontweight="bold")
    ax.add_patch(FancyBboxPatch((5.3, 1.2), 14.4, 11.8, boxstyle="round,pad=0.02,rounding_size=0.2",
                                fc="white", ec=h.BLUE, lw=1.3, ls="--", zorder=0))
    ax.text(5.6, 12.4, "Para cada dobra $k$ = 1, ..., 4", fontsize=10.5, color=h.BLUE, fontweight="bold")
    passos = [
        ("Treino com os ensaios de ajuste da dobra (9 ou 10 ensaios)\n"
         "(com parada antecipada, 2 deles ficam reservados para acompanhamento)", h.LIGHT, h.BLUE),
        ("Previsão de $\\hat{\\nu}(t)$ para os ensaios de validação da dobra", h.LIGHT, h.BLUE),
        ("Acoplamento ao modelo fenomenológico:\n$\\hat{\\nu}\\ \\rightarrow\\ \\delta\\ \\rightarrow\\ \\hat{X}_{Zn}$ "
         "nos 8 instantes (com $t$ = 10$^{-6}$ min)", h.TEAL_LIGHT, h.TEAL),
        ("Armazenamento das previsões fora da dobra", h.LIGHTER, h.NAVY),
    ]
    ys = [9.7, 7.2, 4.3, 1.9]
    hs = [2.0, 1.5, 2.0, 1.3]
    for y, hh, (txt, fc, ec) in zip(ys, hs, passos):
        h.box(ax, (6.0, y), 13.0, hh, txt, fc=fc, ec=ec, fs=10.2)
    for (ya, _), (yc, hc) in zip(zip(ys[:-1], hs[:-1]), zip(ys[1:], hs[1:])):
        h.arrow(ax, (12.5, ya), (12.5, yc + hc), lw=1.3, ms=11)
    h.arrow(ax, (3.9, 7.5), (6.0, 10.7), lw=1.4)
    h.box(ax, (21.0, 6.6), 4.7, 3.0, "RMSE de $X_{Zn}$\nnos 104 pontos\nfora da dobra,\npor semente",
          fc=h.ORANGE_LIGHT, ec=h.ORANGE, fs=10.3)
    h.box(ax, (21.0, 1.6), 4.7, 3.2, "Nota da\nconfiguração:\nmédia entre\nas sementes", fc=h.ORANGE_LIGHT,
          ec=h.ORANGE, fs=10.3, bold=True)
    ax.plot([19.0, 20.4, 20.4], [2.55, 2.55, 8.1], color=h.NAVY, lw=1.4)
    h.arrow(ax, (20.4, 8.1), (21.0, 8.1), lw=1.4)
    h.arrow(ax, (23.35, 6.6), (23.35, 4.8), lw=1.4)
    antigo = h.FIG_DIR
    h.FIG_DIR = SAIDA
    try:
        h.save(fig, "fig_A8_avaliacao_configuracao")
    finally:
        h.FIG_DIR = antigo
    print("gravado:", SAIDA / "fig_A8_avaliacao_configuracao.png")


def fig_a12() -> None:
    fin = pd.read_csv(g.SUB / "fase_b2" / "tabela_fase_b2_finalistas.csv").set_index("config")
    conj = pd.read_csv(CONJ).set_index(["modelo", "conjunto"])
    fig, gs = pg.nova_figura(altura_cm=7.8, nlin=1, ncol=2, width_ratios=[1.25, 1], wspace=0.3, bottom=1.9 / 7.8)
    a, b = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
    etapas = [("Configuração\nde referência", "v1 (MLP-B, parada interna)", g.REF),
              ("Escolhida do\nprimeiro estágio", "Fase B (Tentativa 211)", g.EST1),
              ("Escolhida do\nsegundo estágio", "B2 – tentativa 511", g.FINAL)]
    for i, (rot, chave, est) in enumerate(etapas):
        m, d = fin.loc[chave, "RMSE_X_media"] * FATOR, fin.loc[chave, "RMSE_X_dp"] * FATOR
        a.bar(i, m, 0.6, yerr=d, capsize=3, facecolor=est.cor, hatch=est.hachura, edgecolor="black", lw=0.6,
              error_kw={"lw": 0.8}, zorder=3)
        a.text(i, m + d + 0.004, f"{pg.num(m, 4)}\n± {pg.num(d, 4)}", ha="center", va="bottom", fontsize=8.2)
    a.axhline(g.TETO_RMSE * FATOR, color=g.TETO.cor, ls=g.TETO.ls, lw=g.TETO.lw)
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
    print("gravado:", pg.salvar(fig, SAIDA / "fig_A12_evolucao_do_erro")[0])


if __name__ == "__main__":
    SAIDA.mkdir(exist_ok=True)
    fig_a3()
    fig_a8()
    fig_a12()
