"""Gera a v35 a partir da `RELATÓRIO FINAL LOP_v32_limpo.docx` (substitui a v34).

Pedido de 19/11/2026: a Seção 5.6 no mesmo formato das outras seções de Resultados. Nela ficam a Tabela 5.6.1
(métricas por conjunto), a Figura 5.6.1 só com o Ensaio 1 e os três de teste cego, a parte dos ensaios novos
(Tabela 5.6.2 e Figura 5.6.2) e a Tabela 5.6.3 (restrições físicas). O 4x4 dos 16 ensaios e a tabela completa por
ensaio vão para uma seção nova no fim do Apêndice B (B.14, Figura B.17 e Tabela B.27, rótulos livres no apêndice).
O resto é como na v34: Conclusão da v33 e "(Tabela B.8)" retirada da Seção 5.5.

Saídas: `RELATÓRIO FINAL LOP_v35.docx` (alterações controladas, autor "Atualização v35") e `..._v35_limpo.docx`.
Uso: python figuras_comparacao_v34.py && python comparacao_conclusao_v35.py
"""

from __future__ import annotations

import copy
import sys
from pathlib import Path

from docx.oxml.ns import qn
from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adequar_grupo4_v24 as v24  # noqa: E402
import apendice_b_v31 as v31  # noqa: E402
import apendice_b_v32 as v32  # noqa: E402
import comparacao_conclusao_v33 as v33  # noqa: E402
import comparacao_conclusao_v34 as v34  # noqa: E402
import comparacao_dados_v34 as cd  # noqa: E402
import marcar_grupo_v21 as m  # noqa: E402

DOC_DIR = v24.DOC_DIR
BASE = DOC_DIR / "RELATÓRIO FINAL LOP_v32_limpo.docx"
MARCADO = DOC_DIR / "RELATÓRIO FINAL LOP_v35.docx"
LIMPO = DOC_DIR / "RELATÓRIO FINAL LOP_v35_limpo.docx"
FIGS = DOC_DIR / "figuras_v34"
FIG_TEXTO = FIGS / "fig_comparacao_2x2_ensaios_01_07_08_14.png"
FIG16, FIGN = v34.FIG16, v34.FIGN
W_P, W_TBL, W_R = v24.W_P, v24.W_TBL, v24.W_R
texto = v24.texto
v31.AUTOR, v31.DATA = "Atualização v35", "2026-11-19T23:00:00Z"

P_ABERTURA = (
    "Esta seção compara as cinco modelagens nos 16 ensaios de Bortot Coelho (2017), separando os 13 ensaios de "
    "treino, os três de teste cego e o conjunto completo, e nos quatro ensaios novos. As métricas foram calculadas "
    "com a mesma conversão medida para todos os modelos e, para a PINN e o híbrido paralelo, com os valores previstos "
    "em cada instante de amostragem apresentados no Apêndice B. A Tabela 5.6.1 reúne as métricas, e a Figura 5.6.1 "
    "compara as curvas no Ensaio 1, de treino, e nos três ensaios de teste cego. As curvas e as métricas de cada um "
    "dos 16 ensaios estão na Seção B.14.")
LEG_FIG_TEXTO = ("Figura 5.6.1 – |Conversão de zinco medida e prevista pelas cinco modelagens nos Ensaios 1, 7, 8 e 14; "
                 "o asterisco indica ensaio de teste cego, e os símbolos da PINN e do híbrido paralelo marcam os "
                 "valores previstos nos instantes de amostragem")
