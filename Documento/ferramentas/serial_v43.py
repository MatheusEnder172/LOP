"""Gera a v43 a partir da `RELATÓRIO FINAL LOP_GRUPO 14.docx` (que não é alterada), mexendo só no híbrido serial.

Pedido de 28/11/2026: a parte do usuário passa a ser apenas o modelo híbrido serial. Nas demais partes os problemas
são só apontados (lista `Documento/revisao_GRUPO14_achados.md`), não corrigidos. Por isso a v43 não parte da v42:

1. Das correções de física e frases da v42 (`fisica_frases_v42.py`), entram só as que caem nas partes do serial:
   Métodos 4.5, Resultados 5.4, Apêndice A e Apêndice B.5/B.6.
2. Métricas do serial na convenção da Seção 4.1.4 (instante inicial como t = 10⁻⁶ min, X = 0), decidida em 26/11 e
   confirmada em 28/11. A GRUPO 12 tinha trazido de volta a versão antiga do Apêndice A.8/A.9 (só t > 0, com MAE):
   o parágrafo das métricas, o primeiro parágrafo da A.9, a Tabela A.12 (legenda e tabela) e a Tabela A.13 voltam a
   ser os da v41; os números citados em texto (0,020 contra 0,015; 24 pontos) e o painel (b) da Figura A.12
   (`figuras_metodologia/figura_a12_v43.py`) acompanham.
3. Legendas da Tabela B.10 (serial) e da B.12: o número de pontos passa a dizer o que foi calculado (oito e sete
   pontos, com o instante inicial).

4. Coerência interna do serial (pedido de 28/11, noite): nomes "Configuração de referência (v1)" e "Modelo final"
   nas Tabelas A.12/A.13 e no texto da A.9 (como nas Figuras A.11 e A.12), teto da reconstrução também na
   convenção com o instante inicial (A.2), frase do critério da validação cruzada só com t > 0 (A.7), penalizações
   do problema inverso descritas pelo tamanho real (A.1), remissão da qualidade da reconstrução (4.5) e a frase do
   trecho de 0,25 a 2 min da entrada logarítmica (4.5).
5. Diagramação e referências do serial (28/11, noite): saem as quatro equações soltas no fim do parágrafo
   "Com δ1 = ν(t1)t1…" (resto de uma frase apagada, que aparecia como letras soltas no pé da página e como "A0" no
   começo da seguinte); os somatórios do serial ganham o corpo (m:e) que faltava e os índices vazios deixam de
   aparecer, o que tira as caixinhas pontilhadas (só nas equações do serial; as das outras partes ficam apontadas);
   entram na lista as referências citadas no serial que faltavam (Bachlechner et al., 2021; Hansen; Salamon, 1990).
   As correções de estrutura das equações não são marcadas como alteração (não mudam o texto); as referências sim.
   Também sai a fonte "Gungsuh" que o grupo deixou em trechos do serial (aparecia como fonte de largura fixa).
6. Apêndice A refeito com o instante inicial (pedido de 28/11, fim da noite): texto e Tabela A.4 da reconstrução,
   Tabela A.7, critério da validação cruzada (A.7, Equação 4.XX.22 e o parágrafo seguinte em 4.5), valores da
   seleção (0,0305 e 0,0340) e Figuras A.3, A.8 e A.12 (`figuras_metodologia/figuras_apendice_a_v45.py`).

Texto novo em vermelho (tudo fora de Métodos), salvo o que entra em 4.5, na cor normal.
Saídas: `RELATÓRIO FINAL LOP_v43.docx` (alterações controladas, autor "Revisão v43") e `..._v43_limpo.docx`.
Uso: python serial_v43.py
"""

from __future__ import annotations

import copy
import re
import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apendice_b_v31 as v31  # noqa: E402
import fisica_frases_v42 as v42  # noqa: E402
import serial_t0_docx_v39 as v39  # noqa: E402
from docx_utils import COR_FORA_METODOS, definir_cor, pintar  # noqa: E402
from lxml import etree  # noqa: E402

