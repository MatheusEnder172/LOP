"""Gera a v46 a partir da v45 (que não é alterada): acrescenta as linhas do híbrido serial no Apêndice E.

Pedido de 29/11/2026: inserir no Word a proposta de `Documento/apendice_E_serial_proposta.md`, deixando entre
colchetes o que ainda vai ser confirmado (modelo do Antigravity, conferência das referências, se o grupo cita o
repositório). Tabela E.1: linha do Antigravity; Tabela E.2: a linha "Híbrido serial" vira quatro; abaixo da E.2, a
nota sobre onde estão os prompts. Tudo em vermelho e, na versão marcada, como alteração controlada ("Revisão v46").

A v46 parte da v45 e não do pipeline (`serial_v43.gerar`) porque a `RELATÓRIO FINAL LOP_v41_limpo.docx`, de onde
o pipeline copia o Apêndice A.8/A.9, não existe mais na pasta. A função `serial_v43.apendice_e` é a mesma do pipeline.
Saídas: `RELATÓRIO FINAL LOP_v46.docx` (da v45 marcada) e `RELATÓRIO FINAL LOP_v46_limpo.docx` (da v45 limpa).
Uso: python tudo_v46.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apendice_b_v31 as v31  # noqa: E402
import serial_v43 as s  # noqa: E402

DOC_DIR = s.DOC_DIR
PARES = [(DOC_DIR / "RELATÓRIO FINAL LOP_v45.docx", DOC_DIR / "RELATÓRIO FINAL LOP_v46.docx", True),
         (DOC_DIR / "RELATÓRIO FINAL LOP_v45_limpo.docx", DOC_DIR / "RELATÓRIO FINAL LOP_v46_limpo.docx", False)]
v31.AUTOR, v31.DATA = "Revisão v46", "2026-11-29T03:00:00Z"


def main() -> None:
    for origem, destino, marcado in PARES:
        doc = Document(origem)
        log: list[str] = []
        ed = s.Editor(marcado, log)
        ed.rid = 990000   # a v45 já usa ids a partir de 910000
        s.apendice_e(s.corpo_paragrafos(doc), ed, log)
        doc.save(destino)
        print("gravado:", destino.name)
        print("\n".join(log))


if __name__ == "__main__":
    main()
