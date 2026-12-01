"""Figuras da Seção 5.6 (v34): as cinco modelagens nos 16 ensaios (4x4) e nos quatro ensaios novos (2x2).

Mesmo desenho dos Resultados (`resultados_lop.py`, visual da v23): white-box, black-box e serial com as curvas
densas dos CSV congelados; PINN e paralelo, sem CSV no repositório, com os valores previstos nos instantes de
amostragem (tabelas do Apêndice B), unidos por segmentos e marcados com o símbolo de cada modelo. Se existirem
`pinn/curvas_pinn.csv` ou `paralelo/curvas_paralelo.csv` em resultados_por_modelagem, eles são usados no lugar.

Saída: Documento/figuras_v34/fig_comparacao_4x4_16_ensaios.(png|pdf) e fig_comparacao_2x2_ensaios_novos.(png|pdf)
"""

from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparacao_dados_v34 as cd  # noqa: E402
import figuras_resultados_v23 as v23  # noqa: E402

pg, rl = v23.pg, v23.rl
SAIDA = v23.DOC_DIR / "figuras_v34"
PONTUAIS: set[str] = set()


def curvas_colegas(chave: str, exp, pts, novos: bool) -> dict:
    nome = rl.NOME_PASTA[chave]
    csv = rl.PASTA_RESULTADOS / nome / (f"ensaios_novos/curvas_{nome}_ensaios_novos.csv" if novos else f"curvas_{nome}.csv")
    if csv.exists():
        return rl.curvas_de_csv(csv, exp)
    PONTUAIS.add(chave)
    out = {}
    for e in exp["ensaio"].unique():
        s = pts[pts["ensaio"] == e].sort_values("t_min")
        x = s[chave].to_numpy(float)
        out[e] = rl.Curva(s["t_min"].to_numpy(float), x, x)
    return out


def marcar_pontuais() -> None:
    original = rl._painel

    def painel(ax, e, exp, curvas, escala, modo):
        original(ax, e, exp, curvas, escala, modo)
        for k in PONTUAIS & set(curvas):
            est = pg.estilo_de(k)
            ax.plot(curvas[k][e].t, curvas[k][e].x, ls="none", marker=est.marcador, ms=3.2 * escala, color=est.cor,
                    mec=est.cor, zorder=5)

    rl._painel = painel


def main() -> list[Path]:
    for k, n in cd.NOMES.items():
        pg.MODELOS[k] = dataclasses.replace(pg.MODELOS[k], nome=n)
    rl.CURTO.update({"novo": "white-box", "puro": "black-box"})
    marcar_pontuais()
    p16, pn = cd.pontos()
    exp, exp_n = rl.carregar_experimentos(), rl.carregar_ensaios_novos()
    assert np.allclose(exp.sort_values(["ensaio", "t_min"])["XZn"].to_numpy(), p16["XZn_exp"].to_numpy())
    assert np.allclose(exp_n.sort_values(["ensaio", "t_min"])["XZn"].to_numpy(), pn["XZn_exp"].to_numpy())
    wb, wb_n = rl.curvas_whitebox_novo(exp), rl.curvas_whitebox_novo(exp_n)
    c16 = {"novo": wb, "puro": v23.curvas_16("puro", exp), "pinn": curvas_colegas("pinn", exp, p16, False),
           "par": curvas_colegas("par", exp, p16, False), "hib": v23.curvas_16("hib", exp)}
    cn = {"novo": wb_n, "puro": v23.curvas_novos("puro", exp_n), "pinn": curvas_colegas("pinn", exp_n, pn, True),
          "par": curvas_colegas("par", exp_n, pn, True), "hib": v23.curvas_novos("hib", exp_n)}
    feitos = pg.salvar(rl.grafico_4x4(exp, c16), SAIDA / "fig_comparacao_4x4_16_ensaios")[:1]
    feitos += pg.salvar(rl.grafico_2x2(list(rl.ENSAIOS_NOVOS), exp_n, cn), SAIDA / "fig_comparacao_2x2_ensaios_novos")[:1]
    # v35: na Seção 5.6, o mesmo recorte das outras seções de Resultados (Ensaio 1 e os três de teste cego)
    feitos += pg.salvar(rl.grafico_2x2([1, 7, 8, 14], exp, c16), SAIDA / "fig_comparacao_2x2_ensaios_01_07_08_14")[:1]
    print("PINN/paralelo por pontos:", sorted(PONTUAIS))
    return feitos


if __name__ == "__main__":
    for p in main():
        print("gravado:", p)