M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
M_ = "{" + M_NS + "}"
# Apêndice E (pedido de 29/11): linhas do serial nas Tabelas E.1 e E.2, segundo o Guia de IA da UFMG.
# O que o usuário ainda vai confirmar fica entre colchetes. Proposta em `Documento/apendice_E_serial_proposta.md`.
E1_LINHA = ["Antigravity [modelo a confirmar]", "Google", "set. 2026", "Matheus Henrique Borba Póvoas"]
E2_LINHAS = [
    ["Híbrido serial: base teórica", "Antigravity",
     "Organizar a fundamentação do modelo e planejar as etapas.",
     "Resumiu a dissertação de Bortot Coelho (2017), redigiu notas sobre o problema inverso e propôs um plano de "
     "etapas.",
     "Leitura das fontes originais e conferência das equações; definição do escopo e das etapas."],
    ["Híbrido serial: código", "Claude Code (Claude Opus 5.5)",
     "Implementar o problema inverso, a rede neural e o acoplamento ao balanço populacional.",
     "Gerou o código do problema inverso, da rede neural, da validação cruzada, da busca de hiperparâmetros, do "
     "comitê e do acoplamento; executou os testes e registrou cada etapa no diário do projeto.",
     "Definição da grandeza prevista, da forma da taxa, das penalizações, da partição e do critério de escolha; "
     "decisões sobre a monotonia da taxa e o modelo final; verificação do código e dos resultados."],
    ["Híbrido serial: figuras e tabelas", "Claude Code",
     "Gerar figuras e tabelas com os números lidos das saídas do código.",
     "Gerou os scripts dos gráficos, dos esquemas da metodologia e das tabelas dos Apêndices A e B.",
     "Definição do conteúdo, do padrão e da notação de cada figura; conferência dos números."],
    ["Híbrido serial: texto e revisão", "Claude Code",
     "Apoiar a redação das seções do serial e revisar a consistência do documento.",
     "Redigiu versões preliminares das Seções 4.5 e 5.4 e do Apêndice A, a partir das decisões e dos resultados dos "
     "autores; na revisão final, apontou erros e inconsistências.",
     "Definição do conteúdo; revisão, cortes e reescrita do texto; [a confirmar: conferência das referências nas "
     "fontes originais]; aceitação ou recusa de cada alteração sugerida."],
]
E2_NOTA = ("Os comandos (prompts) e o registro de cada sessão de trabalho do modelo híbrido serial estão no diário do "
           "projeto (DEVLOG.md) e nos arquivos de instrução do repositório do código [a confirmar se o grupo cita o "
           "repositório], disponíveis mediante solicitação.")

REFERENCIAS = [
    "BACHLECHNER, T.; MAJUMDER, B. P.; MAO, H. H.; COTTRELL, G. W.; McAULEY, J. ReZero is all you need: fast "
    "convergence at large depth. In: CONFERENCE ON UNCERTAINTY IN ARTIFICIAL INTELLIGENCE, 37., 2021, [S. l.]. "
    "Proceedings [...]. [S. l.]: PMLR, 2021. v. 161, p. 1352-1361.",
    "HANSEN, L. K.; SALAMON, P. Neural network ensembles. IEEE Transactions on Pattern Analysis and Machine "
    "Intelligence, v. 12, n. 10, p. 993-1001, 1990.",
]

DOC_DIR = v31.DOC_DIR
BASE = DOC_DIR / "RELATÓRIO FINAL LOP_GRUPO 14.docx"
V41 = DOC_DIR / "RELATÓRIO FINAL LOP_v41_limpo.docx"
MARCADO = DOC_DIR / "RELATÓRIO FINAL LOP_v43.docx"
LIMPO = DOC_DIR / "RELATÓRIO FINAL LOP_v43_limpo.docx"
FIG45 = DOC_DIR / "figuras_v45"
FIG_A12 = FIG45 / "fig_A12_evolucao_do_erro.png"
FIG_A3 = FIG45 / "fig_A3_reconstrucao.png"
FIG_A8 = FIG45 / "fig_A8_avaliacao_configuracao.png"
W_P, W_TBL, W_SDT = qn("w:p"), qn("w:tbl"), qn("w:sdt")
texto = v31.texto
v31.AUTOR, v31.DATA = "Revisão v43", "2026-11-28T21:00:00Z"
Editor = v42.Editor

