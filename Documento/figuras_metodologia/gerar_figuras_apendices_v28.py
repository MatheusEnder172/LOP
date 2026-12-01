"""Figuras dos Apêndices A e B da v28 no visual dos Resultados (padrão do grupo, `padrao_graficos_lop.py`).

Pedido de 17/11/2026: (i) comentário na Figura A.3 ("arrumar gráfico para ficar com o visual dos resultados,
principalmente a mudança no eixo x e y") e (ii) refazer no mesmo visual as figuras do Apêndice B que ainda estavam
no estilo antigo (B.1 a B.10). Regras do visual: fonte Times, vírgula decimal, números dos eixos x e y em todos os
quadros, traço em t = 0 nas curvas de conversão, nenhum título nem remissão numerada dentro da imagem, e os nomes
do relatório (configuração de referência, primeiro e segundo estágios, modelo final, white-box, ln(t)), sem os
rótulos internos do desenvolvimento (v1, v2, Fase B, B2).

Nada é treinado nem recalculado: tudo sai dos CSV gravados em `Código/outputs/` e na `Base de dados/processed`.
O white-box dos ensaios de teste cego é simulado de novo pelo módulo do grupo (`resultados_lop.curvas_whitebox_novo`),
e a conferência abaixo garante que ele coincide com o gravado na Fase E.

Saída: Documento/figuras_v28/  (PNG 300 DPI + PDF)
Uso:   python gerar_figuras_apendices_v28.py
"""

from __future__ import annotations

import dataclasses
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

DOC_DIR = Path(__file__).resolve().parents[1]
RAIZ = DOC_DIR.parent
sys.path.insert(0, str(DOC_DIR / "padrao_graficos"))
import padrao_graficos_lop as pg  # noqa: E402
import resultados_lop as rl  # noqa: E402

SAIDA = DOC_DIR / "figuras_v28"
OUT = RAIZ / "Código" / "outputs"
SUB = OUT / "etapa_3_2" / "subetapa_3_2_6_mlp_otimizacao"
PROC = RAIZ / "Base de dados" / "processed"

# cores das séries que não são modelos do grupo (desenvolvimento da serial)
REF = pg.Estilo("Configuração de referência", "#6E6E6E", (0, (5, 2)), "s", "xx", 1.6)
EST1 = pg.Estilo("Primeiro estágio", pg.OKABE_ITO["azul_claro"], "-", "o", "..", 1.6)
FINAL = pg.MODELOS["hib"]                      # o modelo final é o híbrido serial: mesma cor dos Resultados
TETO = pg.Estilo("Teto (alvos do problema inverso)", "#000000", (0, (1, 2.2)), "", "///", 1.0)
pg.MODELOS["novo"] = dataclasses.replace(pg.MODELOS["novo"], nome="White-box")
ROT_RMSE_CV = r"RMSE de $X_{\mathrm{Zn}}$ fora da dobra (–)"
ROT_RMSE = r"RMSE de $X_{\mathrm{Zn}}$ (–)"
TETO_RMSE = float(pd.read_csv(SUB / "fase_a" / "tabela_fase_a_resumo.csv").set_index("referencia").loc["teto", "valor"])
ENSAIOS_TESTE = (7, 8, 14)
feitos: list[Path] = []


def salvar(fig, nome: str) -> None:
    feitos.extend(pg.salvar(fig, SAIDA / nome)[:1])


def caixa(ax, dados, cores, largura=0.55, pontos=True, log=False):
    """Boxplot com a cor de cada caixa e os pontos (uma tentativa ou uma semente cada) sobrepostos."""
    bp = ax.boxplot(dados, patch_artist=True, widths=largura, showfliers=False,
                    medianprops={"color": "black", "lw": 1.3}, whiskerprops={"lw": 0.8}, capprops={"lw": 0.8},
                    boxprops={"lw": 0.8})
    for patch, cor in zip(bp["boxes"], cores):
        patch.set(facecolor=cor, alpha=0.45, edgecolor="black")
    if pontos:
        for i, (d, cor) in enumerate(zip(dados, cores), start=1):
            ax.scatter(np.random.default_rng(i).normal(i, 0.06, len(d)), d, s=5 if len(d) > 30 else 11,
                       color=cor, edgecolor="black", linewidths=0.25, alpha=0.75, zorder=3)
    if log:
        ax.set_yscale("log")
    ax.grid(axis="x", visible=False)
    return bp


def rotulo_n(nome, d):
    return f"{nome}\n(n={len(d)})"


