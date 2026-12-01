"""Gera a v45 (v44 + Apêndice A refeito com o instante inicial, pedido de 28/11 fim da noite) a partir da `RELATÓRIO FINAL LOP_GRUPO 14.docx` (que não é alterada): todas as alterações da revisão
final de 28/11/2026 num só documento, comparado com a versão do grupo.

= v43 (`serial_v43.py`: híbrido serial completo, menos a numeração) + as correções de física e frases da v42
(`fisica_frases_v42.py`) que caem nas partes dos colegas, como sugestão para eles aceitarem ou recusarem.
Pedido do usuário em 28/11, noite: "junte tudo e todas as alterações que já fez em um documento, comparando com o
último que eu mandei do grupo".

Saídas: `RELATÓRIO FINAL LOP_v45.docx` (alterações controladas, autor "Revisão v45") e `..._v45_limpo.docx`.
Fora de Materiais e Métodos o texto novo está em vermelho; em Métodos, na cor normal.
Uso: python tudo_v45.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apendice_b_v31 as v31  # noqa: E402
import fisica_frases_v42 as v42  # noqa: E402
import serial_v43 as v43  # noqa: E402

MARCADO = v43.DOC_DIR / "RELATÓRIO FINAL LOP_v45.docx"
LIMPO = v43.DOC_DIR / "RELATÓRIO FINAL LOP_v45_limpo.docx"
v31.AUTOR, v31.DATA = "Revisão v45", "2026-11-29T01:00:00Z"


def main() -> None:
    doc, log, falhas, n42 = v43.gerar(marcado=True, todas=True)
    doc.save(MARCADO)
    print("gravado:", MARCADO.name)
    doc, _, _, _ = v43.gerar(marcado=False, todas=True)
    doc.save(LIMPO)
    print("gravado:", LIMPO.name)
    print(f"correções de física e frases (v42) aplicadas: {n42} de {len(v42.TROCAS)}")
    print(f"alterações registradas: {len(log)}")
    if falhas:
        print("\nFALHAS:\n" + "\n".join(falhas))


if __name__ == "__main__":
    main()