TROCAS_METRICAS = [
    ("O modelo final foi melhor que a referência nos Ensaios 8 e 14", "com erros de 0,022 contra 0,016",
     "com erros de 0,020 contra 0,015"),
    ("Um ponto de atenção que deve ser analisado", "com apenas três ensaios e 21 pontos",
     "com apenas três ensaios e 24 pontos"),
    ("Figura A.12 – Evolução do erro na conversão", None, ", com o instante inicial incluído (Seção 4.1.4)"),
    ("Tabela B.10 – Métricas do modelo híbrido serial", "(sete pontos por ensaio)",
     "(oito pontos por ensaio, incluído o instante inicial)"),
    ("Tabela B.12 – Métricas do modelo híbrido serial", "(seis pontos por ensaio)",
     "(sete pontos por ensaio, incluído o instante inicial)"),
]

# Parágrafos e tabelas da v41 que substituem os da GRUPO 14 (início do parágrafo, o mesmo nas duas versões).
DA_V41 = [
    "O desempenho do modelo híbrido foi quantificado",
    "O modelo híbrido serial final, formado pelo comitê",
    "Tabela A.12 – Desempenho na conversão de zinco",
]
RENOMEAR = [("indicada como MLP de referência (v1)", "indicada como configuração de referência (v1)"),
            ("MLP de referência (v1)", "Configuração de referência (v1)"),
            ("MLP final (comitê de dez redes)", "Modelo final (comitê de dez redes)"),
            ("MLP final", "Modelo final")]

TROCAS_COERENCIA = [
    # 4.5 (Métodos, cor normal)
    ("Com os parâmetros definidos, calcularam-se", "na Seção 5.XX", "no Apêndice A (Seção A.2)"),
    ("a escala logarítmica dá à rede mais resolução nesse trecho", "em que ocorre a maior parte da conversão",
     "em que a taxa mais cai e a conversão se aproxima do patamar"),
    # Apêndice A (vermelho)
    ("Com os parâmetros ótimos de cada ensaio, a conversão reconstruída",
     "reproduz as sete medições com RMSE entre 0,0047 (Ensaio 2) e 0,0256 (Ensaio 11), e RMSE global de 0,0137 nos "
     "112 pontos e de 0,0142 nos 91 pontos dos 13 ensaios de treino",
     "reproduz as medições, incluído o instante inicial (t = 10⁻⁶ min, Seção 4.1.4), com RMSE entre 0,0044 (Ensaio 2) "
     "e 0,0240 (Ensaio 11), e RMSE global de 0,0128 nos 128 pontos e de 0,0133 nos 104 pontos dos 13 ensaios de "
     "treino"),
    ("Com os parâmetros ótimos de cada ensaio, a conversão reconstruída",
     "Esse valor é o erro mínimo que o modelo híbrido pode ter",
     "Esse valor corresponde, aproximadamente, ao menor erro que o modelo híbrido pode ter"),
    ("Assim, com os pesos adotados, as penalizações",
     "as penalizações têm efeito secundário em relação ao ajuste aos dados e atuam",
     "nenhuma penalização passa de 40% do termo de ajuste em nenhum ensaio, embora a de λ3 não seja desprezível, e "
     "elas atuam"),
    # Apêndice A refeito com o instante inicial (28/11, fim da noite)
    ("Tabela A.4 – Qualidade da reconstrução", "(7 instantes experimentais)", "(oito instantes, incluído o inicial)"),
    ("Com dez sementes, a configuração escolhida teve RMSE fora da dobra",
     "0,0326 ± 0,0050, contra 0,0363 ± 0,0053", "0,0305 ± 0,0046, contra 0,0340 ± 0,0049"),
    # 4.5 (Métodos): critério da validação cruzada também com o instante inicial
    ("Para cada configuração e cada dobra", "nos sete instantes experimentais:",
     "nos oito instantes de avaliação, incluído o inicial (Seção 4.1.4):"),
    ("reúne os pares formados pelos ensaios", "e pelos instantes experimentais ",
     "e pelos oito instantes de avaliação, incluído o inicial (t = 10⁻⁶ min), indexados por "),
]