# ------------------------------------------------------------------------------------------------ A.3
def fig_a3() -> None:
    """Conversão reconstruída pelo problema inverso nos 16 ensaios, no mesmo quadro 4x4 dos Resultados."""
    exp = rl.carregar_experimentos()
    dens = pd.read_csv(PROC / "alvos_v_treinamento_denso.csv")
    curvas = {}
    for e in range(1, 17):
        s = dens[dens["ensaio"] == e].sort_values("t_min")
        t = np.r_[0.0, s["t_min"].to_numpy(float)]
        x = np.r_[0.0, s["XZn_reconstruido"].to_numpy(float)]
        t_exp = exp.loc[exp["ensaio"] == e, "t_min"].to_numpy(float)
        curvas[e] = rl.Curva(t, x, np.interp(t_exp, t, x))
    pg.MODELOS["inv"] = pg.Estilo("Reconstruída pelo problema inverso", FINAL.cor, "-", "", "", 1.8)
    try:
        salvar(rl.grafico_4x4(exp, {"inv": curvas}), "fig_A3_reconstrucao_problema_inverso")
    finally:
        del pg.MODELOS["inv"]


# ------------------------------------------------------------------------------------------------ B.1
def fig_b1() -> None:
    antigo = pd.read_csv(SUB / "fase_a" / "tabela_fase_a_protocolo_antigo_por_dobra.csv")
    novo = pd.read_csv(SUB / "fase_a" / "tabela_fase_a_protocolo_novo_por_dobra.csv")
    res = pd.read_csv(SUB / "fase_a" / "tabela_fase_a_resumo.csv").set_index("referencia")["valor"]
    fig, gs = pg.nova_figura(altura_cm=8.2, nlin=1, ncol=2, width_ratios=[1.15, 1], wspace=0.3, bottom=2.0 / 8.2,
                             n_linhas_legenda=2)
    a, b = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
    x = np.arange(4)
    nd = novo.groupby("fold")["R2_nu"]
    a.bar(x - 0.2, antigo["R2_nu"], 0.38, facecolor="white", edgecolor="black", hatch="///", lw=0.6, zorder=3)
    a.bar(x + 0.2, nd.mean().values, 0.38, yerr=nd.std().values, capsize=3, facecolor=REF.cor, edgecolor="black",
          lw=0.6, error_kw={"lw": 0.8}, zorder=3)
    a.axhline(0, color="black", lw=0.7)
    a.set_xticks(x, [f"Dobra {f}" for f in antigo["fold"]])
    a.set_ylabel(r"$R^2$ da taxa $\nu$ na validação (–)")
    a.grid(axis="x", visible=False)
    nomes = ["Teto", "No próprio\ntreino", "Validação\ncruzada,\nprotocolo\nantigo", "Validação\ncruzada,\nprotocolo\nnovo"]
    vals = [res["teto"], res["v1_treino"], res["antigo"], res["novo_RMSE_X_media"]]
    errs = [0, 0, 0, res["novo_RMSE_X_dp"]]
    estilos = [("white", "///"), (REF.cor, ""), ("white", "///"), (REF.cor, "")]
    for i, (v, e, (fc, h)) in enumerate(zip(vals, errs, estilos)):
        b.bar(i, v, 0.6, yerr=e or None, capsize=3, facecolor=fc, hatch=h, edgecolor="black", lw=0.6,
              error_kw={"lw": 0.8}, zorder=3)
        b.text(i, v + e + 0.004, pg.num(v, 3), ha="center", va="bottom", fontsize=8.5)
    b.bar(0, vals[0], 0.6, facecolor="white", hatch="...", edgecolor="black", lw=0.6, zorder=3)
    b.set_xticks(range(4), nomes, fontsize=8.5)
    b.set_ylabel(ROT_RMSE)
    b.set_ylim(0, 0.25)
    b.grid(axis="x", visible=False)
    pg.rotular_paineis([a, b])
    fig.legend(handles=[Patch(facecolor="white", hatch="///", edgecolor="black", label="Protocolo antigo (1 semente)"),
                        Patch(facecolor=REF.cor, edgecolor="black", label="Protocolo novo (média ± desvio, 3 sementes)"),
                        Patch(facecolor="white", hatch="...", edgecolor="black", label="Teto (alvos do problema inverso)")],
               loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.54, 0.995))
    salvar(fig, "fig_B1_configuracao_referencia_protocolos")


