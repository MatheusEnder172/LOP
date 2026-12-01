"""Gera a v36: a mesma v35 (Seção 5.6, Seção B.14 e Conclusão sobre a v32_limpo), com o híbrido paralelo refeito
pelo Guilherme na versão do grupo de 20/11/2026 (Drive). Os valores previstos da paralela e da PINN passam a vir de
`comparacao_dados_v36.ler_tabelas_drive`; as figuras vão para `Documento/figuras_v36/`.

Mudança de texto em relação à v35: a Seção B.14 deixa de citar os números das tabelas dos colegas (no Drive, a
paralela passou a B.23–B.26, e B.23 e B.26 coincidem com tabelas da PINN).

Saídas: `RELATÓRIO FINAL LOP_v36.docx` (alterações controladas, autor "Atualização v36") e `..._v36_limpo.docx`.
Uso: python comparacao_conclusao_v36.py   (gera as figuras e os dois documentos)
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparacao_dados_v34 as cd  # noqa: E402
import comparacao_dados_v36 as cd36  # noqa: E402

cd.ler_tabelas_colegas = cd36.ler_tabelas_drive

import apendice_b_v31 as v31  # noqa: E402
import comparacao_conclusao_v35 as v35  # noqa: E402
import figuras_comparacao_v34 as fig  # noqa: E402

DOC_DIR = v35.DOC_DIR
fig.SAIDA = DOC_DIR / "figuras_v36"
v35.FIG_TEXTO = fig.SAIDA / "fig_comparacao_2x2_ensaios_01_07_08_14.png"
v35.FIG16 = fig.SAIDA / "fig_comparacao_4x4_16_ensaios.png"
v35.FIGN = fig.SAIDA / "fig_comparacao_2x2_ensaios_novos.png"
v35.MARCADO = DOC_DIR / "RELATÓRIO FINAL LOP_v36.docx"
v35.LIMPO = DOC_DIR / "RELATÓRIO FINAL LOP_v36_limpo.docx"
v35.P_B14 = (
    "A Figura B.17 apresenta as curvas previstas pelas cinco modelagens nos 16 ensaios de Bortot Coelho (2017), e a "
    "Tabela B.27 reúne as métricas de cada modelagem em cada ensaio, resumidas na Seção 5.6. As métricas foram "
    "calculadas com a mesma conversão medida para todos os modelos e, para a PINN e o híbrido paralelo, com os "
    "valores previstos nas tabelas de conversão de cada um neste apêndice.")


def main() -> None:
    for p in fig.main():
        print("gravado:", p.relative_to(DOC_DIR))
    v31.AUTOR = "Atualização v36"
    v35.main()


if __name__ == "__main__":
    main()