# Parágrafos do Apêndice A reescritos por inteiro (têm equações no meio do texto antigo)
REESCRITOS = [
    ("O coeficiente de determinação por ensaio varia de",
     "Com o instante inicial, o coeficiente de determinação por ensaio fica entre 0,9853 (Ensaio 4) e 0,9998 "
     "(Ensaio 2). Sem esse ponto, ele seria baixo ou negativo nos ensaios em que a conversão medida praticamente não "
     "varia depois do primeiro minuto, pois a variância dos dados seria pequena mesmo com erro absoluto pequeno (nos "
     "Ensaios 5, 9 e 10, o RMSE é de no máximo 0,016); por isso, o RMSE continua sendo a medida principal."),
    ("O critério de avaliação de cada configuração é o erro na conversão",
     "O critério de avaliação de cada configuração é o erro na conversão de zinco fora da dobra, dado pela Equação "
     "(4.XX.22) e calculado nas 13 × 8 = 104 previsões dos ensaios de treino, incluído o instante inicial (Seção "
     "4.1.4), cada uma feita por uma rede que não utilizou o ensaio no ajuste. A busca foi feita com os 91 instantes "
     "com t > 0; como a conversão prevista no instante inicial é nula por construção em todas as configurações, "
     "incluí-lo multiplica o erro de todas pelo mesmo fator, √(91/104) ≈ 0,935, sem alterar a ordem entre elas nem a "
     "configuração escolhida, e os valores deste apêndice já estão nessa convenção."),
]

# Tabela A.4 com o instante inicial: RMSE e R² por ensaio (8 pontos), de `alvos_v_treinamento.csv`
A4_NOVA = {1: ("0,0089", "0,9969"), 2: ("0,0044", "0,9998"), 3: ("0,0088", "0,9971"), 4: ("0,0201", "0,9853"),
           5: ("0,0114", "0,9949"), 6: ("0,0139", "0,9975"), 7: ("0,0069", "0,9995"), 8: ("0,0140", "0,9975"),
           9: ("0,0106", "0,9985"), 10: ("0,0157", "0,9968"), 11: ("0,0240", "0,9939"), 12: ("0,0066", "0,9996"),
           13: ("0,0117", "0,9986"), 14: ("0,0097", "0,9991"), 15: ("0,0084", "0,9993"), 16: ("0,0143", "0,9981")}
A7_NOVA = {"Instantes experimentais (t>0)": "Instantes avaliados (com t = 10⁻⁶ min)", "91": "104", "21": "24",
           "112": "128"}

TABELAS_V41 = ["Tabela A.12 – Desempenho na conversão de zinco", "Tabela A.13 – Erro na conversão"]


def trechos_serial(ps) -> list[range]:
    """Faixas de parágrafos do serial: Métodos 4.5, Resultados 5.4, Apêndice A e B.5/B.6."""
    tit = [texto(p).strip() for p in ps]

    def idx(t, a_partir=0):
        return next(i for i in range(a_partir, len(tit))
                    if tit[i].startswith(t) and not tit[i][-1].isdigit())   # pula as linhas do sumário
    m0 = idx("MODELAGEM HÍBRIDA SERIAL")
    r0 = idx("MODELAGEM HÍBRIDA SERIAL", m0 + 1)
    return [range(m0, idx("RESULTADOS E DISCUSSÃO")), range(r0, idx("COMPARAÇÃO ENTRE OS MODELOS")),
            range(idx("APÊNDICE A -"), idx("APÊNDICE B -")),
            range(idx("B.5 Modelo híbrido serial"), idx("B.9 Modelo híbrido paralelo"))]


def no_corpo(el):
    """Sobe até o filho direto do corpo (parágrafo, tabela ou controle de conteúdo)."""
    while el.getparent().tag != qn("w:body"):
        el = el.getparent()
    return el


def tabela_depois(legenda):
    """Elemento do corpo com a tabela que vem logo depois da legenda (tabela solta ou dentro de um controle)."""
    el = no_corpo(legenda).getnext()
    assert el.tag == W_TBL or (el.tag == W_SDT and el.find(".//" + qn("w:tbl")) is not None), el.tag
    return el