# ------------------------------------------------------------------------------------------------ B.2 e B.4
def _categoricos(df, paineis, nlin, ncol, cor, altura, nome, larguras=None):
    comp = df[df["state"] == "COMPLETE"]
    fig, gs = pg.nova_figura(altura_cm=altura, nlin=nlin, ncol=ncol, legenda_no_topo=False, wspace=0.42,
                             hspace=0.55, left=1.9 / pg.LARGURA_CM, top=1 - 0.6 / altura, bottom=1.25 / altura,
                             width_ratios=larguras)
    eixos, primeiro = [], None
    for k, (col, rot, fmt, ordem) in enumerate(paineis):
        ax = fig.add_subplot(gs[k // ncol, k % ncol], sharey=primeiro)
        primeiro = primeiro or ax
        cats = ordem if ordem is not None else sorted(comp[col].dropna().unique(), key=lambda v: (str(type(v)), v))
        dados = [comp.loc[comp[col] == c, "value"].to_numpy(float) for c in cats]
        caixa(ax, dados, [cor] * len(dados), log=True)
        muitas = len(cats) > 4   # painel de profundidade: rótulo sem parênteses para caber
        ax.set_xticks(range(1, len(cats) + 1),
                      [f"{fmt(c)}\nn={len(d)}" if muitas else rotulo_n(fmt(c), d) for c, d in zip(cats, dados)],
                      fontsize=6.6 if muitas else 7.0)
        ax.text(0.5, 1.03, rot, transform=ax.transAxes, ha="center", va="bottom", fontsize=9)
        if k % ncol == 0:
            ax.set_ylabel(ROT_RMSE_CV)
        else:
            ax.tick_params(labelleft=True)
        ax.tick_params(axis="y", labelsize=7.5)
        eixos.append(ax)
    for ax in eixos:   # números do eixo y legíveis em escala log, com vírgula
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: pg.num(v, 2) if v < 1 else pg.num(v, 1)))
        ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_yticks([0.03, 0.05, 0.1, 0.2, 0.5])
    salvar(fig, nome)


def fig_b2() -> None:
    df = pd.read_csv(SUB / "fase_b" / "tabela_fase_b_tentativas.csv")
    paineis = [("params_modo_parada", "Estratégia de parada", {"epocas_fixas": "Épocas fixas", "interna": "Antecipada"}.get,
                ["epocas_fixas", "interna"]),
               ("params_activation", "Função de ativação", {"Tanh": "tanh"}.get, ["GELU", "SiLU", "Tanh"]),
               ("params_use_layer_norm", "Normalização de camada", lambda v: "com" if v else "sem", [False, True]),
               ("params_n_camadas", "Camadas ocultas", lambda v: str(int(v)), None)]
    paineis[1] = (paineis[1][0], paineis[1][1], lambda v: "tanh" if v == "Tanh" else v, paineis[1][3])
    _categoricos(df, paineis, 1, 4, EST1.cor, 7.4, "fig_B2_primeiro_estagio_hiperparametros", [1.3, 1.1, 0.9, 1.3])


def fig_b4() -> None:
    df = pd.read_csv(SUB / "fase_b2" / "tabela_fase_b2_tentativas.csv")
    paineis = [("params_n_camadas", "Camadas ocultas", lambda v: str(int(v)), None),
               ("params_activation", "Função de ativação", lambda v: "tanh" if v == "Tanh" else v, ["GELU", "SiLU", "Tanh"]),
               ("params_entrada_log_t", "Entrada temporal", lambda v: "ln($t$)" if v else "$t$", [False, True]),
               ("params_inicializacao", "Inicialização dos pesos", lambda v: "Glorot" if v == "xavier" else "padrão",
                ["padrao", "xavier"]),
               ("params_use_residual", "Conexões residuais", lambda v: "com" if v else "sem", [False, True]),
               ("params_use_layer_norm", "Normalização de camada", lambda v: "com" if v else "sem", [False, True])]
    _categoricos(df, paineis, 2, 3, FINAL.cor, 13.0, "fig_B4_segundo_estagio_hiperparametros", [1.75, 1, 1])


# ------------------------------------------------------------------------------------------------ B.3 e B.5
def _rotulo_cfg(cfg: dict) -> str:
    camadas = ", ".join(str(n) for n in cfg["hidden_dims"])
    ativ = "tanh" if cfg["activation"] == "Tanh" else cfg["activation"]
    return f"[{camadas}]\n{ativ}"


