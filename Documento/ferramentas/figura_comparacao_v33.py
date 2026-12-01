"""Figura 5.6.1 da v33: RMSE das cinco modelagens no teste cego, na validação cruzada e nos ensaios novos.

Pedido de 19/11/2026 (seção de comparação entre as modelagens). Os valores são os publicados nas tabelas e no texto
das Seções 5.1 a 5.5 do documento do grupo (GRUPO-8 + v32), três casas; nos ensaios novos, o RMSE de dois ensaios
juntos é sqrt((a² + b²)/2), exato porque os dois têm seis pontos. O white-box não é treinado; na validação cruzada
entra o seu erro nos 13 ensaios de treino (0,068, mesmo valor da Tabela 5.3.2).

Saída: Documento/figuras_v33/fig_comparacao_rmse.(png|pdf)
"""

from __future__ import annotations

import dataclasses
import math
import sys
from pathlib import Path

DOC_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DOC_DIR / "padrao_graficos"))
import padrao_graficos_lop as pg  # noqa: E402

SAIDA = DOC_DIR / "figuras_v33"

# (teste cego: R², RMSE, MAE, erro máximo), RMSE na validação cruzada, RMSE por ensaio novo E1..E4
DADOS = {
    "novo": dict(cego=(-0.675, 0.078, 0.064, 0.126), vc=0.068, novos=(0.082, 0.116, 0.071, 0.037)),   # 5.1.1, 5.3.2, 5.1.2
    "puro": dict(cego=(0.907, 0.018, 0.014, 0.042), vc=0.044, novos=(0.133, 0.037, 0.047, 0.051)),    # 5.2.1, texto 5.2, 5.2.2
    "pinn": dict(cego=(0.937, 0.015, 0.012, 0.036), vc=0.068, novos=(0.136, 0.042, 0.050, 0.054)),    # 5.3.1, 5.3.2, 5.3.3
    "par": dict(cego=(0.805, 0.026, 0.018, 0.088), vc=0.019, novos=(0.092, 0.029, 0.044, 0.079)),     # 5.4.1, texto 5.4, 5.4.2
    "hib": dict(cego=(0.888, 0.020, 0.016, 0.040), vc=0.033, novos=(0.144, 0.049, 0.042, 0.041)),     # 5.5.1, texto 5.5, 5.5.2
}
NOMES = {"novo": "White-box", "puro": "Black-box", "pinn": "PINN", "par": "Híbrido paralelo", "hib": "Híbrido serial"}


def rmse_par(a: float, b: float) -> float:
    return math.sqrt((a * a + b * b) / 2)


def valores() -> dict:
    out = {}
    for k, d in DADOS.items():
        e1, e2, e3, e4 = d["novos"]
        out[k] = [d["cego"][1], d["vc"], rmse_par(e2, e3), rmse_par(e1, e4)]
    return out


def main() -> Path:
    for k, n in NOMES.items():
        pg.MODELOS[k] = dataclasses.replace(pg.MODELOS[k], nome=n)
    v = valores()
    fig, gs = pg.nova_figura(8.0, n_linhas_legenda=2, top=1 - 1.35 / 8.0)
    ax = fig.add_subplot(gs[0, 0])
    cats = ["Teste cego\n(Ensaios 7, 8 e 14)", "Validação cruzada\npor ensaio", "Ensaios novos\nE2 e E3",
            "Ensaios novos\nE1 e E4"]
    pg.barras_agrupadas(ax, cats, v)
    ax.set_ylim(0, 0.12)
    ax.set_ylabel("RMSE da conversão de zinco (−)")
    pg.legenda_topo(fig, chaves=list(v), experimental=False, barras=True, ncol=3)
    p = pg.salvar(fig, SAIDA / "fig_comparacao_rmse")[0]
    for k, vals in v.items():
        print(f"{NOMES[k]:18s}", " ".join(f"{x:.4f}" for x in vals))
    return p


if __name__ == "__main__":
    print("gravado:", main())
