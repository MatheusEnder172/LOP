"""Figuras novas do Apêndice B na v32: curvas dos quatro ensaios novos para cada modelo do usuário.

Pedido de 19/11/2026: no Apêndice B, cada modelo (white-box, black-box e híbrido serial) passa a ter, nos ensaios
novos, a mesma sequência que tem nos 16 ensaios (figura, conversão medida e prevista, métricas). Só a paralela tinha
figura dos ensaios novos. As figuras usam o mesmo desenho da v23 (`figuras_resultados_v23.py`): white-box na legenda
só como "White-box" e RMSE anotado na escala da conversão (0 a 1). Nada é treinado nem recalculado: as curvas dos
modelos vêm dos CSV congelados e só o white-box é simulado de novo (e conferido contra o gravado).

Saída: Documento/figuras_v32/  (PNG + PDF)
Uso:   python figuras_apendice_b_v32.py
"""

from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figuras_resultados_v23 as v23  # noqa: E402

pg, rl = v23.pg, v23.rl
SAIDA = v23.DOC_DIR / "figuras_v32"


def gerar() -> list[Path]:
    exp_n = rl.carregar_ensaios_novos()
    wb_n = rl.curvas_whitebox_novo(exp_n)
    feitos = pg.salvar(rl.grafico_2x2(list(rl.ENSAIOS_NOVOS), exp_n, {"novo": wb_n}),
                       SAIDA / "fig_whitebox_2x2_ensaios_novos")[:1]
    for chave, nome in v23.PASTAS.items():
        v23.conferir_whitebox(wb_n, chave, novos=True)
        cn = {"novo": wb_n, chave: v23.curvas_novos(chave, exp_n)}
        feitos += pg.salvar(rl.grafico_2x2(list(rl.ENSAIOS_NOVOS), exp_n, cn), SAIDA / f"fig_{nome}_2x2_ensaios_novos")[:1]
    return feitos


if __name__ == "__main__":
    pg.MODELOS["novo"] = dataclasses.replace(pg.MODELOS["novo"], nome="White-box")
    v23.rmse_sem_pp()
    SAIDA.mkdir(exist_ok=True)
    for p in gerar():
        print("gravado:", p.relative_to(v23.DOC_DIR))