def fig_b3() -> None:
    ps = pd.read_csv(SUB / "fase_b" / "finalistas_por_semente.csv")
    fin = pd.read_csv(SUB / "fase_b" / "tabela_fase_b_finalistas.csv")
    cfgs = {r["config"]: json.loads(r["config_json"]) for _, r in fin.iterrows()}
    ordem = [c for c in fin["config"] if not c.startswith("v1")] + ["v1 (MLP-B, parada interna)"]
    escolhida = fin.loc[fin["escolhida"], "config"].iloc[0]
    rotulos, cores = [], []
    for c in ordem:
        if c.startswith("v1"):
            rotulos.append("Configuração\nde referência")
            cores.append(REF.cor)
        else:
            n = c.split()[-1]
            rotulos.append(f"Tentativa {n}{' (escolhida)' if c == escolhida else ''}\n{_rotulo_cfg(cfgs[c])}")
            cores.append(FINAL.cor if c == escolhida else EST1.cor)
    fig, gs = pg.nova_figura(altura_cm=8.8, bottom=2.4 / 8.8, n_linhas_legenda=2)
    ax = fig.add_subplot(gs[0, 0])
    dados = [ps.loc[ps["config"] == c, "RMSE_X"].to_numpy(float) for c in ordem]
    caixa(ax, dados, cores)
    for i, d in enumerate(dados, start=1):
        ax.text(i, d.max() + 0.004, pg.num(d.mean(), 4), ha="center", va="bottom", fontsize=8.2)
    ax.axhline(TETO_RMSE, color=TETO.cor, ls=TETO.ls, lw=TETO.lw)
    ax.set_xticks(range(1, len(ordem) + 1), rotulos, fontsize=7.8)
    ax.set_ylabel(ROT_RMSE_CV)
    ax.set_ylim(0, 0.26)
    fig.legend(handles=[Patch(facecolor=EST1.cor, alpha=0.45, edgecolor="black", label="Finalistas do primeiro estágio"),
                        Patch(facecolor=FINAL.cor, alpha=0.45, edgecolor="black", label="Escolhida"),
                        Patch(facecolor=REF.cor, alpha=0.45, edgecolor="black", label=REF.nome),
                        Line2D([], [], color="black", ls=TETO.ls, lw=1.0, label=TETO.nome)],
               loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.54, 0.995), columnspacing=1.0)
    salvar(fig, "fig_B3_primeiro_estagio_finalistas")


def fig_b5() -> None:
    ps = pd.read_csv(SUB / "fase_b2" / "finalistas_por_semente.csv")
    fin = pd.read_csv(SUB / "fase_b2" / "tabela_fase_b2_finalistas.csv")
    cfgs = {r["config"]: json.loads(r["config_json"]) for _, r in fin.iterrows()}
    ordem = ["Fase B (Tentativa 211)"] + [c for c in fin["config"] if c.startswith("B2")]
    escolhida = fin.loc[fin["escolhida"], "config"].iloc[0]
    rotulos, cores = [], []
    for c in ordem:
        if c.startswith("Fase B"):
            rotulos.append("Escolhida do\nprimeiro estágio\n(tentativa 211)")
            cores.append(EST1.cor)
        else:
            n = c.split()[-1]
            rotulos.append(f"Tentativa {n}{' (escolhida)' if c == escolhida else ''}\n{_rotulo_cfg(cfgs[c])}")
            cores.append(FINAL.cor)
    lim = 0.065
    fig, gs = pg.nova_figura(altura_cm=8.4, bottom=2.4 / 8.4)
    ax = fig.add_subplot(gs[0, 0])
    dados = [ps.loc[ps["config"] == c, "RMSE_X"].to_numpy(float) for c in ordem]
    bp = caixa(ax, [d[d <= lim] for d in dados], cores)
    for patch, c in zip(bp["boxes"], ordem):
        if c == escolhida:
            patch.set(alpha=0.85)
    for i, d in enumerate(dados, start=1):
        dentro = d[d <= lim]
        ax.text(i, dentro.max() + 0.0012, pg.num(d.mean(), 4), ha="center", va="bottom", fontsize=8.2)
        for v in d[d > lim]:
            ax.annotate(f"1 semente divergiu\n(RMSE de {pg.num(v, 3)})", xy=(i, lim * 0.995), xytext=(i, lim * 0.83),
                        ha="center", fontsize=7.6, arrowprops={"arrowstyle": "->", "lw": 0.8})
    ax.axhline(TETO_RMSE, color=TETO.cor, ls=TETO.ls, lw=TETO.lw)
    ax.set_xticks(range(1, len(ordem) + 1), rotulos, fontsize=7.8)
    ax.set_ylabel(ROT_RMSE_CV)
    ax.set_ylim(0, lim)
    fig.legend(handles=[Patch(facecolor=EST1.cor, alpha=0.45, edgecolor="black", label="Escolhida do primeiro estágio"),
                        Patch(facecolor=FINAL.cor, alpha=0.45, edgecolor="black", label="Finalistas do segundo estágio"),
                        Line2D([], [], color="black", ls=TETO.ls, lw=1.0, label=TETO.nome)],
               loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.54, 0.995))
    salvar(fig, "fig_B5_segundo_estagio_finalistas")