def achar(ps, inicio):
    a = [p for p in ps if texto(p).lstrip().startswith(inicio)]
    assert len(a) == 1, f"{len(a)} parágrafos: {inicio}"
    return a[0]


def corpo_paragrafos(doc):
    return [p for p in doc.element.body.iter(W_P) if p.getparent().tag != qn("w:tc")]


def reescrever(ed, p, novo: str) -> None:
    """Troca o parágrafo inteiro por um novo, com a formatação do primeiro run (as remissões 4.XX ficam com a do run
    que as tinha, para a numeração final achá-las)."""
    runs = [r for r in p.iter(qn("w:r")) if texto(r)]
    marca = next((r for r in runs if "XX" in texto(r)), runs[0])
    n = copy.deepcopy(p)
    for c in list(n):
        if c.tag != qn("w:pPr"):
            n.remove(c)
    for parte in re.split(r"(\d\.XX\.\d+)", novo):
        if not parte:
            continue
        r = copy.deepcopy(marca if "XX" in parte else runs[0])
        for c in list(r):
            if c.tag != qn("w:rPr"):
                r.remove(c)
        t = etree.SubElement(r, qn("w:t"))
        t.text = parte
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        n.append(r)
    if ed.vermelho:
        pintar([n])
    p.addnext(n)
    ed.inserido(n)
    ed.apagar(p)


def trocar_celulas(ed, tabela, novos) -> None:
    """`novos(i_linha, i_coluna, texto_atual)` devolve o texto novo da célula, ou None para manter."""
    for i, tr in enumerate(tabela.iter(qn("w:tr"))):
        for j, tc in enumerate(tr.findall(qn("w:tc"))):
            p = tc.find(qn("w:p"))
            atual = texto(p).strip()
            novo = novos(i, j, atual)
            if novo is not None and novo != atual:
                if any(c.tag not in (qn("w:pPr"), qn("w:r")) for c in p):
                    reescrever(ed, p, novo)
                else:
                    ed.trocar(p, atual, novo)


def substituir(ed, velho, novo_modelo):
    novo = copy.deepcopy(novo_modelo)
    v31.limpar_copia(novo, sem_comentarios=True)
    for t in novo.iter(qn("w:t")):
        for a, b in RENOMEAR:
            if a in (t.text or ""):
                t.text = t.text.replace(a, b)
    pintar([novo])
    no_corpo(velho).addnext(novo)
    ed.inserido(novo)
    ed.apagar(no_corpo(velho))


def _texto_m(el) -> str:
    return "".join(x.text or "" for x in el.iter(M_ + "t"))


def consertar_equacoes(doc, faixas, log) -> None:
    """Somatórios sem corpo (m:e) e índices vazios nas equações do serial, que o Word desenha como caixinhas."""
    corpo = list(doc.element.body)
    pos = {id(el): k for k, el in enumerate(corpo)}
    lim = [(pos[id(no_corpo(a))], pos[id(no_corpo(b))]) for a, b in faixas]
    n_e = n_lim = n_sub = 0
    for om in list(doc.element.body.iter(M_ + "oMath")):
        k = pos.get(id(no_corpo(om)))
        if k is None or not any(a <= k < b for a, b in lim):
            continue
        for nary in list(om.iter(M_ + "nary")):
            ppr = nary.find(M_ + "naryPr")
            for nome, hide in (("sub", "subHide"), ("sup", "supHide")):
                c = nary.find(M_ + nome)
                if c is not None and not _texto_m(c).strip() and ppr.find(M_ + hide) is None:
                    h = etree.SubElement(ppr, M_ + hide)
                    h.set(M_ + "val", "1")
                    ppr.remove(h)
                    ppr.insert(1, h)
                    n_lim += 1
            if nary.find(M_ + "e") is None:
                e = etree.SubElement(nary, M_ + "e")
                for irmao in list(nary.itersiblings()):
                    if irmao.tag != M_ + "ctrlPr":
                        e.append(irmao)
                n_e += 1
        for est in list(om.iter(M_ + "sSub", M_ + "sSup")):
            for c in est:
                if c.tag in (M_ + "sub", M_ + "sup") and not _texto_m(c).strip():
                    r = etree.SubElement(c, M_ + "r")
                    etree.SubElement(r, M_ + "t").text = "\u200b"
                    n_sub += 1
    log.append(f"   equações do serial: {n_e} somatórios com corpo, {n_lim} limites vazios ocultos, "
               f"{n_sub} índices vazios preenchidos")