P_TESTE = (
    "No teste cego, todos os modelos treinados reduziram o erro do *white-box* a cerca de um terço ou menos. O ganho "
    "vem da correção dos dois desvios discutidos na Seção 5.1, a velocidade inicial nos Ensaios 7 e 14, com ácido "
    "mais concentrado, e o patamar abaixo da conversão completa no Ensaio 8, com η = 1,0, comportamento que se repete "
    "nos Ensaios 6, 9 e 10, de treino (Figura B.17). Na Figura 5.6.1, as curvas das quatro modelagens treinadas "
    "praticamente se sobrepõem, e as diferenças entre elas são pequenas diante da dispersão das medições, que oscilam "
    "até 0,03 em torno do patamar, além de obtidas em apenas 21 pontos, de modo que o teste cego não basta para "
    "ordená-las. A exceção é o erro máximo do híbrido paralelo, maior que o dos demais modelos treinados, que ocorre "
    "no Ensaio 7 em 0,5 min, já que a previsão parte do *white-box* e mantém parte da superestimação da velocidade "
    "inicial.")
LEG_FIGN = "Figura 5.6.2 – |Conversão de zinco medida e prevista pelas cinco modelagens nos quatro ensaios novos"

# ---- Apêndice B, seção nova
TITULO_B14 = "B.14 Comparação entre as modelagens nos 16 ensaios"
P_B14 = (
    "A Figura B.17 apresenta as curvas previstas pelas cinco modelagens nos 16 ensaios de Bortot Coelho (2017), e a "
    "Tabela B.27 reúne as métricas de cada modelagem em cada ensaio, resumidas na Seção 5.6. As métricas foram "
    "calculadas com a mesma conversão medida para todos os modelos e, para a PINN e o híbrido paralelo, com os "
    "valores previstos nas Tabelas B.19 e B.23.")
LEG_FIG_B17 = ("Figura B.17 – |Conversão de zinco medida e prevista pelas cinco modelagens nos 16 ensaios; o asterisco "
               "indica ensaio de teste cego, e os símbolos da PINN e do híbrido paralelo marcam os valores previstos "
               "nos instantes de amostragem")
LEG_TAB_B27 = ("Tabela B.27 – |Métricas das cinco modelagens em cada ensaio do planejamento original (sete pontos por "
               "ensaio): coeficiente de determinação, RMSE, erro absoluto médio (MAE) e erro máximo; o asterisco indica "
               "ensaio de teste cego")


def linhas_b27(p16) -> tuple[list, list[int]]:
    num, linhas, grupos = v32.num, [], []
    for e, s in p16.groupby("ensaio", sort=True):
        cego = s["particao"].iloc[0] == "teste cego"
        grupos.append(len(linhas))
        linhas.append([f"Ensaio {e}{'*' if cego else ''} ({v32.cond(s['CA0_mol_L'].iloc[0], False)} mol/L de H₂SO₄; "
                       f"η = {v32.cond(s['eta'].iloc[0], False)})", "", "", "", ""])
        for k in cd.ORDEM:
            r = cd.metricas(s, k)
            linhas.append([v34.nome_modelo(cd.NOMES[k]), num(r["R2"]), num(r["RMSE"]), num(r["MAE"]), num(r["Emax"])])
    return linhas, grupos


def repetir_cabecalho(tb) -> None:
    trpr = tb.find(qn("w:tr")).find(qn("w:trPr"))
    th = trpr.find(qn("w:tblHeader"))
    if th is None:
        th = etree.SubElement(trpr, qn("w:tblHeader"))
    th.set(qn("w:val"), "1")


