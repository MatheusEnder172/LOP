"""Dados e figuras da v39: resultados do híbrido serial com o ponto inicial t = 10⁻⁶ min (X = 0).

Pedido de 26/11/2026: nos Resultados (Seção 5.5) e nos apêndices do serial (A.9, B.5 e B.6), (i) só RMSE e R²,
(ii) foco no teste cego e nos quatro ensaios novos, sem validação cruzada nem resultados por dobra, e (iii) todo
gráfico, tabela e métrica passa a incluir, em cada ensaio, o ponto t = 10⁻⁶ min com conversão medida igual a zero.
Esse ponto representa o início da reação; usa-se 10⁻⁶ min, e não 0, porque algumas modelagens do grupo dependem de
ln(t), que não existe em t = 0.

Nada é treinado. As previsões em t > 0 são as gravadas (conferidas contra os CSV congelados); só o valor em
t = 10⁻⁶ min é simulado agora, com os mesmos modelos: comitê serial (mlp_v2), configuração de referência (mlp, v1)
e white-box novo.

R²: no conjunto (treino, teste cego, global, ensaios novos juntos), com a média de todos os pontos do conjunto; em
cada ensaio, com a média do próprio ensaio (como no Apêndice B).

Saída: Documento/figuras_v39/ (PNG + PDF) e Documento/figuras_v39/dados/*.csv
Uso:   python serial_t0_v39.py
"""

from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figuras_resultados_v23 as v23  # noqa: E402

pg, rl = v23.pg, v23.rl
DOC_DIR = v23.DOC_DIR
RAIZ = DOC_DIR.parent
sys.path.insert(0, str(RAIZ / "Código"))
SAIDA = DOC_DIR / "figuras_v39"
DADOS = SAIDA / "dados"
SUB = RAIZ / "Código" / "outputs" / "etapa_3_2" / "subetapa_3_2_6_mlp_otimizacao"
T0 = 1e-6
REF = pg.Estilo("Configuração de referência", "#6E6E6E", (0, (5, 2)), "s", "xx", 1.6)
FINAL = pg.MODELOS["hib"]


# ------------------------------------------------------------------------------------------------- dados
def com_ponto_inicial(exp: pd.DataFrame) -> pd.DataFrame:
    """Acrescenta, em cada ensaio, a linha t = 10⁻⁶ min com XZn = 0 (demais colunas copiadas do ensaio)."""
    primeiros = exp.sort_values("t_min").groupby("ensaio", sort=False).head(1).copy()
    primeiros["t_min"] = T0
    primeiros["XZn"] = 0.0
    return pd.concat([primeiros, exp]).sort_values(["ensaio", "t_min"]).reset_index(drop=True)


def modelos():
    from src.hybrid.serial_hybrid import SerialHybridModel

    serial = SerialHybridModel(model_type="mlp_v2")
    v1 = SerialHybridModel(model_type="mlp")
    return {"hib": lambda ca0, eta, t: serial.simulate(T=40.0, ca0=ca0, eta=eta, t_eval=t)["XZn"],
            "v1": lambda ca0, eta, t: v1.simulate(T=40.0, ca0=ca0, eta=eta, t_eval=t)["XZn"]}


def montar() -> dict:
    """Pontos (medido e previsto por modelo) dos 16 ensaios e dos 4 novos, com t = 10⁻⁶ min."""
    prev = modelos()
    exp16, expn = com_ponto_inicial(rl.carregar_experimentos()), com_ponto_inicial(rl.carregar_ensaios_novos())
    curvas16 = {"novo": rl.curvas_whitebox_novo(exp16), "hib": rl.curvas_de_funcao(prev["hib"], exp16),
                "v1": rl.curvas_de_funcao(prev["v1"], exp16)}
    curvasn = {"novo": rl.curvas_whitebox_novo(expn), "hib": rl.curvas_de_funcao(prev["hib"], expn)}

    # conferência: em t > 0, as previsões são as gravadas
    gravado = pd.read_csv(rl.PASTA_RESULTADOS / "serial" / "dados_plotados.csv")
    gravn = pd.read_csv(rl.PASTA_RESULTADOS / "serial" / "ensaios_novos" / "dados_plotados_ensaios_novos.csv")
    fase_e = pd.read_csv(SUB / "fase_e" / "predicoes_fase_e_pontos_experimentais.csv")
    for e in range(1, 17):
        for k, col, ref in (("hib", "XZn_serial", gravado), ("novo", "XZn_whitebox_novo", gravado), ("v1", "XZn_v1", fase_e)):
            r = ref.loc[ref["ensaio"] == e].sort_values("t_min")[col].to_numpy(float)
            assert np.abs(curvas16[k][e].x_pts[1:] - r).max() < 1e-6, (k, e)
    for e in rl.ENSAIOS_NOVOS:
        for k, col in (("hib", "XZn_serial"), ("novo", "XZn_whitebox_novo")):
            r = gravn.loc[gravn["ensaio"] == e].sort_values("t_min")[col].to_numpy(float)
            assert np.abs(curvasn[k][e].x_pts[1:] - r).max() < 1e-6, (k, e)

    def tabela(exp, curvas):
        d = exp.copy()
        for k, cv in curvas.items():
            d[f"X_{k}"] = np.concatenate([cv[e].x_pts for e in d["ensaio"].drop_duplicates()])
        return d

    return {"exp16": exp16, "expn": expn, "c16": curvas16, "cn": curvasn,
            "p16": tabela(exp16, curvas16), "pn": tabela(expn, curvasn)}


