"""Figuras comparativas (Seção 5.6 e B.14) regeradas com os dados do Apêndice B do RELATÓRIO FINAL LOP_GRUPO 13.

Pedido de 27/11/2026: as quatro modelagens (white-box, black-box, híbrido paralelo e híbrido serial) com os valores
das tabelas de conversão medida e prevista do Apêndice B, incluindo o instante t = 10^-6 min que o grupo acrescentou.
Todas as modelagens entram como pontos nos instantes das tabelas, unidos por segmentos (não há curva densa nas tabelas).
O híbrido paralelo (Tabelas B.23 e B.25) não tem a coluna de 10^-6 min no GRUPO 13, então começa em 0,5 min.
As medições vêm da linha "Medida" das tabelas do white-box (B.1 e B.3), também com o ponto de 10^-6 min.
Visual: o mesmo dos Resultados (padrao_graficos/resultados_lop.py).

Saída: Documento/figuras_grupo13/fig_comparacao_2x2_ensaios_01_07_08_14, fig_comparacao_2x2_ensaios_novos e
fig_comparacao_4x4_16_ensaios (PNG + PDF).
"""
from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

import docx
import numpy as np
import pandas as pd

DOC_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DOC_DIR / "padrao_graficos"))
import padrao_graficos_lop as pg  # noqa: E402
import resultados_lop as rl  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
SRC = DOC_DIR / "RELATÓRIO FINAL LOP_GRUPO 13.docx"
SAIDA = DOC_DIR / "figuras_grupo13"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
NOMES = {"novo": "White-box", "puro": "Black-box", "par": "Híbrido paralelo", "hib": "Híbrido serial"}
ORDEM = ["novo", "puro", "par", "hib"]          # ordem de desenho e da legenda
CHAVE_LEGENDA = {"white-box": "novo", "black-box": "puro", "híbrido paralelo": "par", "híbrido serial": "hib"}


def _txt(e) -> str:
    return "".join(x.text or "" for x in e.iter() if x.tag in (W + "t", M + "t")).strip()


def _num(s: str) -> float:
    return float(s.replace(",", ".").replace("−", "-"))


def _tempo(s: str) -> float:
    s = s.replace("min", "").strip()
    return 1e-6 if s.startswith("10") and "6" in s[2:] else _num(s)


def ler_apendice_b() -> dict:
    """{(modelo, novos): {ensaio: (t, medida, prevista)}} das tabelas de conversão do Apêndice B."""
    d = docx.Document(str(SRC))
    out, inap, cap = {}, False, None
    for el in d.element.body.iter():
        if el.tag == W + "p":
            t = _txt(el)
            if t.startswith("APÊNDICE B"):
                inap = True
            elif t.startswith("APÊNDICE C"):
                inap = False
            if inap and t.startswith("Tabela B") and "Conversão de zinco medida" in t:
                cap = t
        elif inap and cap and el.tag == W + "tbl" and el.find(".//" + W + "tbl") is None:
            rows = [[_txt(tc) for tc in tr.findall(W + "tc")] for tr in el.findall(W + "tr")]
            cap_l = cap.lower()
            mod = next(v for k, v in CHAVE_LEGENDA.items() if f"modelo {k}" in cap_l)
            novos = "ensaios novos" in cap_l
            tempos = np.array([_tempo(c) for c in rows[0][2:]])
            tab = {}
            for i, r in enumerate(rows[1:-1], start=1):
                if r[1] == "Medida":
                    prev = rows[i + 1]
                    assert prev[1] == "Prevista", prev
                    e = r[0].rstrip("*")
                    tab[e if novos else int(e)] = (tempos, np.array([_num(x) for x in r[2:]]),
                                                   np.array([_num(x) for x in prev[2:]]))
            assert len(tab) == (4 if novos else 16), (cap[:60], len(tab))
            assert (mod, novos) not in out, cap[:60]
            out[(mod, novos)] = tab
            cap = None
    assert len(out) == 8, sorted(out)
    return out