def gerar(marcado: bool) -> tuple:
    log: list[str] = []
    ed = v31.Editor(marcado, log)
    ed.rid = 950000
    doc = m.abrir(BASE)
    body = doc.element.body
    m.desembrulhar(body)
    m.garantir_rpr(body)
    comentarios = v24.ids_de_comentario(body)
    G = [el for el in body if el.tag in (W_P, W_TBL)]
    T = lambda el: texto(el).strip()  # noqa: E731

    def unico(cond, rotulo):
        hits = [el for el in G if cond(T(el))]
        assert len(hits) == 1, (rotulo, len(hits))
        return hits[0]

    i_res = next(i for i, el in enumerate(G) if T(el) == "RESULTADOS E DISCUSSÃO")
    h_serial = [el for el in G[i_res:] if T(el) == "MODELAGEM HÍBRIDA SERIAL"]
    assert len(h_serial) == 1
    h_serial = h_serial[0]
    h_comp = unico(lambda s: s == "Comparação final", "título comparação")
    h_concl = unico(lambda s: s == "CONCLUSÕES", "título conclusões")
    img_antiga = h_comp.getnext()
    assert img_antiga.find(".//" + qn("w:drawing")) is not None
    corpo = unico(lambda s: s.startswith("Portanto, o modelo híbrido serial superou o white-box"), "corpo 5.5")
    leg_tab = unico(lambda s: s.startswith("Tabela 5.4.1 – Desempenho do modelo híbrido serial"), "legenda tabela 5.5")
    leg_fig = unico(lambda s: s.startswith("Figura 5.4.1 – Conversão de zinco medida e prevista pelo modelo híbrido "
                                           "serial"), "legenda figura 5.5")
    img_mod = leg_fig.getprevious()
    assert img_mod.find(".//" + qn("w:drawing")) is not None
    fonte = leg_fig.getnext()
    assert T(fonte).startswith("Fonte:")
    tab_mod = unico(lambda s: s.startswith("Tabela B.2 –"), "Tabela B.2").getnext()
    assert tab_mod.tag == W_TBL
    # modelos do Apêndice B (seção da PINN)
    h_b13 = unico(lambda s: s.startswith("B.13 Modelo PINN: ensaios novos"), "título B.13")
    corpo_b = unico(lambda s: s.startswith("A Tabela B.26 lista a conversão prevista pela PINN"), "texto B.13")
    leg_tab_b = unico(lambda s: s.startswith("Tabela B.26 –"), "Tabela B.26")
    fonte_b26 = leg_tab_b.getnext().getnext()
    assert leg_tab_b.getnext().tag == W_TBL and T(fonte_b26).startswith("Fonte:")
    leg_fig_b = unico(lambda s: s.startswith("Figura B.15 –"), "Figura B.15")
    img_b = leg_fig_b.getprevious()
    assert img_b.find(".//" + qn("w:drawing")) is not None
    proximo = fonte_b26.getnext()
    while proximo is not None and not T(proximo):
        proximo = proximo.getnext()
    assert T(proximo).startswith("APÊNDICE C"), T(proximo)[:40]

    log.append("== Seção 5.5")
    ed.trocar(unico(lambda s: s.startswith("Como o teste cego contém apenas três ensaios, a capacidade de previsão foi "
                                           "avaliada também pela validação cruzada por ensaio (Seções 4.6.3"), "VC 5.5"),
              " (Tabela B.8)", "")

    # ---- tabelas
    p16, pn = cd.pontos()
    tc, tn = cd.tabela_conjuntos(p16, pn), cd.tabela_novos(pn)
    larg = [2600, 1500, 1500, 1500, 1700]
    cab = [[("Modelo", 1, None), ("R²", 1, None), ("RMSE", 1, None), ("MAE", 1, None), ("Erro máximo", 1, None)]]
    lin1, grp1 = v34.linhas_tab1(tc)
    tab1 = v33.tabela(tab_mod, larg, cab, lin1)
    v34.mesclar_grupos(tab1, grp1, 1, larg)
    larg2 = [2600, 1550, 1550, 1550, 1550]
    tab2 = v33.tabela(tab_mod, larg2, [[("Modelo", 1, None), ("E1", 1, None), ("E2", 1, None), ("E3", 1, None),
                                        ("E4", 1, None)]], v34.linhas_tab2(tn))
    tab3 = v33.tabela(tab_mod, [1500, 1650, 1650, 1300, 2750],
                      [[("Modelo", 1, None), ("Condição inicial *X*(0) = 0", 1, None),
                        ("Conversão não decrescente", 1, None), ("Limite min(1; η)", 1, None),
                        ("Como a física entra no modelo", 1, None)]], v33.TAB2)
    lin27, grp27 = linhas_b27(p16)
    tab27 = v33.tabela(tab_mod, larg, cab, lin27)
    v34.mesclar_grupos(tab27, grp27, 1, larg)
    repetir_cabecalho(tab27)

    # ---- Seção 5.6
    log.append("== Seção 5.6 (comparação entre as modelagens)")
    h_novo = copy.deepcopy(h_serial)
    for r in [r for r in h_novo if r.tag == W_R]:
        h_novo.remove(r)
    h_novo.append(v31.Editor._run_novo(next(r for r in h_serial if r.tag == W_R and texto(r)), v33.TITULO))
    P = lambda t: v32.paragrafo(corpo, t)  # noqa: E731
    novos = [
        h_novo, P(P_ABERTURA),
        v32.paragrafo(leg_tab, v34.LEG_TAB1), tab1, copy.deepcopy(fonte),
        P(v34.P_TREINO),
        v32.paragrafo_figura(doc, img_mod, FIG_TEXTO), v32.paragrafo(leg_fig, LEG_FIG_TEXTO), copy.deepcopy(fonte),
        P(P_TESTE), P(v34.P_GLOBAL), P(v34.P_NOVOS),
        v32.paragrafo(leg_tab, v34.LEG_TAB2), tab2, copy.deepcopy(fonte),
        v32.paragrafo_figura(doc, img_mod, FIGN), v32.paragrafo(leg_fig, LEG_FIGN), copy.deepcopy(fonte),
        P(v34.P_NOVOS_2), P(v34.P_FISICA),
        v32.paragrafo(leg_tab, v34.LEG_TAB3), tab3, copy.deepcopy(fonte),
        P(v34.P_SINTESE),
    ]
    anc = img_antiga
    for el in novos:
        anc.addnext(el)
        anc = el
        ed.inserido(el)
    ed.apagar(h_comp)
    ed.apagar(img_antiga)

    # ---- Apêndice B, Seção B.14
    log.append("== Seção B.14 (Apêndice B)")
    h14 = copy.deepcopy(h_b13)
    for r in [r for r in h14 if r.tag == W_R]:
        h14.remove(r)
    h14.append(v31.Editor._run_novo(next(r for r in h_b13 if r.tag == W_R and texto(r)), TITULO_B14))
    v31.limpar_copia(h14, sem_comentarios=True)
    b14 = [h14, v32.paragrafo(corpo_b, P_B14),
           v32.paragrafo_figura(doc, img_b, FIG16), v32.paragrafo(leg_fig_b, LEG_FIG_B17), copy.deepcopy(fonte_b26),
           v32.paragrafo(leg_tab_b, LEG_TAB_B27), tab27, copy.deepcopy(fonte_b26)]
    anc = fonte_b26
    for el in b14:
        anc.addnext(el)
        anc = el
        ed.inserido(el)

    log.append("== Conclusões")
    anc = h_concl
    for txt in v33.CONCLUSAO:
        p = P(txt)
        anc.addnext(p)
        anc = p
        ed.inserido(p)

    if not marcado:
        assert v24.ids_de_comentario(body) == comentarios, "marca de comentário perdida"
        vis = "\n".join(texto(el) for el in body.iter(W_P))
        assert "Comparação final" not in vis and "(Tabela B.8)" not in vis and vis.count(v33.TITULO) == 1
        for rot in ("Figura B.17 –", "Tabela B.27 –", "Figura 5.6.1 –", "Figura 5.6.2 –", "Tabela 5.6.3 –"):
            assert vis.count(rot) == 1, rot
    return doc, log


def main() -> None:
    for f in (FIG_TEXTO, FIG16, FIGN):
        assert f.exists(), f"rode antes figuras_comparacao_v34.py ({f.name})"
    doc, log = gerar(marcado=True)
    doc.save(MARCADO)
    print(f"gravado: {MARCADO.name}")
    doc, _ = gerar(marcado=False)
    doc.save(LIMPO)
    print(f"gravado: {LIMPO.name}")
    print("\n".join(log))


if __name__ == "__main__":
    main()
