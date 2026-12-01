"""Gera a v33 a partir da `RELATÓRIO FINAL LOP_v32_limpo.docx` (GRUPO-8 + Apêndice B no padrão novo).

Pedido de 19/11/2026: escrever a parte final dos Resultados, a comparação entre as cinco modelagens, e a
Conclusão. O que entra:
- Seção 5.6 "Comparação entre as modelagens" no lugar do título provisório "Comparação final" e da figura antiga
  (comparativo 4x4 de 11/11, com "White-box do Fabrício" e erros em p.p.): Tabela 5.6.1 (métricas comuns no teste
  cego, validação cruzada e ensaios novos), Figura 5.6.1 (`figura_comparacao_v33.py`), Tabela 5.6.2 (restrições
  físicas e forma de incorporar a física) e discussão física, com poucos números no texto (pedido do Rodrigo, 14/11);
- texto da Conclusão, respondendo aos objetivos específicos e ao geral, com sugestões de continuidade;
- na Seção 5.5, sai a remissão "(Tabela B.8)" da validação cruzada: a coluna saiu na v32 e B.8 agora é outra tabela.
Números: os publicados nas tabelas e no texto das Seções 5.1 a 5.5 (ver DADOS em `figura_comparacao_v33.py`).

Saídas: `RELATÓRIO FINAL LOP_v33.docx` (alterações controladas, autor "Atualização v33") e `..._v33_limpo.docx`.
Uso: python figura_comparacao_v33.py && python comparacao_conclusao_v33.py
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
import figura_comparacao_v33 as fc  # noqa: E402
import marcar_grupo_v21 as m  # noqa: E402

DOC_DIR = v24.DOC_DIR
BASE = DOC_DIR / "RELATÓRIO FINAL LOP_v32_limpo.docx"
MARCADO = DOC_DIR / "RELATÓRIO FINAL LOP_v33.docx"
LIMPO = DOC_DIR / "RELATÓRIO FINAL LOP_v33_limpo.docx"
FIGURA = DOC_DIR / "figuras_v33" / "fig_comparacao_rmse.png"
W_P, W_TBL, W_R, W_T = v24.W_P, v24.W_TBL, v24.W_R, v24.W_T
texto = v24.texto
v31.AUTOR, v31.DATA = "Atualização v33", "2026-11-19T18:00:00Z"
SIM, NAO = "Sim", "Não"

# ------------------------------------------------------------------------------------------------- textos
# *x* = itálico; "Rótulo – |texto" = rótulo em negrito (legendas)
TITULO = "COMPARAÇÃO ENTRE AS MODELAGENS"

P_ABERTURA = (
    "Esta seção compara as cinco modelagens nos mesmos critérios das seções anteriores, isto é, o teste cego "
    "(Ensaios 7, 8 e 14), a validação cruzada por ensaio, com as mesmas quatro dobras dos 13 ensaios de treino, e os "
    "quatro ensaios novos. A Tabela 5.6.1 reúne as métricas e a Figura 5.6.1 resume o RMSE de cada modelo nesses "
    "conjuntos. Como o *white-box* não passa por treinamento, a sua coluna de validação cruzada traz o erro nos "
    "próprios 13 ensaios de treino. Na PINN, esse erro corresponde a três sementes e, nos demais modelos, a dez.")
LEG_TAB1 = ("Tabela 5.6.1 – |Desempenho das cinco modelagens no teste cego, na validação cruzada por ensaio e nos "
            "ensaios novos; nos ensaios novos, RMSE dos dois ensaios em conjunto (12 pontos)")
LEG_FIG = ("Figura 5.6.1 – |RMSE das cinco modelagens no teste cego, na validação cruzada por ensaio e nos ensaios "
           "novos")
P_TESTE = (
    "No teste cego, os quatro modelos que utilizam dados reduziram o erro do *white-box* a um terço ou menos, e as "
    "diferenças entre eles são pequenas. Nos ensaios limitados pelo ácido, as medições oscilam até 0,03 em torno do "
    "patamar, como no Ensaio 4, de modo que diferenças de poucos milésimos no RMSE, obtidas em apenas 21 pontos, não "
    "bastam para ordenar os modelos. O ganho tem a mesma origem em todos eles, a correção dos dois desvios do "
    "*white-box* discutidos na Seção 5.1, que são a velocidade inicial nos ensaios com ácido mais concentrado e o "
    "patamar abaixo da conversão completa na condição η = 1,0.")
P_VC = (
    "A validação cruzada, por sua vez, separa os modelos, pois retira das dobras também os vértices do planejamento, e "
    "cada ensaio passa a ser previsto sem as condições vizinhas. Nesse caso, a ordem acompanha o papel da física em "
    "cada arquitetura. Os dois híbridos em que a física é a estrutura do modelo tiveram os menores erros. No paralelo, "
    "a previsão parte do *white-box*, e a correção do processo gaussiano, longe dos dados de treino, tende ao seu "
    "valor médio, de modo que o modelo recai na descrição física. No serial, a rede fornece apenas a taxa de "
    "retração, e os balanços populacional e de ácido garantem que a curva parta de zero, não decresça e respeite o "
    "limite estequiométrico, ainda que a taxa prevista tenha erro. Já no *black-box* e na PINN, a rede fornece a "
    "própria conversão, e nada impede curvas fisicamente impossíveis fora da região coberta pelos dados, como as "
    "conversões acima de 1 previstas pela PINN quando o Ensaio 2 ficou fora do treino (Seção 5.3). Com a física "
    "apenas como penalidade, a PINN teve na validação cruzada o mesmo erro do *white-box*, e o *black-box* ficou "
    "entre os dois grupos.")
P_NOVOS = (
    "Nos ensaios novos, E2 e E3 têm excesso de ácido e condições dentro da faixa de treino, e os quatro modelos "
    "treinados tiveram erro bem menor que o do *white-box*, que de novo superestimou o patamar em E2 e a velocidade "
    "inicial em E3. Em E1 e E4, as medições superam o limite estequiométrico em todos os instantes (Seção 5.1), e os "
    "modelos que respeitam o balanço de ácido não podem reproduzi-las. Por isso, o *white-box*, que atinge "
    "exatamente o limite, teve o menor erro nesses dois ensaios, e a comparação ali diz mais sobre os dados do que "
    "sobre os modelos. Ainda assim, esses ensaios mostram duas fragilidades. Em E4, com η = 0,40, abaixo da faixa de "
    "treino, o *black-box* previu conversões acima do limite e das próprias medições, enquanto os modelos com "
    "restrição física ficaram no limite ou abaixo dele. Em E1, com η = 0,75, a PINN e o modelo serial estabilizaram "
    "a conversão abaixo do limite de 0,75, pois os níveis de treino vizinhos, 0,5 e 1,0, pertencem a regimes "
    "diferentes, um em que a dissolução para com o esgotamento do ácido e outro em que ela para antes, e a rede "
    "interpola entre os dois sem informação sobre qual deles vale na nova condição.")
P_FISICA = (
    "A Tabela 5.6.2 resume como cada modelo atende às restrições físicas da Seção 4.1.3. O *white-box* e os híbridos "
    "paralelo e serial as satisfazem por construção, enquanto a PINN as atende apenas de forma aproximada e nas "
    "condições com pontos de colocação, e o *black-box* não as atende. O modelo serial fornece ainda, de forma "
    "coerente com a conversão prevista, a retração das partículas e a concentração de ácido ao longo do tempo, pois "
    "ambas resultam dos mesmos balanços que calculam a conversão.")
LEG_TAB2 = ("Tabela 5.6.2 – |Atendimento às restrições físicas da Seção 4.1.3 e forma de incorporação da física em "
            "cada modelagem")
P_SINTESE = (
    "Em conjunto, os resultados indicam que o ganho de precisão vem dos dados, e todos os modelos treinados o "
    "obtiveram dentro da faixa ensaiada, enquanto a confiabilidade fora dela depende de como a física entra no "
    "modelo. Quando ela é a estrutura do modelo, como nos híbridos paralelo e serial, o erro no teste cego próximo ao "
    "do *black-box* vem acompanhado de erro menor na validação cruzada e de curvas fisicamente coerentes em todas as "
    "condições avaliadas. Entre os dois, o paralelo teve o menor erro na validação cruzada, e o serial, o menor erro "
    "máximo no teste cego, além de estimar a taxa de retração, grandeza física que o problema inverso extrai dos "
    "dados. Quando a física entra apenas como penalidade, como na PINN, ou não entra, como no *black-box*, o modelo "
    "interpola bem, mas não deve ser usado para extrapolar. Por fim, nenhum dos modelos explica a interrupção da "
    "dissolução com ácido disponível na condição η = 1,0, que os modelos treinados reproduzem a partir das "
    "medições, e as suas causas prováveis, discutidas na Seção 5.1, permanecem fora da descrição física adotada.")

CONCLUSAO = [
    "Este trabalho desenvolveu e avaliou três modelos híbridos para a lixiviação atmosférica do ustulado de zinco em "
    "reator batelada, uma rede neural informada pela física (PINN), um processo gaussiano em arquitetura paralela "
    "cooperativa e uma rede neural em arquitetura serial, e os comparou aos modelos fenomenológico (*white-box*) e "
    "puramente orientado a dados (*black-box*), com base nos 16 ensaios de Bortot Coelho (2017) e em quatro ensaios "
    "novos realizados pelo grupo.",
    "O modelo fenomenológico de balanço populacional, resolvido pelo método das características e sem nenhum "
    "parâmetro ajustado às curvas cinéticas, reproduziu o formato das curvas e o patamar dos ensaios limitados pelo "
    "ácido e serviu como linha de base. Os seus desvios são sistemáticos e têm origem identificável. O primeiro é a "
    "superestimação da velocidade inicial nos ensaios com ácido mais concentrado, atribuída à extrapolação da lei "
    "cinética para concentrações muito acima daquelas em que a constante cinética foi determinada. O segundo, de "
    "maior magnitude, é a superestimação do patamar nas condições com razão molar próxima de 1, em que a dissolução "
    "cessa com ácido ainda disponível, comportamento que a lei cinética não representa.",
    "Os quatro ensaios novos ampliaram a validação externa. Em E2 e E3, com excesso de ácido, os resultados foram "
    "coerentes com os do planejamento original e confirmaram os desvios do *white-box*. Em E1 e E4, a conversão "
    "medida superou o limite estequiométrico em todos os instantes, o que indica erro experimental, possivelmente no "
    "fator de diluição ou na concentração real do ácido, e recomenda a repetição desses ensaios antes de qualquer uso "
    "no treinamento.",
    "O modelo *black-box* mostrou que os dados contêm a informação que falta à lei cinética, com erro baixo no teste "
    "cego. Sem restrições físicas, porém, previu recuos da conversão e valores acima do limite estequiométrico, "
    "variou entre as redes do comitê e, abaixo da faixa de razão molar do treino, repetiu o patamar aprendido em vez "
    "de reconhecer o esgotamento do ácido.",
    "A PINN teve o menor erro no teste cego, mas a lei cinética, imposta apenas como penalidade, cede às medições no "
    "patamar e não é cobrada fora dos pontos de colocação, de modo que, sem os vértices do planejamento no treino, a "
    "rede previu conversões acima de 1. O modelo é adequado à interpolação dentro da faixa de treino, mas não à "
    "extrapolação.",
    "O híbrido paralelo, em que o processo gaussiano corrige o resíduo do *white-box*, teve o menor erro na "
    "validação cruzada e atendeu às restrições físicas por meio do acoplador físico. A correção, no entanto, perde "
    "validade abaixo da faixa de razão molar do treino, como em E4.",
    "No híbrido serial, a rede estima apenas a taxa de retração das partículas, obtida dos dados por problema "
    "inverso, e os balanços populacional e de ácido calculam a conversão. Com isso, as restrições físicas são "
    "satisfeitas pela própria arquitetura, o erro na validação cruzada foi menor que o do *black-box* e as redes do "
    "comitê divergiram muito menos entre si. A sua limitação está na forma como a taxa é aprendida, em função das "
    "condições iniciais e do tempo, e não do estado do sistema em cada instante, o que explica a dificuldade em "
    "condições entre regimes, como E1.",
    "Quanto ao objetivo geral, os modelos híbridos superaram o *white-box* nas condições em que ele apresenta desvio "
    "sistemático, e aqueles em que a física constitui a estrutura do modelo, o paralelo e o serial, mantiveram a "
    "coerência física que falta ao *black-box*, com menor erro fora dos ensaios de treino. Nenhum deles, contudo, "
    "explica a interrupção da dissolução com ácido disponível, que é reproduzida a partir das medições.",
    "Como continuidade, sugerem-se a repetição dos ensaios E1 e E4 e a realização de ensaios com razão molar entre "
    "0,5 e 1,0 e em outras temperaturas; a determinação da constante cinética e da ordem de reação na faixa de "
    "concentração de ácido estudada; a investigação experimental das causas da interrupção da dissolução na "
    "condição η = 1,0; no modelo serial, o uso da concentração de ácido e da conversão em cada instante como "
    "entradas da rede; e, na PINN, a distribuição de pontos de colocação em todo o domínio de interesse, inclusive "
    "fora das condições de treino.",
]


# ------------------------------------------------------------------------------------------------- tabelas
def _bordas(tc, top: bool, bottom: bool) -> None:
    b = tc.find(qn("w:tcPr")).find(qn("w:tcBorders"))
    for lado, ligado in (("top", top), ("bottom", bottom)):
        el = b.find(qn(f"w:{lado}"))
        el.set(qn("w:val"), "single" if ligado else "nil")
        el.set(qn("w:sz"), "5" if ligado else "0")


def _celula(modelo_tc, marcado: str, negrito: bool, largura: int, span: int = 1, vmerge: str | None = None,
            top: bool = False, bottom: bool = False):
    tc = copy.deepcopy(modelo_tc)
    tcpr = tc.find(qn("w:tcPr"))
    for x in list(tcpr):
        if x.tag in (qn("w:tcW"), qn("w:gridSpan"), qn("w:vMerge")):
            tcpr.remove(x)
    novos = [etree.Element(qn("w:tcW"), {qn("w:w"): str(largura), qn("w:type"): "dxa"})]
    if span > 1:
        novos.append(etree.Element(qn("w:gridSpan"), {qn("w:val"): str(span)}))
    if vmerge:
        novos.append(etree.Element(qn("w:vMerge"), {qn("w:val"): vmerge} if vmerge == "restart" else {}))
    for i, el in enumerate(novos):
        tcpr.insert(i, el)
    _bordas(tc, top, bottom)
    p = tc.find(W_P)
    run_modelo = next(p.iter(W_R))
    for r in [r for r in p if r.tag == W_R]:
        p.remove(r)
    for k, s in enumerate(marcado.split("*")):
        if not s:
            continue
        r = copy.deepcopy(run_modelo)
        for x in list(r):
            if x.tag != qn("w:rPr"):
                r.remove(x)
        rpr = r.find(qn("w:rPr"))
        for x in list(rpr):
            if x.tag in (qn("w:b"), qn("w:bCs"), qn("w:i"), qn("w:iCs"), qn("w:vertAlign")):
                rpr.remove(x)
        for tag, on in ((qn("w:b"), negrito), (qn("w:bCs"), negrito), (qn("w:i"), k % 2 == 1), (qn("w:iCs"), k % 2 == 1)):
            if on:
                rpr.insert(0, etree.Element(tag, {qn("w:val"): "1"}))
        t = etree.SubElement(r, W_T)
        t.text = s
        t.set(v31.XML_SPACE, "preserve")
        p.append(r)
    return tc


def tabela(modelo_tbl, larguras: list[int], cabecalho: list[list[tuple]], corpo: list[list[str]]):
    """Tabela no visual das do apêndice (três linhas horizontais). cabecalho: linhas de (texto, span, vmerge)."""
    tb = copy.deepcopy(modelo_tbl)
    v31.limpar_copia(tb, sem_comentarios=True)
    trs = tb.findall(qn("w:tr"))
    tc_cab, tc_corpo = trs[0].find(qn("w:tc")), trs[1].find(qn("w:tc"))
    tr_cab, tr_corpo = copy.deepcopy(trs[0]), copy.deepcopy(trs[1])
    for tr in trs:
        tb.remove(tr)
    for x in tr_cab.findall(qn("w:tc")) + tr_corpo.findall(qn("w:tc")):
        x.getparent().remove(x)
    tblpr = tb.find(qn("w:tblPr"))
    tblpr.find(qn("w:tblW")).set(qn("w:w"), str(sum(larguras)))
    grid = tb.find(qn("w:tblGrid"))
    for x in list(grid):
        grid.remove(x)
    for w in larguras:
        etree.SubElement(grid, qn("w:gridCol"), {qn("w:w"): str(w)})
    n_cab = len(cabecalho)
    for i, linha in enumerate(cabecalho):
        tr = copy.deepcopy(tr_cab)
        col = 0
        for txt, span, vm in linha:
            larg = sum(larguras[col:col + span])
            ultima = i == n_cab - 1
            if vm == "restart":
                top, bottom = i == 0, False
            elif vm == "continue":
                top, bottom = False, True
            else:
                top, bottom = i == 0, ultima or span > 1 or n_cab == 1
            tr.append(_celula(tc_cab, txt, True, larg, span, vm, top, bottom))
            col += span
        tb.append(tr)
    for j, linha in enumerate(corpo):
        tr = copy.deepcopy(tr_corpo)
        for txt, larg in zip(linha, larguras):
            tr.append(_celula(tc_corpo, txt, False, larg, bottom=j == len(corpo) - 1))
        tb.append(tr)
    return tb


def dados_tab1() -> list[list[str]]:
    num = v32.num
    linhas = []
    for k, d in fc.DADOS.items():
        r2, rmse, mae, emax = d["cego"]
        e1, e2, e3, e4 = d["novos"]
        nome = {"novo": "*White-box*", "puro": "*Black-box*"}.get(k, fc.NOMES[k])
        linhas.append([nome, num(r2), num(rmse), num(mae), num(emax), num(d["vc"]), num(fc.rmse_par(e2, e3)),
                       num(fc.rmse_par(e1, e4))])
    return linhas


TAB2 = [
    ["*White-box*", SIM, SIM, SIM, "Lei cinética e balanços populacional e de ácido"],
    ["*Black-box*", "Não (curva a partir de 0,5 min)", NAO, NAO, "Não incorporada"],
    ["PINN", "Não (curva a partir de 0,5 min)", "Aproximada, por penalização", "Não imposto",
     "Penalidade na função de perda, nos pontos de colocação"],
    ["Híbrido paralelo", SIM, SIM, SIM, "*White-box* corrigido pelo processo gaussiano, com acoplador físico"],
    ["Híbrido serial", SIM, SIM, SIM, "Balanços populacional e de ácido; a rede estima a taxa de retração"],
]


# ------------------------------------------------------------------------------------------------- principal
def gerar(marcado: bool) -> tuple:
    log: list[str] = []
    ed = v31.Editor(marcado, log)
    ed.rid = 930000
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
    h_serial = [el for el in G[i_res:] if T(el) == "MODELAGEM HÍBRIDA SERIAL"]   # o de Métodos também existe
    assert len(h_serial) == 1
    h_serial = h_serial[0]
    h_comp = unico(lambda s: s == "Comparação final", "título comparação")
    h_concl = unico(lambda s: s == "CONCLUSÕES", "título conclusões")
    img_antiga = h_comp.getnext()
    assert img_antiga.find(".//" + qn("w:drawing")) is not None
    # modelos de formatação, todos da Seção 5.5 (serial) ou do Apêndice B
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

    # ---- Seção 5.5: remissão que ficou sem objeto na v32
    log.append("== Seção 5.5")
    ed.trocar(unico(lambda s: s.startswith("Como o teste cego contém apenas três ensaios, a capacidade de previsão foi "
                                           "avaliada também pela validação cruzada por ensaio (Seções 4.6.3"), "VC 5.5"),
              " (Tabela B.8)", "")

    # ---- Seção 5.6
    log.append("== Seção 5.6 (comparação entre as modelagens)")
    h_novo = copy.deepcopy(h_serial)
    for r in [r for r in h_novo if r.tag == W_R]:
        h_novo.remove(r)
    h_novo.append(v31.Editor._run_novo(next(r for r in h_serial if r.tag == W_R and texto(r)), TITULO))
    tab1 = tabela(tab_mod, [1700, 900, 900, 900, 1050, 1200, 1100, 1100],
                  [[("Modelo", 1, "restart"), ("Teste cego (Ensaios 7, 8 e 14)", 4, None),
                    ("Validação cruzada", 1, None), ("Ensaios novos (RMSE)", 2, None)],
                   [("", 1, "continue"), ("R²", 1, None), ("RMSE", 1, None), ("MAE", 1, None),
                    ("Erro máximo", 1, None), ("RMSE", 1, None), ("E2 e E3", 1, None), ("E1 e E4", 1, None)]],
                  dados_tab1())
    tab2 = tabela(tab_mod, [1500, 1650, 1650, 1300, 2750],
                  [[("Modelo", 1, None), ("Condição inicial *X*(0) = 0", 1, None), ("Conversão não decrescente", 1, None),
                    ("Limite min(1; η)", 1, None), ("Como a física entra no modelo", 1, None)]],
                  TAB2)
    novos = [
        h_novo,
        v32.paragrafo(corpo, P_ABERTURA),
        v32.paragrafo(leg_tab, LEG_TAB1), tab1, copy.deepcopy(fonte),
        v32.paragrafo_figura(doc, img_mod, FIGURA), v32.paragrafo(leg_fig, LEG_FIG), copy.deepcopy(fonte),
        v32.paragrafo(corpo, P_TESTE),
        v32.paragrafo(corpo, P_VC),
        v32.paragrafo(corpo, P_NOVOS),
        v32.paragrafo(corpo, P_FISICA),
        v32.paragrafo(leg_tab, LEG_TAB2), tab2, copy.deepcopy(fonte),
        v32.paragrafo(corpo, P_SINTESE),
    ]
    anc = img_antiga
    for el in novos:
        anc.addnext(el)
        anc = el
        ed.inserido(el)
    ed.apagar(h_comp)
    ed.apagar(img_antiga)

    # ---- Conclusões
    log.append("== Conclusões")
    anc = h_concl
    for txt in CONCLUSAO:
        p = v32.paragrafo(corpo, txt)
        anc.addnext(p)
        anc = p
        ed.inserido(p)

    if not marcado:
        assert v24.ids_de_comentario(body) == comentarios, "marca de comentário perdida"
        vis = "\n".join(texto(el) for el in body.iter(W_P))
        assert "Comparação final" not in vis and "(Tabela B.8)" not in vis
        assert vis.count(TITULO) == 1
    return doc, log


def main() -> None:
    assert FIGURA.exists(), "rode antes figura_comparacao_v33.py"
    doc, log = gerar(marcado=True)
    doc.save(MARCADO)
    print(f"gravado: {MARCADO.name}")
    doc, _ = gerar(marcado=False)
    doc.save(LIMPO)
    print(f"gravado: {LIMPO.name}")
    print("\n".join(log))
    print("\nTabela 5.6.1:")
    for linha in dados_tab1():
        print("  ", " | ".join(linha))


if __name__ == "__main__":
    main()