def experimentos(tab: dict, cond: pd.DataFrame | None) -> pd.DataFrame:
    """Medições no formato de rl.carregar_experimentos, com o ponto de 10^-6 min."""
    linhas = []
    for e, (t, med, _) in tab.items():
        if cond is None:
            ca0, eta = rl.ENSAIOS_NOVOS[e]
        else:
            ca0, eta = rl._condicoes(cond, e)
        linhas += [{"ensaio": e, "t_min": ti, "XZn": xi, "CA0_mol_L": ca0, "razao_molar_eta": eta} for ti, xi in zip(t, med)]
    return pd.DataFrame(linhas)


def figura_teste_cego(exp, curvas):
    """Só os Ensaios 7*, 8* e 14*, no layout da figura de Resultados (figura_teste_cego_v41.py):
    Ensaio 7 centralizado em cima, Ensaios 8 e 14 embaixo, números dos eixos em todos os quadros."""
    import matplotlib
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
        ax.set_xticks([0, 5, 10, 15])
        ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
        ax.tick_params(labelleft=True, labelbottom=True)
    rot = matplotlib.rcParams["axes.labelsize"]
    fig.supxlabel(pg.ROTULOS["t"], fontsize=rot, y=0.15 / altura)
    fig.supylabel(pg.ROTULOS["XZn"], fontsize=rot, x=0.2 / pg.LARGURA_CM)
    rl._legenda(fig, curvas)
    return fig


def main() -> list[Path]:
    for k, n in NOMES.items():
        pg.MODELOS[k] = dataclasses.replace(pg.MODELOS[k], nome=n)
    dados = ler_apendice_b()
    # marca cada previsão com o símbolo do modelo (são pontos das tabelas unidos por segmentos)
    original = rl._painel

    def painel(ax, e, exp, curvas, escala, modo):
        original(ax, e, exp, curvas, escala, modo)
        for k in curvas:
            est = pg.estilo_de(k)
            ax.plot(curvas[k][e].t, curvas[k][e].x, ls="none", marker=est.marcador, ms=3.2 * escala, color=est.cor,
                    mec=est.cor, zorder=5)
    rl._painel = painel

    exp16 = experimentos(dados[("novo", False)], rl.carregar_experimentos())
    expn = experimentos(dados[("novo", True)], None)
    # as medições das tabelas dos outros modelos devem ser as mesmas (a menos de arredondamento)
    for (k, nv), tab in dados.items():
        ref = dados[("novo", nv)]
        dif = max(float(np.max(np.abs(tab[e][1] - ref[e][1][-len(tab[e][1]):]))) for e in tab)
        print(f"medições {NOMES[k]:17s} {'novos' if nv else '16'}: maior diferença p/ white-box = {dif:.3f}; "
              f"instantes = {len(next(iter(tab.values()))[0])}")
    c16 = {k: {e: rl.Curva(t, p, p) for e, (t, _, p) in dados[(k, False)].items()} for k in ORDEM}
    cn = {k: {e: rl.Curva(t, p, p) for e, (t, _, p) in dados[(k, True)].items()} for k in ORDEM}
    SAIDA.mkdir(exist_ok=True)
    feitos = pg.salvar(rl.grafico_2x2([1, 7, 8, 14], exp16, c16), SAIDA / "fig_comparacao_2x2_ensaios_01_07_08_14")[:1]
    feitos += pg.salvar(rl.grafico_2x2(list(rl.ENSAIOS_NOVOS), expn, cn), SAIDA / "fig_comparacao_2x2_ensaios_novos")[:1]
    feitos += pg.salvar(rl.grafico_4x4(exp16, c16), SAIDA / "fig_comparacao_4x4_16_ensaios")[:1]
    feitos += pg.salvar(figura_teste_cego(exp16, c16), SAIDA / "fig_comparacao_teste_cego_07_08_14")[:1]
    return feitos


if __name__ == "__main__":
    for p in main():
        print("gravado:", p)