def tirar_fonte_estranha(doc, faixas, log) -> None:
    """Tira a fonte "Gungsuh" (coreana, de largura fixa) que o grupo deixou em trechos do serial; o texto volta à
    fonte do estilo. Inclui as células e frases novas que herdaram a formatação desses trechos."""
    corpo = list(doc.element.body)
    pos = {id(el): k for k, el in enumerate(corpo)}
    lim = [(pos[id(no_corpo(a))], pos[id(no_corpo(b))]) for a, b in faixas]
    n = 0
    for k, el in enumerate(corpo):
        if not any(a <= k < b for a, b in lim):
            continue
        for rf in list(el.iter(qn("w:rFonts"))):
            if any("Gungsuh" in v for v in rf.attrib.values()):
                rf.getparent().remove(rf)
                n += 1
    log.append(f"   fonte Gungsuh retirada de {n} trechos do serial (sem marca de alteração)")


def _preencher_linha(tr, textos) -> None:
    tcs = tr.findall(qn("w:tc"))
    assert len(tcs) == len(textos), (len(tcs), textos[0])
    for tc, txt in zip(tcs, textos):
        ps_ = tc.findall(qn("w:p"))
        for extra in ps_[1:]:
            tc.remove(extra)
        p = ps_[0]
        runs = [r for r in p.iter(qn("w:r"))]
        modelo = next((r for r in runs if texto(r).strip()), runs[0] if runs else None)
        for c in list(p):
            if c.tag != qn("w:pPr"):
                p.remove(c)
        r = copy.deepcopy(modelo) if modelo is not None else etree.SubElement(p, qn("w:r"))
        for c in list(r):
            if c.tag != qn("w:rPr"):
                r.remove(c)
        for rf in r.iter(qn("w:rFonts")):
            if any("Gungsuh" in v for v in rf.attrib.values()):
                rf.getparent().remove(rf)
        t = etree.SubElement(r, qn("w:t"))
        t.text = txt
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        p.append(r)


def apendice_e(ps, ed, log) -> None:
    """Linhas do serial nas Tabelas E.1 e E.2 e a nota sobre os prompts logo abaixo da E.2."""
    ed.vermelho = True
    e1 = tabela_depois(achar(ps, "Tabela E.1 – Ferramentas"))
    linhas = list(e1.iter(qn("w:tr")))
    claude_ai = next(tr for tr in linhas if texto(tr.find(qn("w:tc"))).strip().startswith("Claude (claude.ai)"))
    nova = copy.deepcopy(claude_ai)
    _preencher_linha(nova, E1_LINHA)
    pintar([nova])
    claude_ai.addnext(nova)
    ed.inserido(nova)
    e2 = tabela_depois(achar(ps, "Tabela E.2 – Uso de Inteligência Artificial"))
    velha = next(tr for tr in e2.iter(qn("w:tr")) if texto(tr.find(qn("w:tc"))).strip() == "Híbrido serial")
    ant = velha
    for textos in E2_LINHAS:
        nova = copy.deepcopy(velha)
        _preencher_linha(nova, textos)
        pintar([nova])
        ant.addnext(nova)
        ant = nova
    for tr in list(e2.iter(qn("w:tr"))):
        if any(texto(tr.find(qn("w:tc"))).strip() == t[0] for t in E2_LINHAS):
            ed.inserido(tr)
    ed.apagar(velha)
    fonte = no_corpo(e2).getnext()
    assert texto(fonte).strip().startswith("Fonte"), texto(fonte)
    corpo_ref = achar(ps, "Neste trabalho foram utilizadas ferramentas de Inteligência Artificial")
    p = copy.deepcopy(corpo_ref)
    for c in list(p):
        if c.tag != qn("w:pPr"):
            p.remove(c)
    r0 = next(r for r in corpo_ref.iter(qn("w:r")) if texto(r).strip())
    r = copy.deepcopy(r0)
    for c in list(r):
        if c.tag != qn("w:rPr"):
            r.remove(c)
    t = etree.SubElement(r, qn("w:t"))
    t.text = E2_NOTA
    p.append(r)
    pintar([p])
    fonte.addnext(p)
    ed.inserido(p)
    log.append("   Apêndice E: Antigravity na Tabela E.1; linha «Híbrido serial» da E.2 trocada por quatro; nota dos prompts")


