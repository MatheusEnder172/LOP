"""Gera a v30 a partir da `RELATÓRIO FINAL LOP_v29_limpo.docx` (que não é alterada).

Pedido de 17/11/2026: corrigir duas remissões da Seção 4.6 que ainda apontavam para a letra antiga do apêndice
(o problema inverso está no Apêndice A desde a fusão dos apêndices):
- "a contribuição de cada termo ao resultado é discutida no Apêndice B" -> Apêndice A (Tabela A.1);
- "conforme resumido na Figura 4.XX.5 e detalhado no Apêndice B" -> Apêndice A.

Marcas: VERMELHO TACHADO = sai; AZUL = entra. Saídas: `RELATÓRIO FINAL LOP_v30.docx` e `..._v30_limpo.docx`.
Uso: python remissoes_v30.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adequar_grupo4_v24 as v24  # noqa: E402
import marcar_grupo_v21 as m  # noqa: E402

DOC_DIR = v24.DOC_DIR
BASE = DOC_DIR / "RELATÓRIO FINAL LOP_v29_limpo.docx"
DESTINO = DOC_DIR / "RELATÓRIO FINAL LOP_v30.docx"
LIMPO = DOC_DIR / "RELATÓRIO FINAL LOP_v30_limpo.docx"
W_P, W_TBL, W_R = v24.W_P, v24.W_TBL, v24.W_R
texto, cor_de, VERMELHO, AZUL, feito = v24.texto, v24.cor_de, v24.VERMELHO, v24.AZUL, v24.feito


def main() -> None:
    doc = m.abrir(BASE)
    body = doc.element.body
    m.desembrulhar(body)
    m.garantir_rpr(body)
    cores = {cor_de(r) for r in body.iter(W_R)}
    assert VERMELHO not in cores and AZUL not in cores, "a base já tem marcas"
    comentarios = v24.ids_de_comentario(body)
    G = [el for el in body if el.tag in (W_P, W_TBL)]
    i_met = next(i for i, el in enumerate(G) if m.sem_espaco(texto(el)) == "MATERIAISEMÉTODOS")
    i_res = next(i for i, el in enumerate(G) if m.sem_espaco(texto(el)) == "RESULTADOSEDISCUSSÃO")
    n = 0
    for el in G[i_met:i_res]:
        t = texto(el)
        for trecho in ("é discutida no Apêndice B", "e detalhado no Apêndice B"):
            if trecho in t:
                try:
                    v24.troca(el, "Apêndice B", "Apêndice A")
                except AssertionError:
                    v24.troca_longa(el, trecho, trecho.replace("Apêndice B", "Apêndice A"))
                n += 1
    assert n == 2, n
    assert v24.ids_de_comentario(body) == comentarios, "marca de comentário perdida"
    doc.save(DESTINO)
    print(f"{len(feito)} alterações; gravado: {DESTINO.name}")
    for linha in feito:
        print("  ", linha)
    print("versão limpa:", v24.aceitar(body))
    doc.save(LIMPO)
    print("gravado:", LIMPO.name)


if __name__ == "__main__":
    main()