# ------------------------------------------------------------------------------------------------ B.6
def fig_b6() -> None:
    tab = pd.read_csv(SUB / "fase_b2" / "tabela_fase_b2_rmse_por_ensaio.csv").set_index("ensaio")
    fig, gs = pg.nova_figura(altura_cm=7.2, bottom=1.5 / 7.2)
    ax = fig.add_subplot(gs[0, 0])
    x = np.arange(len(tab))
    w = 0.27
    ax.bar(x - w, tab["RMSE_X_teto"], w, facecolor="white", hatch="///", edgecolor="black", lw=0.5, zorder=3)
    ax.bar(x, tab["RMSE_X_fase_b_media"], w, yerr=tab["RMSE_X_fase_b_dp"], capsize=2, facecolor=EST1.cor,
           hatch=EST1.hachura, edgecolor="black", lw=0.5, error_kw={"lw": 0.7}, zorder=3)
    ax.bar(x + w, tab["RMSE_X_fase_b2_media"], w, yerr=tab["RMSE_X_fase_b2_dp"], capsize=2, facecolor=FINAL.cor,
           edgecolor="black", lw=0.5, error_kw={"lw": 0.7}, zorder=3)
    ax.set_xticks(x, [str(e) for e in tab.index])
    ax.set_xlim(-0.6, len(tab) - 0.4)
    ax.grid(axis="x", visible=False)
    ax.set_xlabel("Ensaio de treino (avaliado quando está fora da dobra de ajuste)")
    ax.set_ylabel(ROT_RMSE)
    ax.set_ylim(0, 0.08)
    fig.legend(handles=[Patch(facecolor="white", hatch="///", edgecolor="black", label="Teto (alvos do problema inverso)"),
                        Patch(facecolor=EST1.cor, hatch=EST1.hachura, edgecolor="black", label="Escolhida do primeiro estágio"),
                        Patch(facecolor=FINAL.cor, edgecolor="black", label="Escolhida do segundo estágio")],
               loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.54, 0.995))
    ax.text(0.012, 0.965, "Média ± desvio-padrão de 10 sementes", transform=ax.transAxes, ha="left", va="top", fontsize=8.5)
    salvar(fig, "fig_B6_rmse_por_ensaio_estagios")