def tirar_equacoes_soltas(ps, log) -> None:
    p = achar(ps, "Com δ1")
    filhos = list(p)
    k = max(i for i, c in enumerate(filhos) if c.tag == qn("w:r") and "da mesma forma." in texto(c))
    soltos = [c for c in filhos[k + 1:] if c.tag in (qn("w:sdt"), M_ + "oMath")]
    assert len(soltos) == len(filhos) - k - 1 and _texto_m(p).endswith("CA(0)=CA0"), [c.tag for c in filhos[k + 1:]]
    log.append("   − equações soltas no fim do parágrafo «Com δ1…»: " +
               ", ".join(_texto_m(c) for c in soltos if c.tag == M_ + "oMath"))
    for c in soltos:
        p.remove(c)


def acrescentar_referencias(doc, ed) -> None:
    ps = corpo_paragrafos(doc)
    tit = [texto(p).strip() for p in ps]
    i0 = max(i for i, t in enumerate(tit) if t == "REFERÊNCIAS BIBLIOGRÁFICAS")
    i1 = next(i for i in range(i0 + 1, len(tit)) if tit[i] == "APÊNDICES")
    refs = [p for p in ps[i0 + 1:i1] if tit[ps.index(p)]]
    for entrada in REFERENCIAS:
        chave = entrada.split(".")[0]
        assert not any(texto(p).startswith(chave) for p in refs), chave
        depois = next(p for p in refs if texto(p).upper() > entrada.upper())
        novo = copy.deepcopy(depois)
        r0 = novo.find(qn("w:r"))
        for r in novo.findall(qn("w:r")):
            novo.remove(r)
        r = copy.deepcopy(r0)
        for c in list(r):
            if c.tag != qn("w:rPr"):
                r.remove(c)
        t = etree.SubElement(r, qn("w:t"))
        t.text = entrada
        novo.append(r)
        pintar([novo])
        depois.addprevious(novo)
        ed.inserido(novo)


