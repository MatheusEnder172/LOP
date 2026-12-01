"""Gera a v29 a partir da `RELATÓRIO FINAL LOP_v28_limpo.docx` (que não é alterada): ajustes na Revisão (Seção 3).

Pedido de 17/11/2026 (itens aprovados pelo usuário):
1. Comitê (ensemble) tratado num só lugar: sai a frase de Lakshminarayanan do parágrafo de treinamento e o
   parágrafo novo da v28, depois da regularização, fica mais curto, com Hansen e Salamon (1990) e Lakshminarayanan,
   Pritzel e Blundell (2017).
2. Frase sobre o escalar treinável do ramo residual (Bachlechner et al., 2021), citado no Apêndice A.
3. "Inicialização de Xavier" passa a citar também a fonte original e o nome usado nos apêndices (Glorot; Bengio, 2010).
4. Schweidtmann et al. (2023) -> 2024, como na lista de referências.

Marcas: VERMELHO TACHADO = sai; AZUL = entra. Saídas: `RELATÓRIO FINAL LOP_v29.docx` e `..._v29_limpo.docx`.
Uso: python revisao_v29.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adequar_grupo4_v24 as v24  # noqa: E402
import marcar_grupo_v21 as m  # noqa: E402

DOC_DIR = v24.DOC_DIR
BASE = DOC_DIR / "RELATÓRIO FINAL LOP_v28_limpo.docx"
DESTINO = DOC_DIR / "RELATÓRIO FINAL LOP_v29.docx"
LIMPO = DOC_DIR / "RELATÓRIO FINAL LOP_v29_limpo.docx"
W_P, W_TBL, W_R, W_T, M_T, M_R = v24.W_P, v24.W_TBL, v24.W_R, v24.W_T, v24.M_T, v24.M_R
texto, cor_de, VERMELHO, AZUL, feito = v24.texto, v24.cor_de, v24.VERMELHO, v24.AZUL, v24.feito

COMITE = (
    "Outra forma de reduzir a variância é treinar várias redes com a mesma configuração e combinar as suas "
    "previsões, formando um comitê (*ensemble*). Hansen e Salamon (1990) mostraram que o comitê erra menos do que "
    "seus membros isolados, desde que os erros deles não sejam fortemente correlacionados. Em redes profundas, basta "
    "treinar cada membro com uma semente diferente, e a dispersão entre as previsões serve como estimativa da "
    "incerteza do modelo (Lakshminarayanan; Pritzel; Blundell, 2017)."
)


def tr(p, antigo: str, novo: str) -> None:
    try:
        v24.troca(p, antigo, novo)
    except AssertionError:
        v24.troca_longa(p, antigo, novo)


def main() -> None:
    doc = m.abrir(BASE)
    body = doc.element.body
    m.desembrulhar(body)
    m.garantir_rpr(body)
    cores = {cor_de(r) for r in body.iter(W_R)}
    assert VERMELHO not in cores and AZUL not in cores, "a base já tem marcas"
    comentarios = v24.ids_de_comentario(body)
    G = [el for el in body if el.tag in (W_P, W_TBL)]

    def pos(comeco: str, a: int = 0, b: int | None = None, exato: bool = False) -> int:
        alvo = m.sem_espaco(comeco)
        for i in range(a, len(G) if b is None else b):
            t = m.sem_espaco(texto(G[i]))
            if G[i].tag == W_P and (t == alvo if exato else t.startswith(alvo)):
                return i
        raise AssertionError(f"parágrafo não encontrado: {comeco!r}")

    i_rev = pos("REVISÃO BIBLIOGRÁFICA", exato=True)
    i_met = pos("MATERIAIS E MÉTODOS", exato=True)

    def rev(c): return G[pos(c, i_rev, i_met)]

    # 1. comitê num só lugar
    v24.sai_trecho(rev("No treinamento, os pesos são ajustados pela retropropagação"),
                   " Lakshminarayanan, Pritzel e Blundell (2017) mostraram que a média das previsões de um comitê dessas "
                   "redes (deep ensemble) reduz o erro e que a dispersão entre os membros indica a incerteza da previsão.")
    p = rev("Outra forma de reduzir a variância é treinar várias redes")
    v24.novo_par(p, p, COMITE)
    v24.sai(p)

    # 2. escalar treinável do ramo residual
    v24.inserir(rev("Além dessas funções, existem outras com ativações suaves"),
                "que padroniza as ativações de cada camada.",
                " Em uma variação das conexões residuais, o ramo não linear é multiplicado por um escalar treinável, "
                "o que acelera a convergência (Bachlechner et al., 2021).")

    # 3. Xavier = Glorot
    tr(rev("Associada à escolha da função de ativação"), "Inicialização de Xavier,indicada",
       "inicialização de Xavier, ou de Glorot (Glorot; Bengio, 2010), indicada")

    # 4. ano da referência
    tr(rev("A modelagem matemática de processos químicos e metalúrgicos"), "Schweidtmann et al., 2023",
       "Schweidtmann et al., 2024")

    def vivo(el) -> str:
        return "".join((x.text or "") for r in el.iter() if r.tag in (W_R, M_R) and cor_de(r) != VERMELHO
                       for x in r if x.tag in (W_T, M_T))
    filhos = list(body)
    a, b = filhos.index(G[i_rev]), filhos.index(G[i_met])
    rev_txt = "".join(vivo(el) for el in filhos[a:b])
    print("Lakshminarayanan na Revisão:", rev_txt.count("Lakshminarayanan"))
    assert rev_txt.count("Lakshminarayanan") == 1 and "Schweidtmann et al., 2023" not in rev_txt
    assert v24.ids_de_comentario(body) == comentarios, "marca de comentário perdida"
    doc.save(DESTINO)
    print(f"{len(feito)} alterações; gravado: {DESTINO.name}")
    for linha in feito:
        print("  ", linha)
    print("versão limpa:", v24.aceitar(body))
    assert v24.ids_de_comentario(body) == comentarios, "marca de comentário perdida na versão limpa"
    doc.save(LIMPO)
    print("gravado:", LIMPO.name)


if __name__ == "__main__":
    main()