# ------------------------------------------------------------------------------------------------ B.7
def fig_b7() -> None:
    cur = pd.read_csv(SUB / "fase_e" / "curvas_fase_e_teste_cego.csv")
    pts = pd.read_csv(SUB / "fase_e" / "predicoes_fase_e_pontos_experimentais.csv")
    exp = rl.carregar_experimentos()
    exp_t = exp[exp["ensaio"].isin(ENSAIOS_TESTE)]
    wb = rl.curvas_whitebox_novo(exp_t)
    for e in ENSAIOS_TESTE:   # o white-box simulado agora é o "fenomenológico puro" gravado na Fase E
        ref = pts.loc[pts["ensaio"] == e, "XZn_FPM"].to_numpy(float)
        assert np.abs(wb[e].x_pts - ref).max() < 1e-6, f"white-box diferente do gravado: ensaio {e}"
    fig, gs = pg.nova_figura(altura_cm=7.0, nlin=1, ncol=3, wspace=0.22, left=1.75 / pg.LARGURA_CM, bottom=1.55 / 7.0,
                             n_linhas_legenda=2)
    for k, e in enumerate(ENSAIOS_TESTE):
        ax = fig.add_subplot(gs[0, k])
        c = cur[cur["ensaio"] == e]
        memb = c[c["modelo"].str.startswith("membro")].pivot(index="t_min", columns="modelo", values="XZn_pred")
        ax.fill_between(memb.index, memb.min(axis=1), memb.max(axis=1), color=FINAL.cor, alpha=0.3, lw=0, zorder=2)
        ca0, eta = rl._condicoes(exp, e)
        pg.linha_referencia(ax, y=min(1.0, eta))
        pg.marcador_t0(ax)
        pg.linha_modelo(ax, wb[e].t, wb[e].x, "novo")
        v1 = c[c["modelo"] == "v1"]
        ax.plot(v1["t_min"], v1["XZn_pred"], color=REF.cor, ls=REF.ls, lw=REF.lw, zorder=4)
        v2 = c[c["modelo"] == "v2_ensemble"]
        pg.linha_modelo(ax, v2["t_min"], v2["XZn_pred"], "hib")
        p = exp_t[exp_t["ensaio"] == e]
        pg.pontos_exp(ax, p["t_min"], p["XZn"])
        ax.set_xlim(-0.3, 15.5)
        ax.set_ylim(0, 1.2)
        ax.set_xticks([0, 5, 10, 15])
        ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.text(0.03, 0.965, f"Ensaio {e}*", transform=ax.transAxes, fontweight="bold", va="top", ha="left")
        ax.text(0.965, 0.04, f"$C_{{\\mathrm{{A0}}}}$ = {pg.num(ca0)} mol/L, η = {pg.num(eta)}", transform=ax.transAxes,
                ha="right", va="bottom", fontsize=8.5)
        if k == 0:
            ax.set_ylabel(pg.ROTULOS["XZn"])
    fig.supxlabel(pg.ROTULOS["t"], fontsize=matplotlib.rcParams["axes.labelsize"], y=0.15 / 7.0)
    lim = pg.Estilo("", pg.COR_REFERENCIA, pg.LS_REFERENCIA, "", "", pg.LW_REFERENCIA + 0.2)
    h = [Line2D([], [], color=FINAL.cor, lw=FINAL.lw, label="Modelo final (média do comitê)"),
         Patch(facecolor=FINAL.cor, alpha=0.3, label="Faixa dos dez membros"),
         Line2D([], [], color=REF.cor, ls=REF.ls, lw=REF.lw, label=REF.nome),
         Line2D([], [], color=pg.MODELOS["novo"].cor, ls=pg.MODELOS["novo"].ls, lw=pg.MODELOS["novo"].lw, label="White-box"),
         Line2D([], [], color=lim.cor, ls=lim.ls, lw=lim.lw, label="Limite estequiométrico, min(1; η)"),
         Line2D([], [], color="black", ls="none", marker="o", ms=5, mfc="white", label="Experimental")]
    fig.legend(handles=h, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.54, 0.995), columnspacing=1.0)
    salvar(fig, "fig_B7_teste_cego_curvas")


# ------------------------------------------------------------------------------------------------ B.8
def fig_b8() -> None:
    fin = pd.read_csv(SUB / "fase_b2" / "tabela_fase_b2_finalistas.csv").set_index("config")
    tab = pd.read_csv(SUB / "fase_e" / "tabela_fase_e_metricas_XZn.csv")
    fig, gs = pg.nova_figura(altura_cm=7.8, nlin=1, ncol=2, width_ratios=[1.25, 1], wspace=0.3, bottom=1.9 / 7.8)
    a, b = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
    etapas = [("Configuração\nde referência", "v1 (MLP-B, parada interna)", REF),
              ("Escolhida do\nprimeiro estágio", "Fase B (Tentativa 211)", EST1),
              ("Escolhida do\nsegundo estágio", "B2 – tentativa 511", FINAL)]
    for i, (rot, chave, est) in enumerate(etapas):
        m, d = fin.loc[chave, "RMSE_X_media"], fin.loc[chave, "RMSE_X_dp"]
        a.bar(i, m, 0.6, yerr=d, capsize=3, facecolor=est.cor, hatch=est.hachura, edgecolor="black", lw=0.6,
              error_kw={"lw": 0.8}, zorder=3)
        a.text(i, m + d + 0.004, f"{pg.num(m, 4)}\n± {pg.num(d, 4)}", ha="center", va="bottom", fontsize=8.2)
    a.axhline(TETO_RMSE, color=TETO.cor, ls=TETO.ls, lw=TETO.lw)
    a.set_xticks(range(3), [e[0] for e in etapas], fontsize=7.8)
    a.set_ylabel(ROT_RMSE_CV)
    a.set_ylim(0, 0.30)
    a.grid(axis="x", visible=False)
    modelos = [("White-box", "Fenomenológico puro", pg.MODELOS["novo"]), ("Configuração\nde referência", "MLP v1", REF),
               ("Modelo final\n(comitê)", "MLP v2 (ensemble)", FINAL)]
    for i, (rot, chave, est) in enumerate(modelos):
        t = tab[tab["Modelo"] == chave].set_index("Particao")["RMSE"]
        b.bar(i - 0.19, t["Treino"], 0.36, facecolor="white", edgecolor=est.cor, hatch="///", lw=1.0, zorder=3)
        b.bar(i + 0.19, t["Teste cego"], 0.36, facecolor=est.cor, edgecolor="black", lw=0.6, zorder=3)
        for dx, v in ((-0.19, t["Treino"]), (0.19, t["Teste cego"])):
            b.text(i + dx, v + 0.0012, pg.num(v, 3), ha="center", va="bottom", fontsize=8)
    b.set_xticks(range(3), [m[0] for m in modelos], fontsize=7.8)
    b.set_ylabel(ROT_RMSE)
    b.set_ylim(0, 0.09)
    b.grid(axis="x", visible=False)
    pg.rotular_paineis([a, b])
    fig.legend(handles=[Line2D([], [], color="black", ls=TETO.ls, lw=1.0, label=TETO.nome),
                        Patch(facecolor="white", hatch="///", edgecolor="black", label="Treino (91 pontos)"),
                        Patch(facecolor="#BBBBBB", edgecolor="black", label="Teste cego (21 pontos)")],
               loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.54, 0.995))
    salvar(fig, "fig_B8_evolucao_do_erro")


