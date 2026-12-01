"""Gera a v34 a partir da `RELATÓRIO FINAL LOP_v32_limpo.docx` (substitui a v33).

Pedido de 19/11/2026 (o usuário não gostou da comparação da v33, com barras e validação cruzada): comparar as
cinco modelagens só nos 16 ensaios, separando treino (13), teste cego (3) e os 16, e nos quatro ensaios novos;
figura com as curvas de todas as modelagens, como a antiga figura comparativa; uma tabela com todas as métricas.
Seção 5.6:
- Tabela 5.6.1: R², RMSE, MAE e erro máximo das cinco modelagens em treino, teste cego, 16 ensaios e ensaios novos;
- Tabela 5.6.2: RMSE de cada modelagem em cada ensaio novo;
- Figura 5.6.1 (4x4, 16 ensaios) e Figura 5.6.2 (2x2, ensaios novos), de `figuras_comparacao_v34.py`;
- Tabela 5.6.3: restrições físicas e como a física entra (mesma da v33);
- texto com discussão física e poucos números.
A Conclusão é a mesma da v33, e a remissão "(Tabela B.8)" da Seção 5.5 também sai aqui.
Métricas: `comparacao_dados_v34.py` (mesma conversão medida para todos; PINN e paralelo pelas tabelas do Apêndice B).

Saídas: `RELATÓRIO FINAL LOP_v34.docx` (alterações controladas, autor "Atualização v34") e `..._v34_limpo.docx`.
Uso: python figuras_comparacao_v34.py && python comparacao_conclusao_v34.py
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
import comparacao_dados_v34 as cd  # noqa: E402
import marcar_grupo_v21 as m  # noqa: E402

DOC_DIR = v24.DOC_DIR
BASE = DOC_DIR / "RELATÓRIO FINAL LOP_v32_limpo.docx"
MARCADO = DOC_DIR / "RELATÓRIO FINAL LOP_v34.docx"
LIMPO = DOC_DIR / "RELATÓRIO FINAL LOP_v34_limpo.docx"
FIG16 = DOC_DIR / "figuras_v34" / "fig_comparacao_4x4_16_ensaios.png"
FIGN = DOC_DIR / "figuras_v34" / "fig_comparacao_2x2_ensaios_novos.png"
W_P, W_TBL, W_R = v24.W_P, v24.W_TBL, v24.W_R
texto = v24.texto
v31.AUTOR, v31.DATA = "Atualização v34", "2026-11-19T21:00:00Z"

P_ABERTURA = (
    "Esta seção compara as cinco modelagens nos 16 ensaios de Bortot Coelho (2017), separando os 13 ensaios de "
    "treino, os três de teste cego e o conjunto completo, e nos quatro ensaios novos. As métricas foram calculadas "
    "com a mesma conversão medida para todos os modelos e, para a PINN e o híbrido paralelo, com os valores previstos "
    "em cada instante de amostragem apresentados no Apêndice B. A Tabela 5.6.1 reúne as métricas, e as Figuras 5.6.1 "
    "e 5.6.2 apresentam as curvas previstas por todas as modelagens.")
LEG_TAB1 = ("Tabela 5.6.1 – |Desempenho das cinco modelagens na previsão da conversão de zinco nos ensaios de treino, "
            "nos de teste cego, no conjunto dos 16 ensaios e nos quatro ensaios novos: coeficiente de determinação, "
            "RMSE, erro absoluto médio (MAE) e erro máximo")
LEG_FIG16 = ("Figura 5.6.1 – |Conversão de zinco medida e prevista pelas cinco modelagens nos 16 ensaios; o asterisco "
             "indica ensaio de teste cego, e os símbolos da PINN e do híbrido paralelo marcam os valores previstos nos "
             "instantes de amostragem")
P_TREINO = (
    "Nos 13 ensaios de treino, os quatro modelos que utilizam dados reproduziram as medições com erro muito inferior "
    "ao do *white-box*, mas esse resultado mede o ajuste, e não a capacidade de previsão. A ordem entre eles acompanha "
    "a liberdade de cada arquitetura. O *black-box* teve o menor erro porque a rede pode seguir qualquer forma de "
    "curva, inclusive a oscilação das medições em torno do patamar, como no Ensaio 4, o que equivale a reproduzir o "
    "ruído experimental. Nos híbridos paralelo e serial, a curva prevista não pode decrescer nem passar do limite "
    "estequiométrico, e o erro de treino fica próximo da própria dispersão das medições, que no modelo serial é o "
    "mesmo erro obtido com as taxas do problema inverso (Seção A.2). A PINN, em que essas restrições entram como "
    "penalidade, ficou entre os dois casos.")
P_TESTE = (
    "No teste cego, todos os modelos treinados reduziram o erro do *white-box* a cerca de um terço ou menos. O ganho "
    "vem da "
    "correção dos dois desvios discutidos na Seção 5.1, a velocidade inicial nos Ensaios 7 e 14, com ácido mais "
    "concentrado, e o patamar abaixo da conversão completa no Ensaio 8, com η = 1,0, que a Figura 5.6.1 mostra também "
    "nos Ensaios 6, 9 e 10, de treino. Nesses ensaios, as curvas das quatro modelagens treinadas praticamente se "
    "sobrepõem, e as diferenças entre elas são pequenas diante da dispersão das medições, que oscilam até 0,03 em "
    "torno do patamar, além de obtidas em apenas 21 pontos, de modo que o teste cego não basta para ordená-las. A "
    "exceção é o erro máximo do híbrido paralelo, maior que o dos demais modelos treinados, que ocorre no Ensaio 7 em 0,5 min, já que "
    "a previsão parte do *white-box* e mantém parte da superestimação da velocidade inicial.")
P_GLOBAL = (
    "No conjunto dos 16 ensaios, o coeficiente de determinação dos modelos treinados ficou acima de 0,99, contra "
    "0,87 do *white-box*. Como esse conjunto reúne os 13 ensaios de treino, as suas métricas são dominadas pelo "
    "ajuste e descrevem o desempenho conjunto, e a capacidade de previsão é avaliada pelo teste cego e pelos ensaios "
    "novos.")
LEG_TAB2 = "Tabela 5.6.2 – |RMSE das cinco modelagens em cada ensaio novo (seis pontos por ensaio)"
P_NOVOS = (
    "Nos ensaios novos, as métricas do conjunto dos quatro ensaios são dominadas por E1 e E4, em que as medições "
    "superam o limite estequiométrico em todos os instantes (Seção 5.1), e por isso a Tabela 5.6.2 separa os "
    "ensaios. Em E2 e E3, com excesso de ácido e condições dentro da faixa de treino, todos "
    "os modelos treinados tiveram erro menor que o do *white-box*, que de novo superestimou o patamar em E2 e a "
    "velocidade inicial em E3. Em E1 e E4, um modelo que respeita o balanço de ácido não pode reproduzir as "
    "medições, e a comparação diz mais sobre os dados do que sobre os modelos.")
LEG_FIGN = "Figura 5.6.2 – |Conversão de zinco medida e prevista pelas cinco modelagens nos quatro ensaios novos"
P_NOVOS_2 = (
    "Ainda assim, a Figura 5.6.2 mostra duas fragilidades. Em E4, com η = 0,40, abaixo da faixa de treino, o "
    "*black-box* previu conversões acima do limite e das próprias medições, enquanto os demais modelos ficaram no "
    "limite ou abaixo dele. Em E1, com η = 0,75, a PINN e o modelo serial estabilizaram a conversão abaixo do limite, "
    "pois os níveis de treino vizinhos, 0,5 e 1,0, pertencem a regimes diferentes, um em que a dissolução para com o "
    "esgotamento do ácido e outro em que ela para antes, e a rede interpola entre os dois.")
P_SINTESE = (
    "Em conjunto, a comparação indica que o ganho de precisão em relação ao *white-box* vem dos dados, e todos os "
    "modelos treinados o obtiveram nas condições cobertas pelo treino, com diferenças entre si menores que a "
    "dispersão das medições. O que os distingue é o comportamento físico das curvas e a confiabilidade fora dessas "
    "condições, que dependem de como a física entra em cada modelo. Quando ela é a estrutura do modelo, como nos "
    "híbridos paralelo e serial, as curvas respeitam as restrições físicas, e o erro na validação cruzada por ensaio "
    "(Seções 5.4 e 5.5) foi menor que o do *black-box* e o da PINN. Quando entra apenas como penalidade, como na "
    "PINN, ou não entra, como no *black-box*, o modelo interpola bem, mas não deve ser usado para extrapolar. Por "
    "fim, nenhum dos modelos explica a interrupção da dissolução com ácido disponível na condição η = 1,0, que os "
    "modelos treinados reproduzem a partir das medições, e as suas causas prováveis, discutidas na Seção 5.1, "
    "permanecem fora da descrição física adotada.")
LEG_TAB3 = ("Tabela 5.6.3 – |Atendimento às restrições físicas da Seção 4.1.3 e forma de incorporação da física em "
            "cada modelagem")
P_FISICA = (
    "A Tabela 5.6.3 resume como cada modelo atende às restrições físicas da Seção 4.1.3. O *white-box* e os híbridos "
    "paralelo e serial as satisfazem por construção, enquanto a PINN as atende apenas de forma aproximada e nas "
    "condições com pontos de colocação, e o *black-box* não as atende. O modelo serial fornece ainda, de forma "
    "coerente com a conversão prevista, a retração das partículas e a concentração de ácido ao longo do tempo, pois "
    "ambas resultam dos mesmos balanços que calculam a conversão.")

GRUPOS = [("Treino", "Ensaios de treino (13 ensaios, 91 pontos)"),
          ("Teste cego", "Ensaios de teste cego (Ensaios 7, 8 e 14; 21 pontos)"),
          ("Global", "Todos os 16 ensaios (112 pontos)"),
          ("Ensaios novos", "Ensaios novos (E1 a E4; 24 pontos)")]


def nome_modelo(n: str) -> str:
    return {"White-box": "*White-box*", "Black-box": "*Black-box*"}.get(n, n)


def linhas_tab1(tc) -> tuple[list, list[int]]:
    num, linhas, grupos = v32.num, [], []
    for chave, rotulo in GRUPOS:
        grupos.append(len(linhas))
        linhas.append([rotulo, "", "", "", ""])
        for _, r in tc[tc["conjunto"] == chave].iterrows():
            linhas.append([nome_modelo(r["modelo"]), num(r["R2"]), num(r["RMSE"]), num(r["MAE"]), num(r["Emax"])])
    return linhas, grupos


def linhas_tab2(tn) -> list:
    out = []
    for k in cd.ORDEM:
        s = tn[tn["modelo"] == cd.NOMES[k]].set_index("ensaio")
        out.append([nome_modelo(cd.NOMES[k])] + [v32.num(s.loc[e, "RMSE"]) for e in cd.NOVOS])
    return out


def mesclar_grupos(tb, idx_grupos: list[int], n_cab: int, larguras: list[int]) -> None:
    """Linhas de grupo: uma célula só, em itálico e alinhada à esquerda."""
    trs = tb.findall(qn("w:tr"))
    for i in idx_grupos:
        tr = trs[n_cab + i]
        tcs = tr.findall(qn("w:tc"))
        for tc in tcs[1:]:
            tr.remove(tc)
        tc = tcs[0]
        tcpr = tc.find(qn("w:tcPr"))
        tcpr.find(qn("w:tcW")).set(qn("w:w"), str(sum(larguras)))
        tcpr.find(qn("w:tcW")).addnext(etree.Element(qn("w:gridSpan"), {qn("w:val"): str(len(larguras))}))
        p = tc.find(W_P)
        jc = p.find(qn("w:pPr")).find(qn("w:jc"))
        if jc is not None:
            jc.set(qn("w:val"), "left")
        for r in p.iter(W_R):
            rpr = r.find(qn("w:rPr"))
            for tag in (qn("w:i"), qn("w:iCs")):
                rpr.insert(0, etree.Element(tag, {qn("w:val"): "1"}))


def gerar(marcado: bool) -> tuple:
    log: list[str] = []
    ed = v31.Editor(marcado, log)
    ed.rid = 940000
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

    log.append("== Seção 5.5")
    ed.trocar(unico(lambda s: s.startswith("Como o teste cego contém apenas três ensaios, a capacidade de previsão foi "
                                           "avaliada também pela validação cruzada por ensaio (Seções 4.6.3"), "VC 5.5"),
              " (Tabela B.8)", "")

    # ---- tabelas
    p16, pn = cd.pontos()
    tc, tn = cd.tabela_conjuntos(p16, pn), cd.tabela_novos(pn)
    larg1 = [2600, 1500, 1500, 1500, 1700]
    lin1, grp1 = linhas_tab1(tc)
    tab1 = v33.tabela(tab_mod, larg1, [[("Modelo", 1, None), ("R²", 1, None), ("RMSE", 1, None), ("MAE", 1, None),
                                        ("Erro máximo", 1, None)]], lin1)
    mesclar_grupos(tab1, grp1, 1, larg1)
    larg2 = [2600, 1550, 1550, 1550, 1550]
    tab2 = v33.tabela(tab_mod, larg2, [[("Modelo", 1, None), ("E1", 1, None), ("E2", 1, None), ("E3", 1, None),
                                        ("E4", 1, None)]], linhas_tab2(tn))
    tab3 = v33.tabela(tab_mod, [1500, 1650, 1650, 1300, 2750],
                      [[("Modelo", 1, None), ("Condição inicial *X*(0) = 0", 1, None),
                        ("Conversão não decrescente", 1, None), ("Limite min(1; η)", 1, None),
                        ("Como a física entra no modelo", 1, None)]], v33.TAB2)

    # ---- Seção 5.6
    log.append("== Seção 5.6 (comparação entre as modelagens)")
    h_novo = copy.deepcopy(h_serial)
    for r in [r for r in h_novo if r.tag == W_R]:
        h_novo.remove(r)
    h_novo.append(v31.Editor._run_novo(next(r for r in h_serial if r.tag == W_R and texto(r)), v33.TITULO))
    P = lambda t: v32.paragrafo(corpo, t)  # noqa: E731
    novos = [
        h_novo, P(P_ABERTURA),
        v32.paragrafo(leg_tab, LEG_TAB1), tab1, copy.deepcopy(fonte),
        P(P_TREINO),
        v32.paragrafo_figura(doc, img_mod, FIG16), v32.paragrafo(leg_fig, LEG_FIG16), copy.deepcopy(fonte),
        P(P_TESTE), P(P_GLOBAL), P(P_NOVOS),
        v32.paragrafo(leg_tab, LEG_TAB2), tab2, copy.deepcopy(fonte),
        v32.paragrafo_figura(doc, img_mod, FIGN), v32.paragrafo(leg_fig, LEG_FIGN), copy.deepcopy(fonte),
        P(P_NOVOS_2), P(P_FISICA),
        v32.paragrafo(leg_tab, LEG_TAB3), tab3, copy.deepcopy(fonte),
        P(P_SINTESE),
    ]
    anc = img_antiga
    for el in novos:
        anc.addnext(el)
        anc = el
        ed.inserido(el)
    ed.apagar(h_comp)
    ed.apagar(img_antiga)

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
    return doc, log, tc, tn


def main() -> None:
    assert FIG16.exists() and FIGN.exists(), "rode antes figuras_comparacao_v34.py"
    doc, log, tc, tn = gerar(marcado=True)
    doc.save(MARCADO)
    print(f"gravado: {MARCADO.name}")
    doc, *_ = gerar(marcado=False)
    doc.save(LIMPO)
    print(f"gravado: {LIMPO.name}")
    print("\n".join(log))
    for linha in linhas_tab1(tc)[0] + linhas_tab2(tn):
        print("  ", " | ".join(linha))


if __name__ == "__main__":
    main()
