"""Figura do texto de Resultados do serial só com os ensaios de teste cego (7, 8 e 14), no padrão novo do grupo.

Pedido de 26/11/2026: a figura 2x2 do texto (Ensaio 1 + 7, 8 e 14, `fig_serial_2x2_texto_ensaios_01_07_08_14`) passa a
ter só os três ensaios de teste cego, como a figura da MLP pura enviada pelo usuário: Ensaio 7 centralizado em cima,
Ensaios 8 e 14 embaixo. Mesmo estilo de `serial_t0_v39.py` (white-box e serial, ponto t = 10⁻⁶ min com X = 0, RMSE na
escala da conversão, incluído esse ponto; retirado depois, a pedido do usuário). Só gera a imagem; o Word não é alterado.

Saída: Documento/figuras_v41/fig_serial_teste_cego_07_08_14.png (+ PDF)
Uso:   python figura_teste_cego_v41.py
"""

from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figuras_resultados_v23 as v23  # noqa: E402
import serial_t0_v39 as s39  # noqa: E402

pg, rl = s39.pg, s39.rl
SAIDA = s39.DOC_DIR / "figuras_v41"


def figura(exp, curvas):
    altura, escala = 12.6, 0.9
    fig, gs = pg.nova_figura(altura_cm=altura, nlin=2, ncol=4, escala_fonte=escala, hspace=0.3, wspace=0.2,
                             n_linhas_legenda=pg.linhas_legenda(len(curvas) + 2),
                             left=1.75 / pg.LARGURA_CM, bottom=1.55 / altura)
    lugares = {7: gs[0, 1:3], 8: gs[1, 0:2], 14: gs[1, 2:4]}
    primeiro = None
    for e in rl.ENSAIOS_TESTE:
        ax = fig.add_subplot(lugares[e], sharex=primeiro, sharey=primeiro)
        primeiro = primeiro or ax
        rl._painel(ax, e, exp, curvas, escala, "grade")
        for t in ax.texts:   # pedido de 26/11: sem a linha do RMSE, só as condições do ensaio
            linhas = [x for x in t.get_text().split("\n") if not x.startswith("RMSE")]
            t.set_text("\n".join(linhas))
        ax.set_xticks([0, 5, 10, 15])
        ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.tick_params(labelleft=True, labelbottom=True)   # números dos dois eixos em todos os quadros
    rot = matplotlib.rcParams["axes.labelsize"]
    fig.supxlabel(pg.ROTULOS["t"], fontsize=rot, y=0.15 / altura)
    fig.supylabel(pg.ROTULOS["XZn"], fontsize=rot, x=0.2 / pg.LARGURA_CM)
    rl._legenda(fig, curvas)
    return fig


def main() -> None:
    pg.MODELOS["novo"] = dataclasses.replace(pg.MODELOS["novo"], nome="White-box")
    v23.rmse_sem_pp()
    s39.pontos_sem_corte()
    d = s39.montar()
    s39.conferir_sem_ponto(d)
    curvas = {"novo": d["c16"]["novo"], "hib": d["c16"]["hib"]}
    SAIDA.mkdir(exist_ok=True)
    for p in pg.salvar(figura(d["exp16"], curvas), SAIDA / "fig_serial_teste_cego_07_08_14")[:1]:
        print("gravado:", p.relative_to(s39.DOC_DIR))
    # pedido de 26/11: a 2x2 dos quatro ensaios novos também sem a linha do RMSE
    original = rl._painel

    def painel_sem_rmse(ax, e, exp, curvas_, escala, modo):
        original(ax, e, exp, curvas_, escala, modo)
        for t in ax.texts:
            t.set_text("\n".join(x for x in t.get_text().split("\n") if not x.startswith("RMSE")))

    rl._painel = painel_sem_rmse
    fig = rl.grafico_2x2(list(rl.ENSAIOS_NOVOS), d["expn"], d["cn"])
    for p in pg.salvar(fig, SAIDA / "fig_serial_2x2_ensaios_novos")[:1]:
        print("gravado:", p.relative_to(s39.DOC_DIR))


if __name__ == "__main__":
    main()