# ------------------------------------------------------------------------------------------------ B.9
def fig_b9(ensaios=(3, 6, 12, 15)) -> None:
    nu = pd.read_csv(SUB / "fase_d" / "finais_nu.csv")
    folds = json.loads((PROC / "splits" / "cv_folds_info.json").read_text(encoding="utf-8"))
    alvo = pd.read_csv(PROC / "alvos_v_treinamento_denso.csv")
    fig, gs = pg.nova_figura(altura_cm=12.0, nlin=2, ncol=2, wspace=0.18, hspace=0.3, left=1.85 / pg.LARGURA_CM,
                             bottom=1.25 / 12.0)
    antes = pg.Estilo("Antes do ajuste fino", pg.OKABE_ITO["laranja"], (0, (5, 2)), "", "", 1.5)
    for k, e in enumerate(ensaios):
        ax = fig.add_subplot(gs[k // 2, k % 2])
        fold = next(f["fold"] for f in folds if e in f["val_ensaios"])
        sub = nu[(nu["ensaio"] == e) & (nu["fold"] == fold)]
        for q, est in (("antes", antes), ("depois", FINAL)):
            g = sub[sub["quando"] == q].groupby("t_min")["nu"].quantile([0.1, 0.5, 0.9]).unstack()
            ax.fill_between(g.index, np.maximum(g[0.1], 1e-3), np.maximum(g[0.9], 1e-3), color=est.cor, alpha=0.2, lw=0)
            ax.plot(g.index, np.maximum(g[0.5], 1e-3), color=est.cor, ls=est.ls, lw=est.lw, zorder=4)
        a = alvo[alvo["ensaio"] == e].sort_values("t_min")
        ax.plot(a["t_min"], np.maximum(a["abs_v_alvo_um_min"], 1e-3), ls="none", marker="o", ms=2.6, color="black",
                mfc="white", mew=0.5, zorder=5)
        ax.set_yscale("log")
        ax.set_ylim(5e-4, 300)
        ax.set_xlim(-0.3, 15.5)
        ax.set_xticks([0, 5, 10, 15])
        ax.yaxis.set_major_formatter(matplotlib.ticker.LogFormatterMathtext())
        ax.text(0.97, 0.95, f"Ensaio {e}", transform=ax.transAxes, fontweight="bold", va="top", ha="right")
    fig.supxlabel(pg.ROTULOS["t"], fontsize=matplotlib.rcParams["axes.labelsize"], y=0.15 / 12.0)
    fig.supylabel(r"Taxa de retração, $\nu$ (µm/min)", fontsize=matplotlib.rcParams["axes.labelsize"], x=0.2 / pg.LARGURA_CM)
    fig.legend(handles=[Line2D([], [], color=antes.cor, ls=antes.ls, lw=antes.lw, label="Antes do ajuste fino (mediana)"),
                        Line2D([], [], color=FINAL.cor, lw=FINAL.lw, label="Depois do ajuste fino (mediana)"),
                        Patch(facecolor="#999999", alpha=0.3, label="Faixa de 10 a 90% das sementes"),
                        Line2D([], [], color="black", ls="none", marker="o", ms=3.5, mfc="white", label="Alvo do problema inverso")],
               loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.54, 0.995))
    salvar(fig, "fig_B9_taxa_antes_depois_ajuste_fino")


# ------------------------------------------------------------------------------------------------ B.10
def fig_b10() -> None:
    cur = pd.read_csv(OUT / "etapa_4_3_previsao_novos_ensaios" / "previsao_a_priori_curvas.csv")
    pts = pd.read_csv(OUT / "etapa_4_3_previsao_novos_ensaios" / "previsao_a_priori_instantes_amostrados.csv")
    interp = pg.Estilo("Interpolação dos 16 ensaios medidos", "#6E6E6E", (0, (1, 1.5)), "D", "", 1.0)
    fig, gs = pg.nova_figura(altura_cm=13.0, nlin=2, ncol=2, wspace=0.2, hspace=0.3, left=1.75 / pg.LARGURA_CM,
                             bottom=1.3 / 13.0, n_linhas_legenda=2)
    for k, e in enumerate(["E1", "E2", "E3", "E4"]):
        ax = fig.add_subplot(gs[k // 2, k % 2])
        c = cur[cur["ensaio"] == e].sort_values("t_min")
        p = pts[pts["ensaio"] == e].sort_values("t_min")
        eta, ca0 = float(c["eta"].iloc[0]), float(c["CA0_mol_L"].iloc[0])
        ax.fill_between(c["t_min"], c["XZn_v2_membro_min"], c["XZn_v2_membro_max"], color=FINAL.cor, alpha=0.3, lw=0, zorder=2)
        pg.linha_referencia(ax, y=min(1.0, eta))
        pg.marcador_t0(ax)
        pg.linha_modelo(ax, c["t_min"], c["XZn_fenomenologico"], "novo")
        pg.linha_modelo(ax, c["t_min"], c["XZn_v2_comite"], "hib")
        ax.plot(p["t_min"], p["XZn_interp_empirica_16_ensaios"], color=interp.cor, ls=interp.ls, lw=interp.lw,
                marker=interp.marcador, ms=3.2, zorder=5)
        ax.set_xlim(-0.3, 15.5)
        ax.set_ylim(0, 1.2)
        ax.set_xticks([0, 5, 10, 15])
        ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.text(0.03, 0.965, e, transform=ax.transAxes, fontweight="bold", va="top", ha="left")
        txt = f"$C_{{\\mathrm{{A0}}}}$ = {pg.num(ca0)} mol/L, η = {pg.num(eta)}"
        if eta < 0.5:
            txt += "\nη abaixo do mínimo do treino (0,50)"
        ax.text(0.965, 0.04, txt, transform=ax.transAxes, ha="right", va="bottom", fontsize=8.5, linespacing=1.35)
    fig.supxlabel(pg.ROTULOS["t"], fontsize=matplotlib.rcParams["axes.labelsize"], y=0.15 / 13.0)
    fig.supylabel(pg.ROTULOS["XZn"], fontsize=matplotlib.rcParams["axes.labelsize"], x=0.2 / pg.LARGURA_CM)
    lim = pg.Estilo("", pg.COR_REFERENCIA, pg.LS_REFERENCIA, "", "", pg.LW_REFERENCIA + 0.2)
    h = [Line2D([], [], color=FINAL.cor, lw=FINAL.lw, label="Modelo final (média do comitê)"),
         Patch(facecolor=FINAL.cor, alpha=0.3, label="Faixa dos dez membros"),
         Line2D([], [], color=pg.MODELOS["novo"].cor, ls=pg.MODELOS["novo"].ls, lw=pg.MODELOS["novo"].lw, label="White-box"),
         Line2D([], [], color=interp.cor, ls=interp.ls, lw=interp.lw, marker="D", ms=3.2, label=interp.nome),
         Line2D([], [], color=lim.cor, ls=lim.ls, lw=lim.lw, label="Limite estequiométrico, min(1; η)")]
    fig.legend(handles=h, loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.54, 0.995), columnspacing=1.0)
    salvar(fig, "fig_B10_previsao_a_priori_ensaios_novos")


if __name__ == "__main__":
    SAIDA.mkdir(exist_ok=True)
    for f in (fig_a3, fig_b1, fig_b2, fig_b3, fig_b4, fig_b5, fig_b6, fig_b7, fig_b8, fig_b9, fig_b10):
        f()
        print("ok:", f.__name__)
    for p in feitos:
        print("gravado:", p.relative_to(DOC_DIR))