def gerar(marcado: bool, todas: bool = False):
    """`todas=True` (v44): aplica também as correções da v42 fora do serial."""
    doc, d41 = Document(BASE), Document(V41)
    log: list[str] = []
    ed = Editor(marcado, log)
    ps, p41 = corpo_paragrafos(doc), corpo_paragrafos(d41)
    serial = trechos_serial(ps)
    tit = [texto(p).strip() for p in ps]
    metodos = range(tit.index("MATERIAIS E MÉTODOS"), tit.index("RESULTADOS E DISCUSSÃO"))
    falhas = []

    # 1. correções da v42 que caem no serial
    n42 = 0
    for inicio, antigo, novo in v42.TROCAS:
        achados = [i for i, p in enumerate(ps) if inicio in texto(p)]
        if len(achados) != 1 or (not todas and not any(achados[0] in r for r in serial)):
            continue
        i = achados[0]
        ed.vermelho = i not in metodos
        alvo = ps[i]
        filhos = [c for c in alvo if c.tag != qn("w:pPr")]
        if len(filhos) == 1 and filhos[0].tag == W_SDT:   # parágrafo inteiro dentro de um controle de conteúdo
            alvo = filhos[0].find(qn("w:sdtContent"))
        try:
            (ed.acrescentar(alvo, None, novo) if antigo is None else ed.trocar(alvo, antigo, novo))
            n42 += 1
        except AssertionError as e:
            falhas.append(f"{inicio[:45]}: {str(e)[:100]}")

    # 2. métricas do Apêndice A na convenção da Seção 4.1.4
    ed.vermelho = True
    tabelas = [(tabela_depois(achar(ps, t)), tabela_depois(achar(p41, t))) for t in TABELAS_V41]
    for t in DA_V41:
        substituir(ed, achar(ps, t), achar(p41, t))
    for velho, novo in tabelas:
        substituir(ed, velho, novo)
    for inicio, antigo, novo in TROCAS_METRICAS:
        p = achar(ps, inicio)
        (ed.acrescentar(p, None, novo) if antigo is None else ed.trocar(p, antigo, novo))
    for inicio, antigo, novo in TROCAS_COERENCIA:
        achados = [k for k, p in enumerate(ps) if inicio in texto(p)]
        assert len(achados) == 1, f"{len(achados)} parágrafos: {inicio}"
        i = achados[0]
        ed.vermelho = i not in metodos
        (ed.acrescentar(ps[i], None, novo) if antigo is None else ed.trocar(ps[i], antigo, novo))
    ed.vermelho = True
    leg = no_corpo(achar(ps, "Figura A.12 – Evolução do erro na conversão"))
    p_img = leg.getprevious()
    assert p_img.find(".//" + qn("w:drawing")) is not None
    v39.nova_imagem(doc, ed, p_img, FIG_A12)

    # 4b. Apêndice A refeito com o instante inicial: parágrafos com equação, Tabelas A.4 e A.7, Figuras A.3 e A.8
    ed.vermelho = True
    for inicio, novo in REESCRITOS:
        reescrever(ed, achar(ps, inicio), novo)
    a4 = tabela_depois(achar(ps, "Tabela A.4 – Qualidade da reconstrução"))
    trocar_celulas(ed, a4, lambda i, j, t: A4_NOVA[i][j - 3] if i > 0 and j in (3, 4) else None)
    a7 = tabela_depois(achar(ps, "Tabela A.7 – Composição dos conjuntos"))
    trocar_celulas(ed, a7, lambda i, j, t: A7_NOVA.get(t) if j == 4 else None)
    for leg, arq in (("Figura A.3 – Conversão de zinco medida", FIG_A3),
                     ("Figura A.8 – Procedimento de avaliação de uma configuração", FIG_A8)):
        p_img = no_corpo(achar(ps, leg)).getprevious()
        assert p_img.find(".//" + qn("w:drawing")) is not None, leg
        v39.nova_imagem(doc, ed, p_img, arq)
    # equação do critério (4.XX.22) e "ti>0" no parágrafo seguinte: só o texto da equação muda (sem marca)
    om = next(o for o in doc.element.body.iter(M_ + "oMath") if _texto_m(o).startswith("RMSEVC(s)=191"))
    t91 = [t for t in om.iter(M_ + "t") if t.text == "91"]
    assert len(t91) == 1
    t91[0].text = "104"
    pv = next(p for p in ps if "reúne os pares formados pelos ensaios" in texto(p))
    tz = [t for t in pv.iter(M_ + "t") if t.text == ">0"]
    assert len(tz) == 1
    tz[0].text = ""
    log.append("   equação 4.XX.22: 1/91 -> 1/104; «ti>0» -> «ti» (sem marca de alteração)")

    # 5. diagramação e referências
    tirar_equacoes_soltas(ps, log)
    faixas = [(ps[r.start], ps[r.stop]) for r in serial]
    consertar_equacoes(doc, faixas, log)
    tirar_fonte_estranha(doc, faixas, log)
    apendice_e(corpo_paragrafos(doc), ed, log)
    acrescentar_referencias(doc, ed)
    return doc, log, falhas, n42


def main() -> None:
    doc, log, falhas, n42 = gerar(marcado=True)
    doc.save(MARCADO)
    print("gravado:", MARCADO.name)
    doc, _, _, _ = gerar(marcado=False)
    doc.save(LIMPO)
    print("gravado:", LIMPO.name)
    print(f"correções da v42 aplicadas no serial: {n42}")
    print("\n".join(log))
    if falhas:
        print("\nFALHAS:\n" + "\n".join(falhas))


if __name__ == "__main__":
    main()