def r2_rmse(s: pd.DataFrame, k: str) -> dict:
    erro = s[f"X_{k}"] - s["XZn"]
    sst = ((s["XZn"] - s["XZn"].mean()) ** 2).sum()
    return {"n": len(s), "R2": 1 - (erro ** 2).sum() / sst, "RMSE": float(np.sqrt((erro ** 2).mean()))}


def metricas(d: dict) -> dict:
    p16, pn = d["p16"], d["pn"]
    conj, por16, porn = [], [], []
    for k in ("novo", "v1", "hib"):
        for nome, s in (("Treino", p16[p16["particao"] == "treino"]), ("Teste cego", p16[p16["particao"] == "teste cego"]),
                        ("Global", p16)):
            conj.append({"modelo": k, "conjunto": nome, "ensaios": s["ensaio"].nunique(), **r2_rmse(s, k)})
        for e, s in p16.groupby("ensaio"):
            por16.append({"modelo": k, "ensaio": e, "CA0": s["CA0_mol_L"].iloc[0], "eta": s["razao_molar_eta"].iloc[0], **r2_rmse(s, k)})
    for k in ("novo", "hib"):
        conj.append({"modelo": k, "conjunto": "Ensaios novos", "ensaios": 4, **r2_rmse(pn, k)})
        for e, s in pn.groupby("ensaio"):
            porn.append({"modelo": k, "ensaio": e, "CA0": s["CA0_mol_L"].iloc[0], "eta": s["razao_molar_eta"].iloc[0], **r2_rmse(s, k)})
    return {"conjuntos": pd.DataFrame(conj), "por_ensaio_16": pd.DataFrame(por16), "por_ensaio_novos": pd.DataFrame(porn)}


def conferir_sem_ponto(d: dict) -> None:
    """Sem o ponto t = 10⁻⁶ min, as contas reproduzem a Tabela 5.5.1 da v38 (teste cego 0,888 / 0,020)."""
    p = d["p16"][d["p16"]["t_min"] > T0]
    t = r2_rmse(p[p["particao"] == "teste cego"], "hib")
    assert round(t["R2"], 3) == 0.888 and round(t["RMSE"], 3) == 0.020, t
    t = r2_rmse(p[p["particao"] == "treino"], "hib")
    assert round(t["R2"], 3) == 0.995 and round(t["RMSE"], 3) == 0.014, t


# ------------------------------------------------------------------------------------------------- figuras
def pontos_sem_corte() -> None:
    """O ponto em (10⁻⁶; 0) fica no canto dos eixos; sem isso, metade do marcador seria cortada."""
    original = pg.pontos_exp

    def pontos(ax, x, y, **kw):
        return original(ax, x, y, **({"clip_on": False} | kw))

    pg.pontos_exp = pontos


def figuras(d: dict) -> list[Path]:
    exp16, expn, c16, cn = d["exp16"], d["expn"], d["c16"], d["cn"]
    dois = {"novo": c16["novo"], "hib": c16["hib"]}
    feitos = []
    feitos += pg.salvar(rl.grafico_2x2(rl.ENSAIOS_FIGURA_TEXTO, exp16, dois), SAIDA / "fig_serial_2x2_texto_ensaios_01_07_08_14")[:1]
    feitos += pg.salvar(rl.grafico_2x2(list(rl.ENSAIOS_NOVOS), expn, cn), SAIDA / "fig_serial_2x2_ensaios_novos")[:1]
    feitos += pg.salvar(rl.grafico_4x4(exp16, dois), SAIDA / "fig_serial_4x4_todos")[:1]
    feitos += figura_teste_cego(d)
    return feitos


def figura_teste_cego(d: dict) -> list[Path]:
    """Figura A.11 (antiga fig_B7 da v28) com o ponto t = 10⁻⁶ min: comitê, faixa dos membros, referência e white-box."""
    cur = pd.read_csv(SUB / "fase_e" / "curvas_fase_e_teste_cego.csv")
    exp = d["exp16"]
    wb = d["c16"]["novo"]
    fig, gs = pg.nova_figura(altura_cm=7.0, nlin=1, ncol=3, wspace=0.22, left=1.75 / pg.LARGURA_CM, bottom=1.55 / 7.0,
                             n_linhas_legenda=2)
    for k, e in enumerate(rl.ENSAIOS_TESTE):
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
        p = exp[exp["ensaio"] == e]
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
    return pg.salvar(fig, SAIDA / "fig_A11_teste_cego_curvas")[:1]


# ------------------------------------------------------------------------------------------------- execução
def gerar() -> dict:
    d = montar()
    conferir_sem_ponto(d)
    d["m"] = metricas(d)
    return d


def main() -> None:
    pg.MODELOS["novo"] = dataclasses.replace(pg.MODELOS["novo"], nome="White-box")
    v23.rmse_sem_pp()
    pontos_sem_corte()
    SAIDA.mkdir(exist_ok=True)
    DADOS.mkdir(exist_ok=True)
    d = gerar()
    d["p16"].to_csv(DADOS / "pontos_16_ensaios.csv", index=False)
    d["pn"].to_csv(DADOS / "pontos_ensaios_novos.csv", index=False)
    for nome, tab in d["m"].items():
        tab.to_csv(DADOS / f"metricas_{nome}.csv", index=False)
    pd.set_option("display.width", 200)
    for nome, tab in d["m"].items():
        print(f"\n== {nome}\n{tab.round(4).to_string(index=False)}")
    print("\nprevisões em t = 1e-6 min (máximo entre os ensaios):",
          {k: float(max(abs(c.x_pts[0]) for c in cv.values())) for k, cv in {**d["c16"], **{f"{k}_novos": v for k, v in d["cn"].items()}}.items()})
    for p in figuras(d):
        print("gravado:", p.relative_to(DOC_DIR))


if __name__ == "__main__":
    main()
