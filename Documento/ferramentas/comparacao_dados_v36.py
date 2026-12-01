"""Dados da comparação (Seção 5.6 e B.14) com a versão do grupo de 20/11/2026 (v36).

O Guilherme refez o híbrido paralelo (métricas e erro recalculados) no documento do grupo no Google Drive
(`RELATÓRIO FINAL LOP.docx`, id 1qBF5H-0xXd5G3Sm4L3So825MNsQi5WLM). O texto foi exportado pelo conector do Drive
para `Documento/fontes_grupo/RELATORIO_FINAL_LOP_drive_2026-11-20.md` (tabelas em Markdown). Daqui saem os valores
previstos da paralela (Tabelas B.24 e B.25 do Drive) e da PINN (B.23 e B.26). O resto é como em
`comparacao_dados_v34.py`, que é reaproveitado trocando só a leitura das tabelas dos colegas.

Uso: python comparacao_dados_v36.py   (mostra o que mudou em relação à v35 e grava comparacao_final/ de novo)
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparacao_dados_v34 as cd  # noqa: E402

FONTE = cd.v24.DOC_DIR / "fontes_grupo" / "RELATORIO_FINAL_LOP_drive_2026-11-20.md"
# (chave, novos) -> trecho que identifica a legenda da tabela de conversão medida/prevista no Drive
LEGENDAS = {("par", False): "Tabela B.24 – Conversão de zinco medida (Bortot Coelho, 2017) e prevista pelo modelo "
                            "híbrido paralelo",
            ("par", True): "Tabela B.25 – Conversão de zinco medida e prevista pelo modelo híbrido paralelo",
            ("pinn", False): "Tabela B.23 – Conversão de zinco medida (Bortot Coelho, 2017) e prevista pela PINN",
            ("pinn", True): "Tabela B.26 – Conversão de zinco medida e prevista pela PINN"}


def _num(s: str) -> float:
    return float(s.strip().replace(",", ".").replace("−", "-"))


def ler_tabelas_drive() -> dict:
    linhas = FONTE.read_text(encoding="utf-8").splitlines()
    out = {}
    for chave, legenda in LEGENDAS.items():
        i = [k for k, ln in enumerate(linhas) if ln.startswith(legenda)]
        assert len(i) == 1, (legenda, len(i))
        k = i[0] + 1
        while not linhas[k].startswith("|"):
            k += 1
        d, atual = {}, None
        while k < len(linhas) and linhas[k].startswith("|"):
            cel = [c.strip().replace("\\*", "*") for c in linhas[k].strip().strip("|").split("|")]
            if cel[0] and cel[0] not in ("Ensaio", ":-:") and not cel[0].startswith(":-") and len(cel) > 1 and cel[1] == "Medida":
                atual = cel[0].rstrip("*")
            elif cel[0].startswith("Prevista"):   # o Markdown do Drive desloca a linha "Prevista" uma coluna à esquerda
                vals = [c for c in cel[1:] if c]
                d[atual if chave[1] else int(atual)] = [_num(x) for x in vals]
            k += 1
        assert len(d) == (4 if chave[1] else 16), (chave, len(d))
        n = 6 if chave[1] else 7
        assert all(len(v) == n for v in d.values()), chave
        out[chave] = d
    return out


def comparar_com_v35() -> None:
    antigo = cd.ler_tabelas_colegas()          # tabelas da v32_limpo/v33 (GRUPO-8), usadas na v35
    novo = ler_tabelas_drive()
    for chave in LEGENDAS:
        a, b = antigo[chave], novo[chave]
        dif = {e: float(np.max(np.abs(np.array(a[e]) - np.array(b[e])))) for e in b}
        mudou = {e: round(v, 3) for e, v in dif.items() if v > 0.0005}
        print(f"{chave}: maior diferença {max(dif.values()):.3f}; ensaios que mudaram: {mudou or 'nenhum'}")


if __name__ == "__main__":
    comparar_com_v35()
    antigos = cd.pontos()
    t_old = cd.tabela_conjuntos(*antigos)
    cd.ler_tabelas_colegas = ler_tabelas_drive
    p16, pn = cd.pontos()
    t_new = cd.tabela_conjuntos(p16, pn)
    cd.SAIDA.mkdir(exist_ok=True)
    p16.to_csv(cd.SAIDA / "pontos_16_ensaios.csv", index=False)
    pn.to_csv(cd.SAIDA / "pontos_ensaios_novos.csv", index=False)
    t_new.round(4).to_csv(cd.SAIDA / "metricas_por_conjunto.csv", index=False)
    cd.tabela_novos(pn).round(4).to_csv(cd.SAIDA / "metricas_ensaios_novos.csv", index=False)
    j = t_old.merge(t_new, on=["conjunto", "modelo"], suffixes=("_v35", "_v36"))
    j = j[j["modelo"].isin(["Híbrido paralelo", "PINN"])]
    pd.set_option("display.width", 220)
    cols = [c for m in ("R2", "RMSE", "MAE", "Emax") for c in (f"{m}_v35", f"{m}_v36")]
    print(j[["conjunto", "modelo"] + cols].round(3).to_string(index=False))
    tn_old, tn_new = cd.tabela_novos(antigos[1]), cd.tabela_novos(pn)
    k = tn_old.merge(tn_new, on=["ensaio", "modelo"], suffixes=("_v35", "_v36"))
    print(k[k["modelo"] == "Híbrido paralelo"][["ensaio", "RMSE_v35", "RMSE_v36", "Emax_v35", "Emax_v36", "R2_v35",
                                                 "R2_v36"]].round(3).to_string(index=False))
