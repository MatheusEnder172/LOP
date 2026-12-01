"""Pontos e métricas das cinco modelagens para a Seção 5.6 (v34).

- White-box, black-box e serial: CSV congelados em `Código/outputs/resultados_por_modelagem/`.
- PINN e híbrido paralelo: não há CSV deles no repositório; os valores previstos em cada instante de amostragem
  são lidos das tabelas que os colegas publicaram no Apêndice B (B.19, B.20, B.23, B.26 do documento), com três
  casas. Se um dia aparecerem `pinn/curvas_pinn.csv` ou `paralelo/curvas_paralelo.csv`, a figura passa a usá-los.
- A conversão medida é a mesma para todos (a dos CSV, igual às tabelas B.1/B.3 do apêndice), para que as métricas
  sejam comparáveis; a PINN e a paralela publicaram medições dos ensaios novos com diferenças na terceira casa.

Uso: python comparacao_dados_v34.py   (grava os CSV em resultados_por_modelagem/comparacao_final/ e imprime as métricas)
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from docx.oxml.ns import qn

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adequar_grupo4_v24 as v24  # noqa: E402
import marcar_grupo_v21 as m  # noqa: E402

DOC = v24.DOC_DIR / "RELATÓRIO FINAL LOP_v33_limpo.docx"
RES = v24.DOC_DIR.parent / "Código" / "outputs" / "resultados_por_modelagem"
SAIDA = RES / "comparacao_final"
ORDEM = ["novo", "puro", "pinn", "par", "hib"]
NOMES = {"novo": "White-box", "puro": "Black-box", "pinn": "PINN", "par": "Híbrido paralelo", "hib": "Híbrido serial"}
TABELAS_COLEGAS = {("par", False): "Tabela B.19 –", ("par", True): "Tabela B.20 –",
                   ("pinn", False): "Tabela B.23 –", ("pinn", True): "Tabela B.26 –"}
NOVOS = ["E1", "E2", "E3", "E4"]


def _num(s: str) -> float:
    return float(s.replace(",", ".").replace("−", "-"))


def ler_tabelas_colegas() -> dict:
    """{(chave, novos): {ensaio: [previstos]}} a partir das tabelas do Apêndice B."""
    doc = m.abrir(DOC)
    body = doc.element.body
    m.desembrulhar(body)
    G = [el for el in body if el.tag in (v24.W_P, v24.W_TBL)]
    out = {}
    for chave, legenda in TABELAS_COLEGAS.items():
        i = [k for k, el in enumerate(G) if v24.texto(el).strip().startswith(legenda)]
        assert len(i) == 1, legenda
        tb = G[i[0] + 1]
        assert tb.tag == v24.W_TBL
        linhas = [["".join(t.text or "" for t in tc.iter(qn("w:t"))).strip() for tc in tr.iter(qn("w:tc"))]
                  for tr in tb.iter(qn("w:tr"))][1:]
        d, atual = {}, None
        for ln in linhas:
            if ln[0]:
                atual = ln[0].rstrip("*")
            if ln[1].startswith("Prevista"):
                d[atual if chave[1] else int(atual)] = [_num(x) for x in ln[2:]]
        assert len(d) == (4 if chave[1] else 16), (chave, len(d))
        out[chave] = d
    return out


def pontos() -> tuple[pd.DataFrame, pd.DataFrame]:
    """(16 ensaios, ensaios novos): uma linha por instante medido, com a previsão de cada modelo."""
    bb = pd.read_csv(RES / "mlp_pura/dados_plotados.csv")
    se = pd.read_csv(RES / "serial/dados_plotados.csv")
    bbn = pd.read_csv(RES / "mlp_pura/ensaios_novos/dados_plotados_ensaios_novos.csv")
    sen = pd.read_csv(RES / "serial/ensaios_novos/dados_plotados_ensaios_novos.csv")
    p16 = bb[["ensaio", "particao", "CA0_mol_L", "eta", "t_min", "XZn_exp"]].copy()
    p16["novo"], p16["puro"], p16["hib"] = bb["XZn_whitebox_novo"], bb["XZn_mlp_pura"], se["XZn_serial"]
    pn = bbn[["ensaio", "CA0_mol_L", "eta", "t_min", "XZn_exp"]].copy()
    pn["particao"] = "novo"
    pn["novo"], pn["puro"], pn["hib"] = bbn["XZn_whitebox_novo"], bbn["XZn_mlp_pura"], sen["XZn_serial"]
    tab = ler_tabelas_colegas()
    for chave in ("pinn", "par"):
        p16[chave] = np.concatenate([tab[(chave, False)][e] for e in p16["ensaio"].unique()])
        pn[chave] = np.concatenate([tab[(chave, True)][e] for e in pn["ensaio"].unique()])
    return p16, pn


def metricas(s: pd.DataFrame, k: str) -> dict:
    err = s[k] - s["XZn_exp"]
    sst = ((s["XZn_exp"] - s["XZn_exp"].mean()) ** 2).sum()
    return {"n_ensaios": s["ensaio"].nunique(), "n_pontos": len(s), "R2": 1 - (err ** 2).sum() / sst,
            "RMSE": float(np.sqrt((err ** 2).mean())), "MAE": float(err.abs().mean()), "Emax": float(err.abs().max())}


def tabela_conjuntos(p16: pd.DataFrame, pn: pd.DataFrame) -> pd.DataFrame:
    conj = [("Treino", p16[p16["particao"] == "treino"]), ("Teste cego", p16[p16["particao"] == "teste cego"]),
            ("Global", p16), ("Ensaios novos", pn)]
    return pd.DataFrame([{"conjunto": c, "modelo": NOMES[k], **metricas(s, k)} for c, s in conj for k in ORDEM])


def tabela_novos(pn: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame([{"ensaio": e, "modelo": NOMES[k], **metricas(pn[pn["ensaio"] == e], k)}
                         for e in NOVOS for k in ORDEM])


if __name__ == "__main__":
    p16, pn = pontos()
    SAIDA.mkdir(exist_ok=True)
    p16.to_csv(SAIDA / "pontos_16_ensaios.csv", index=False)
    pn.to_csv(SAIDA / "pontos_ensaios_novos.csv", index=False)
    tc, tn = tabela_conjuntos(p16, pn), tabela_novos(pn)
    tc.round(4).to_csv(SAIDA / "metricas_por_conjunto.csv", index=False)
    tn.round(4).to_csv(SAIDA / "metricas_ensaios_novos.csv", index=False)
    pd.set_option("display.width", 200)
    print(tc.round(3).to_string(index=False))
    print(tn.round(3).to_string(index=False))
