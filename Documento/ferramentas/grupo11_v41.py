"""Gera a v41 a partir da `RELATÓRIO FINAL LOP - GRUPO-11.docx` (que não é alterada).

O GRUPO-11 (exportado do Drive em 26/11/2026) não tem mais a PINN e ainda não tem a v38 (sementes) nem a v39
(serial só com RMSE e R² e o ponto t = 10⁻⁶ min). Combinado com o usuário em 26/11, item a item:

1. v39 inteira nas partes do serial (Resultados, A.8/A.9, B.5/B.6), com os textos que repetiam a explicação do
   ln(t) passando a citar a Seção 4.1.4. Numeração: mantida como está em cada lugar (deixada para o fim).
2. Seção 4.1.4: frase do instante inicial (t = 10⁻⁶ min, X = 0) para todos os modelos.
3. Acoplamento do serial: frase sobre a conversão antes do primeiro nó da malha (interpolação a partir de X(0) = 0).
4. Dois erros do GRUPO-11 nas partes do usuário: a frase "mesmo que ν é sempre positiva" (reescrita numa frase só)
   e a repetição "a seleção da configuração" na introdução do Apêndice A.
5. Sementes da v38 sem a PINN: frase da Revisão, Seção 4.1.5 com Tabela 4.1.5.1 (black-box, paralelo, serial) e
   referência Bouthillier et al. (2021).
6. Referências que só a PINN citava (FAREA; TERVEN): retiradas.
7. Análise de sensibilidade ao η nos Resultados do serial, antes do parágrafo de fecho: dois parágrafos e as
   Figuras 5.4.3 (15 min) e 5.4.4 (0,5 min), cada uma com as duas versões (original e nova) e uma nota em vermelho
   para o usuário escolher.
8. v41 (pedido de 26/11, à noite): volta o erro máximo (maior |X previsto − X medido|) nas Tabelas 5.4.1, 5.4.2,
   A.12, B.10 e B.12, com as mesmas casas do RMSE de cada tabela; o MAE continua fora. Nenhum valor no texto: só as
   listas de métricas (introdução da 5.4, Apêndice A, Apêndice B, aberturas da B.5 e da B.6) e as legendas das
   Tabelas 5.4.1 e 5.4.2 passam a citar o erro máximo. Com o ponto t = 10⁻⁶ min o erro é ~10⁻⁶, logo não muda o máximo.

Números e figuras: `serial_t0_v39.py` (figuras_v39) e `figuras_sensibilidade_v40.py` (figuras_v40).
Saídas: `RELATÓRIO FINAL LOP_v41.docx` (alterações controladas, autor "Atualização v41") e `..._v41_limpo.docx`.
Uso: python grupo11_v41.py
"""

from __future__ import annotations

import copy
import sys
from pathlib import Path

from docx.oxml.ns import qn
from lxml import etree
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adequar_grupo4_v24 as v24  # noqa: E402
import apendice_b_v31 as v31  # noqa: E402
import marcar_grupo_v21 as m  # noqa: E402
import sementes_comite_v38 as v38  # noqa: E402
import serial_t0_docx_v39 as v39  # noqa: E402

DOC_DIR = v24.DOC_DIR
BASE = DOC_DIR / "RELATÓRIO FINAL LOP - GRUPO-11.docx"
MARCADO = DOC_DIR / "RELATÓRIO FINAL LOP_v41.docx"
LIMPO = DOC_DIR / "RELATÓRIO FINAL LOP_v41_limpo.docx"
FIG39, FIG40 = DOC_DIR / "figuras_v39", DOC_DIR / "figuras_v40"
FIG_SENS = DOC_DIR / "figuras_sensibilidade_eta"
W_P, W_TBL, W_R, W_T = v24.W_P, v24.W_TBL, v24.W_R, v24.W_T
W_INS = v31.W_INS
texto = v24.texto
num, C, E = v39.num, v39.C, v39.E
v31.AUTOR, v31.DATA = "Atualização v41", "2026-11-26T23:30:00Z"
T6 = v39.T6


# ------------------------------------------------------------------------------------------------- erro máximo (v41)
def _emax(s, k):
    return float((s[f"X_{k}"] - s["XZn"]).abs().max())


def _acrescentar_emax() -> None:
    """Coluna EMAX nas tabelas de métricas de v39.D, calculada dos pontos gravados (com o instante inicial)."""
    p16, pn = v39.D["p16"], v39.D["pn"]
    sub = {"Treino": p16[p16["particao"] == "treino"], "Teste cego": p16[p16["particao"] == "teste cego"],
           "Global": p16, "Ensaios novos": pn}
    c = v39.D["c"]
    c["EMAX"] = [(_emax(sub[cj], md) if cj in sub and f"X_{md}" in sub[cj] else float("nan")) for md, cj in c.index]
    for chave, pts in (("e16", p16), ("en", pn)):
        t = v39.D[chave]
        t["EMAX"] = [_emax(pts[pts["ensaio"].astype(str) == str(e)], md) if f"X_{md}" in pts else float("nan")
                     for md, e in t.index]
    assert len(sub["Treino"]) == 104 and len(sub["Teste cego"]) == 24
    assert round(c.loc[("hib", "Teste cego"), "EMAX"], 3) == 0.040 and round(c.loc[("novo", "Teste cego"), "EMAX"], 3) == 0.126
    assert round(v39.D["en"].loc[("hib", "E1"), "EMAX"], 3) == 0.201


_acrescentar_emax()

LEG_551 = ("Desempenho do modelo híbrido serial na previsão da conversão de zinco: coeficiente de determinação, RMSE e "
           "erro máximo")
LEG_552 = "Desempenho do modelo híbrido serial nos ensaios novos: RMSE, erro máximo e coeficiente de determinação"
B5_INTRO = v39.B5_INTRO.replace("reúne o RMSE e o ⟨m:R2⟩ de cada ensaio", "reúne o RMSE, o erro máximo e o ⟨m:R2⟩ de cada ensaio")
B6_INTRO = v39.B6_INTRO.replace("reúne o RMSE e o ⟨m:R2⟩ de cada ensaio", "reúne o RMSE, o erro máximo e o ⟨m:R2⟩ de cada ensaio")
assert B5_INTRO != v39.B5_INTRO and B6_INTRO != v39.B6_INTRO

# ------------------------------------------------------------------------------------------------- textos
FRASE_414 = (" O instante inicial, em que a conversão é nula por definição, entra nas métricas como " + T6 + ", com "
             "⟨i:X⟩ = 0, pois algumas modelagens recebem ln(⟨i:t⟩) como entrada, e ln(⟨i:t⟩) não é definido em "
             "⟨i:t⟩ = 0.")

FRASE_ACOPLAMENTO = (" Para instantes anteriores ao primeiro nó da malha, como o " + T6 + " usado na avaliação, a "
                     "conversão é interpolada linearmente entre ⟨i:X⟩(0) = 0 e o valor em 0,25 min, o que resulta em "
                     "valores da ordem de 10⟨sup:−6⟩.")

ERRO1 = ("A primeira operação garante que a conversão não diminua ao longo do tempo, condição que já é satisfeita pela "
         "construção do modelo, pois ⟨m:ν⟩ é sempre positiva e a curva ⟨m:XZn(δ)⟩ é crescente; a operação funciona "
         "apenas como segurança adicional.")

P_INTRO = (
    "Esta seção apresenta os resultados do modelo híbrido serial (Seção 4.6), em que a rede neural estima apenas a "
    "taxa de retração das partículas, ⟨m:ν(t)⟩, e a conversão é calculada pelos balanços populacional e de ácido. A "
    "versão final é a média de dez redes treinadas com os 13 ensaios de treino, e o desempenho é avaliado pelo RMSE, "
    "pelo erro máximo e pelo ⟨m:R2⟩, na mesma escala da conversão de zinco, adimensional e entre 0 e 1. Além dos instantes de "
    "amostragem, cada ensaio inclui o instante inicial, representado por " + T6 + " com conversão medida nula "
    "(Seção 4.1.4). Nesse instante, a conversão prevista pelo modelo serial é inferior a 10⟨sup:−5⟩, ou seja, "
    "praticamente nula, como esperado.")

A_METRICAS = (
    "O desempenho do modelo híbrido foi quantificado pelo coeficiente de determinação (⟨m:R2⟩), pela raiz do erro "
    "quadrático médio (RMSE) e pelo erro máximo, calculados conforme a Seção 4.1.4 (Chicco; Warrens; Jurman, 2021), sobre a conversão "
    "de zinco, comparando a previsão do modelo com a conversão medida, incluído o instante inicial, representado por "
    + T6 + " com conversão nula.")

B_INTRO = (
    " Nas Seções B.5 e B.6, do modelo híbrido serial, cada ensaio inclui também o instante inicial (" + T6 + ", com "
    "conversão medida nula; Seção 4.1.4), e as métricas são o RMSE, o erro máximo e o ⟨m:R2⟩, que, com esse ponto, deixa de assumir "
    "valores negativos.")

SENS_15 = (
    "Para avaliar o comportamento do modelo fora das condições ensaiadas, a conversão prevista foi calculada para η de "
    "0 a 5, em passos de 0,1, nos quatro níveis de ⟨m:CA0⟩ do planejamento, em 15 min (Figura 5.4.3) e em 0,5 min "
    "(Figura 5.4.4). Em η = 0 não há ácido e a conversão é nula. Em 15 min, as curvas dos quatro níveis praticamente "
    "se sobrepõem. Até η = 0,5, a conversão acompanha o limite estequiométrico, pois o ácido se esgota antes do fim do "
    "ensaio; entre 0,5 e cerca de 1,5, fica abaixo do limite, com 0,84 a 0,88 em η = 1,0, como nas medições; e a "
    "partir de η ≈ 2 se aproxima da conversão completa. Fora da faixa de treino, as curvas seguem o limite "
    "estequiométrico ou o patamar de conversão completa, sem oscilações, já que nesses trechos a conversão é "
    "determinada pelo balanço de ácido ou pelo esgotamento do sólido, e não pela taxa aprendida.")

SENS_05 = (
    "Em 0,5 min, a concentração de ácido passa a ter efeito: com ⟨m:CA0⟩ = 0,1 mol/L, a conversão prevista fica entre "
    "0,81 e 0,83 para η de 1,5 a 3,1, contra 0,90 a 0,96 nos demais níveis, o que é coerente com a dissolução mais "
    "lenta em solução diluída, observada também nas medições. Nesse nível, porém, a conversão prevista diminui "
    "levemente entre η = 1,5 e 2,5 (de 0,825 para 0,806), embora mais ácido disponível não deva reduzir a dissolução "
    "inicial. A queda é menor que a dispersão das medições e acompanha os próprios dados de treino, pois em 0,5 min a "
    "conversão medida foi de 0,86 no Ensaio 11 (η = 1,5) e de 0,82 no Ensaio 2 (η = 3,1). Como não há ensaios entre "
    "esses dois níveis, a rede apenas interpola entre eles, e o resultado mostra que o modelo herda as tendências dos "
    "dados de treino, inclusive as que não têm explicação física. Acima de η = 3,1, as curvas sobem de forma suave "
    "em direção à conversão completa.")

FECHO_EXTRA = (" A análise de sensibilidade mostra, ainda, que fora da faixa de η de treino o modelo continua respeitando "
               "os limites físicos, mas que, dentro dela, reproduz também as irregularidades dos dados de treino.")

LEG_543 = ("Conversão de zinco prevista pelo modelo híbrido serial em 15 min em função de η, nos quatro níveis de "
           "⟨m:CA0⟩ do planejamento, e conversão medida nos 16 ensaios")
LEG_544 = ("Conversão de zinco prevista pelo modelo híbrido serial em 0,5 min em função de η, nos quatro níveis de "
           "⟨m:CA0⟩ do planejamento, e conversão medida nos 16 ensaios")
NOTA = ("[Escolher uma das duas versões acima: a primeira é a original; a segunda é a nova, sem título dentro da imagem "
        "e com cada ⟨m:CA0⟩ ligado, na legenda, ao seu símbolo de medição. Apagar a que não for usada e esta nota.]")

P1_SEMENTES = v38.P1.replace("Nas redes neurais do black-box, da PINN e do modelo serial",
                             "Nas redes neurais do black-box e do modelo serial")
assert P1_SEMENTES != v38.P1
TABELA_SEMENTES = [
    ["Etapa", "Black-box", "Paralelo cooperativo", "Serial"],
    ["Escolha da configuração", "3 (42 a 44)", "10", "3 (42 a 44) na busca e 10 (42 a 51) nas cinco melhores"],
    ["Comitê final", "10 redes (42 a 51)", "10 processos gaussianos (42 a 51)", "10 redes (42 a 51)"],
]
assert [x[0] for x in v38.TABELA] == [x[0] for x in TABELA_SEMENTES]
assert v38.TABELA[1][1] == TABELA_SEMENTES[1][1] and v38.TABELA[1][3] == TABELA_SEMENTES[1][2]
assert v38.TABELA[1][4] == TABELA_SEMENTES[1][3] and v38.TABELA[2][3] == TABELA_SEMENTES[2][2]


# ------------------------------------------------------------------------------------------------- auxiliares
def anterior(el):
    n = el.getprevious()
    while n is not None and n.tag not in (W_P, W_TBL):
        n = n.getprevious()
    return n


def seguinte(el):
    n = el.getnext()
    while n is not None and n.tag not in (W_P, W_TBL):
        n = n.getnext()
    return n


def imagem_de(el) -> bool:
    return el is not None and el.tag == W_P and len(list(el.iter(v39.A_BLIP))) == 1


def inserir_apos(k, p, depois_de: str, s: str) -> None:
    """Texto com marcação logo depois de `depois_de`, com a formatação do caractere anterior."""
    total = texto(p)
    a = total.find(depois_de)
    assert a >= 0 and total.find(depois_de, a + 1) < 0, depois_de
    fim = a + len(depois_de)
    ref = k.ed._runs(p, fim - 1, fim)[-1]
    for x in k.pecas(ref, s):
        ref.addnext(x)
        ref = x
        if k.ed.marcado:
            if x.tag == W_R:
                k.ed._envolver(x, W_INS)
            else:
                k.ed._marca_tudo(x, W_INS)
    k.ed.log.append(f"   + «{s.strip()[:80]}»")


def imagem_copia(doc, modelo_img, arquivo: Path):
    """Parágrafo de figura copiado de `modelo_img` (mesma largura), com outra imagem."""
    novo = copy.deepcopy(modelo_img)
    v31.limpar_copia(novo, sem_comentarios=True)
    blips = list(novo.iter(v39.A_BLIP))
    rid, _ = doc.part.get_or_add_image(str(arquivo))
    blips[0].set(v39.R_EMBED, rid)
    w, h = Image.open(arquivo).size
    exts = list(novo.iter(qn("wp:extent"))) + list(novo.iter(qn("a:ext")))
    cx = int(exts[0].get("cx"))
    for ext in exts:
        ext.set("cx", str(cx))
        ext.set("cy", str(int(cx * h / w)))
    ids = [int(d.get("id")) for d in doc.element.body.iter(qn("wp:docPr"))]
    for d in novo.iter(qn("wp:docPr")):
        d.set("id", str(max(ids) + 1))
        d.set("name", arquivo.name)
    return novo


def legenda_copia(k, modelo_leg, rotulo: str, titulo: str):
    """Legenda nova com a formatação de `modelo_leg`: rótulo (runs antes do travessão) trocado e título novo."""
    novo = copy.deepcopy(modelo_leg)
    v31.limpar_copia(novo, sem_comentarios=True)
    runs = [r for r in novo if r.tag == W_R and texto(r)]
    i_traco = next(i for i, r in enumerate(runs) if "–" in texto(r))
    antes = runs[:i_traco]
    traco = runs[i_traco]
    t = texto(traco)
    a = t.index("–")
    if a > 0:   # rótulo e travessão no mesmo run: separa
        rot = copy.deepcopy(traco)
        rot.find(W_T).text = t[:a]
        traco.addprevious(rot)
        antes = antes + [rot]
    assert antes, texto(modelo_leg)[:40]
    antes[0].find(W_T).text = rotulo + " "
    antes[0].find(W_T).set(v31.XML_SPACE, "preserve")
    for r in antes[1:]:
        novo.remove(r)
    resto = t[a + 1:].strip()
    traco.find(W_T).text = "– "
    traco.find(W_T).set(v31.XML_SPACE, "preserve")
    modelo_titulo = traco if resto else next(r for r in runs[i_traco + 1:] if texto(r).strip())
    modelo_titulo = copy.deepcopy(modelo_titulo)
    depois = False
    for ch in list(novo):
        if ch is traco:
            depois = True
            continue
        if depois and ch.tag != qn("w:pPr"):
            novo.remove(ch)
    for x in k.pecas(modelo_titulo, titulo):
        novo.append(x)
    return novo


def vermelho(p) -> None:
    for r in p.iter(W_R):
        rpr = r.find(qn("w:rPr"))
        if rpr is None:
            rpr = etree.Element(qn("w:rPr"))
            r.insert(0, rpr)
        for c in rpr.findall(qn("w:color")):
            rpr.remove(c)
        cor = etree.SubElement(rpr, qn("w:color"))
        cor.set(qn("w:val"), "FF0000")


# ------------------------------------------------------------------------------------------------- geração
def gerar(marcado: bool):
    log: list[str] = []
    ed = v31.Editor(marcado, log)
    ed.rid = 995000
    doc = m.abrir(BASE)
    body = doc.element.body
    m.desembrulhar(body)
    m.garantir_rpr(body)
    log.append(f"(marcas de comentário repetidas retiradas: {v31.tirar_marcas_repetidas(body)})")
    comentarios = v24.ids_de_comentario(body)
    G = [el for el in body if el.tag in (W_P, W_TBL)]
    pos = {id(el): i for i, el in enumerate(G)}

    def unico(inicio: str, depois=None, antes=None):
        hits = [el for el in G if texto(el).strip().startswith(inicio)]
        if depois is not None:
            hits = [el for el in hits if pos[id(el)] > pos[id(depois)]]
        if antes is not None:
            hits = [el for el in hits if pos[id(el)] < pos[id(antes)]]
        assert len(hits) == 1, (inicio, len(hits))
        return hits[0]

    # marcos
    res = unico("RESULTADOS E DISCUSSÃO")
    sec_ser = unico("MODELAGEM HÍBRIDA SERIAL", depois=res)
    comp = unico("COMPARAÇÃO ENTRE AS MODELAGENS", depois=res)
    met_ser = unico("MODELAGEM HÍBRIDA SERIAL", antes=res)
    ap_a = unico("APÊNDICE A")
    ap_b = unico("APÊNDICE B")

    # equações reaproveitadas: as dos Métodos do serial, dos Resultados do serial e do Apêndice A
    maths = {}
    for a, b in ((sec_ser, comp), (met_ser, res), (ap_a, ap_b)):
        for el in G[pos[id(a)]:pos[id(b)]]:
            for mm in el.iter(v39.M_OMATH):
                maths.setdefault("".join(t.text or "" for t in mm.iter(qn("m:t"))), mm)
    k = v39.Construtor(ed, maths)

    # modelos intocados (cópias antes de qualquer marcação)
    leg_542 = unico("Figura 5.4.2 –", depois=sec_ser, antes=comp)
    img_542 = anterior(leg_542)
    assert imagem_de(img_542)
    fonte_542 = seguinte(leg_542)
    assert texto(fonte_542).strip().startswith("Fonte")
    modelo_img, modelo_leg, modelo_fonte = (copy.deepcopy(x) for x in (img_542, leg_542, fonte_542))

    # ---------------------------------------------------------------- Revisão: semente
    log.append("== Revisão: semente")
    p = unico("No treinamento de redes MLP, os pesos são ajustados")
    ed.trocar(p, v38.FRASE_ANTIGA, v38.FRASE_NOVA)
    v38.isolar(ed, p, "seed")
    v38.italico(p, "seed")
    v38.isolar(ed, p, "et al.", "Bouthillier et al.")
    v38.italico(p, "et al.", ", 2021)")

    # ---------------------------------------------------------------- Seção 4.1.4 e nova 4.1.5
    log.append("== Seção 4.1.4")
    corpo = unico("O desempenho de todos os modelos é quantificado pelo coeficiente")
    inserir_apos(k, corpo, "em relação à conversão medida.", FRASE_414)

    log.append("== Seção 4.1.5 (sementes)")
    tit_414 = unico("Avaliação de desempenho e linha de base")
    ultimo = unico("Para quantificar o ganho de cada arquitetura")
    leg_413 = unico("Tabela 4.1.3.1")
    tab_413 = seguinte(leg_413)
    assert tab_413.tag == W_TBL
    fonte_413 = seguinte(tab_413)
    assert texto(fonte_413).strip().startswith("Fonte"), texto(fonte_413)
    prox = seguinte(ultimo)
    while prox.tag == W_P and not texto(prox).strip():
        prox = seguinte(prox)
    assert texto(prox).strip().startswith("IMPLEMENTAÇÃO DO MODELO WHITE BOX"), texto(prox)[:60]
    novos = [v31.novo_paragrafo(tit_414, v38.TITULO)]
    for txt in (P1_SEMENTES, v38.P2):
        novos.append(v31.novo_paragrafo(corpo, txt))
    leg = legenda_copia(k, leg_413, "Tabela 4.1.5.1", v38.LEGENDA[2])
    novos.append(leg)
    tb = copy.deepcopy(tab_413)
    v31.limpar_copia(tb, sem_comentarios=True)
    for x in list(tb.iter(W_P)):
        for mm in list(x.iter(qn("m:oMath"), qn("m:oMathPara"))):
            mm.getparent().remove(mm)
    trs = tb.findall(qn("w:tr"))
    assert len(trs) == 4 and all(len(tr.findall(qn("w:tc"))) == 4 for tr in trs), len(trs)
    tb.remove(trs[2])   # fica a última (borda de baixo)
    trs = tb.findall(qn("w:tr"))
    run_cab = v38.primeiro_run(trs[0])
    run_corpo = next(r for tr in trs[1:] for r in tr.iter(W_R) if texto(r).strip())
    for i, (tr, linha) in enumerate(zip(trs, TABELA_SEMENTES)):
        for tc, txt in zip(tr.findall(qn("w:tc")), linha):
            v38.preencher_celula(tc, txt, run_cab if i == 0 else run_corpo)
    novos.append(tb)
    fonte = copy.deepcopy(fonte_413)
    v31.limpar_copia(fonte, sem_comentarios=True)
    novos.append(fonte)
    ancora = ultimo
    for el in novos:
        ancora.addnext(el)
        ancora = el
        ed.inserido(el)
    for trecho in ("white-box", "black-box"):
        v38.isolar(ed, novos[1], trecho)
        v38.italico(novos[1], trecho)
    v38.isolar(ed, novos[2], "et al.", "Bouthillier et al.")
    v38.italico(novos[2], "et al.")
    for tc in trs[0].findall(qn("w:tc"))[1:2]:   # "Black-box" do cabeçalho em itálico
        for r in tc.iter(W_R):
            rpr = r.find(qn("w:rPr"))
            if rpr is not None and rpr.find(qn("w:i")) is None:
                rpr.insert(0, etree.Element(qn("w:i")))

    # ---------------------------------------------------------------- Métodos do serial
    log.append("== Métodos do serial")
    k.acrescentar(unico("Como discutido anteriormente, a rede só é avaliada a partir de", depois=met_ser, antes=res),
                  FRASE_ACOPLAMENTO)
    k.reescrever(unico("A primeira operação garante que a conversão não diminua", depois=met_ser, antes=res), ERRO1)

    # ---------------------------------------------------------------- Resultados do serial
    log.append("== Resultados do serial")

    def u(inicio):
        return unico(inicio, depois=sec_ser, antes=comp)

    k.reescrever(u("Esta seção apresenta os resultados do modelo híbrido serial"), P_INTRO)
    k.reescrever(u("Nos Ensaios 7, 8 e 14, reservados para o teste cego, o RMSE foi de"), v39.P_TESTE)

    leg = u("Tabela 5.4.1 –")
    tb = seguinte(leg)
    assert tb.tag == W_TBL
    k.legenda(leg, LEG_551)
    nova = v39.copia_tabela(tb)
    assert [texto(c).strip() for c in v39.tcs(v39.linhas(nova)[0])][3:] == ["R2", "RMSE", "MAE", "Erro máximo"]
    v39.tirar_colunas(nova, [5])
    for tr, conj in zip(v39.linhas(nova)[1:], ("Treino", "Teste cego", "Global")):
        cs = v39.tcs(tr)
        assert texto(cs[0]).strip() == conj
        mod = v39.run_de(cs[2])
        k.celula(cs[2], str(int(v39.D["c"].loc[("hib", conj), "n"])), mod)
        k.celula(cs[3], C("hib", conj, "R2"), mod)
        k.celula(cs[4], C("hib", conj, "RMSE"), mod)
        k.celula(cs[5], C("hib", conj, "EMAX"), mod)
    k.trocar_tabela(tb, nova)

    p = u("A Figura 5.5.1 compara as curvas previstas")
    ed.trocar(p, "entre 0,014 e 0,018", f"entre {num(v39._hib_eta.min())} e {num(v39._hib_eta.max())}")
    ed.trocar(p, "de 0,025 a 0,123", f"de {num(v39._wb_eta.min())} a {num(v39._wb_eta.max())}")
    leg = u("Figura 5.4.1 –")
    v39.nova_imagem(doc, ed, anterior(leg), FIG39 / "fig_serial_2x2_texto_ensaios_01_07_08_14.png")

    ed.apagar(u("Como o teste cego contém apenas três ensaios"))
    ed.apagar(u("Entre as dez redes do comitê, a diferença"))

    leg = u("Tabela 5.4.2 –")
    tb = seguinte(leg)
    assert tb.tag == W_TBL
    k.legenda(leg, LEG_552)
    nova = v39.copia_tabela(tb)
    assert [texto(c).strip() for c in v39.tcs(v39.linhas(nova)[0])][3:] == ["RMSE", "MAE", "Erro máximo", "R²"]
    v39.tirar_colunas(nova, [4])
    for tr in v39.linhas(nova)[1:]:
        cs = v39.tcs(tr)
        e = texto(cs[0]).strip()
        mod = v39.run_de(cs[3])
        k.celula(cs[3], E("hib", e, "RMSE"), mod)
        k.celula(cs[4], E("hib", e, "EMAX"), mod)
        k.celula(cs[5], E("hib", e, "R2"), mod)
    k.trocar_tabela(tb, nova)

    p = u("O erro em E2 e E3 foi inferior ao do modelo white-box")
    ed.trocar(p, "(0,117 e 0,072;", f"({E('novo', 'E2', 'RMSE')} e {E('novo', 'E3', 'RMSE')};")
    ed.trocar(p, "em todos os instantes,", "em todos os instantes de amostragem,")
    p = u("Nessas condições, um modelo que respeita o balanço de ácido")
    ed.trocar(p, "(0,081 e 0,036)", f"({E('novo', 'E1', 'RMSE')} e {E('novo', 'E4', 'RMSE')})")
    k.acrescentar(p, v39.NOVOS_JUNTOS)
    leg = leg_542
    ed.trocar(leg, ", com os rótulos de E2 e E3 trocados em relação à planilha do laboratório", "")
    v39.nova_imagem(doc, ed, img_542, FIG39 / "fig_serial_2x2_ensaios_novos.png")

    # análise de sensibilidade, antes do fecho
    fecho = u("Portanto, o modelo híbrido serial superou o white-box")
    blocos = [k.paragrafo(fecho, SENS_15)]
    for rotulo, legenda_txt, original, novo_arq in (
            ("Figura 5.4.3", LEG_543, FIG_SENS / "sensibilidade_eta_hib.png", FIG40 / "sensibilidade_eta_serial_15min.png"),
            ("Figura 5.4.4", LEG_544, FIG_SENS / "sensibilidade_eta_hib_t0,5min.png", FIG40 / "sensibilidade_eta_serial_0,5min.png")):
        if rotulo == "Figura 5.4.4":
            blocos.append(k.paragrafo(fecho, SENS_05))
        blocos.append(imagem_copia(doc, modelo_img, original))
        blocos.append(imagem_copia(doc, modelo_img, novo_arq))
        nota = k.paragrafo(fecho, NOTA)
        vermelho(nota)
        blocos.append(nota)
        blocos.append(legenda_copia(k, modelo_leg, rotulo, legenda_txt))
        f = copy.deepcopy(modelo_fonte)
        v31.limpar_copia(f, sem_comentarios=True)
        blocos.append(f)
    for el in blocos:
        fecho.addprevious(el)
        ed.inserido(el)
    k.reescrever(fecho, v39.P_FIM + FECHO_EXTRA)

    # ---------------------------------------------------------------- Apêndice A
    log.append("== Apêndice A")

    def ua(inicio):
        return unico(inicio, depois=ap_a, antes=ap_b)

    ed.trocar(ua("Este apêndice detalha as etapas de desenvolvimento"),
              "a rede neural e a seleção da configuração, a seleção da configuração e",
              "a rede neural, a seleção da configuração e")
    k.reescrever(ua("O desempenho do modelo híbrido foi quantificado pelo coeficiente"), A_METRICAS)
    k.reescrever(ua("As métricas dos ensaios de treino medem a reprodução"), v39.A_TREINO)
    k.reescrever(ua("O modelo híbrido serial final, formado pelo comitê de dez redes"), v39.A_TESTE)

    leg = ua("Tabela A.12 –")
    tb = seguinte(leg)
    assert tb.tag == W_TBL
    k.legenda(leg, v39.LEG_A12)
    nova = v39.copia_tabela(tb)
    assert [texto(c).strip() for c in v39.tcs(v39.linhas(nova)[0])][3:] == ["R2", "RMSE", "MAE", "Erro máx."]
    v39.tirar_colunas(nova, [5])
    chaves = {"White-box": "novo", "MLP de referência (v1)": "v1", "MLP final (comitê de dez redes)": "hib"}
    modelo = None
    for tr in v39.linhas(nova)[1:]:
        cs = v39.tcs(tr)
        if texto(cs[0]).strip():
            modelo = chaves[texto(cs[0]).strip()]
        conj = texto(cs[1]).strip()
        mod = v39.run_de(cs[2])
        k.celula(cs[2], str(int(v39.D["c"].loc[(modelo, conj), "n"])), mod)
        k.celula(cs[3], C(modelo, conj, "R2"), mod)
        k.celula(cs[4], C(modelo, conj, "RMSE", 4), mod)
        k.celula(cs[5], C(modelo, conj, "EMAX", 4), mod)
    k.trocar_tabela(tb, nova)

    leg = ua("Figura A.11 –")
    v39.nova_imagem(doc, ed, anterior(leg), FIG39 / "fig_A11_teste_cego_curvas.png")

    leg = ua("Tabela A.13 –")
    tb = seguinte(leg)
    nova = v39.copia_tabela(tb)
    assert [texto(c).strip() for c in v39.tcs(v39.linhas(nova)[0])] == ["Ensaio", "White-box", "MLP de referência (v1)", "MLP final"]
    for tr in v39.linhas(nova)[1:]:
        cs = v39.tcs(tr)
        e = int(texto(cs[0]).strip())
        for c, mod_ in zip(cs[1:], ("novo", "v1", "hib")):
            k.celula(c, E(mod_, e, "RMSE", 4))
    k.trocar_tabela(tb, nova)

    k.reescrever(ua("O modelo final foi melhor que a referência nos Ensaios 8 e 14"), v39.A_7)
    ed.apagar(ua("Um ponto de atenção que deve ser analisado"))
    leg = ua("Figura A.12 –")
    img, fonte = anterior(leg), seguinte(leg)
    assert imagem_de(img) and texto(fonte).strip().startswith("Fonte"), texto(fonte)
    for el in (img, leg, fonte):
        ed.apagar(el)

    # ---------------------------------------------------------------- Apêndice B
    log.append("== Apêndice B")
    k.acrescentar(unico("Este apêndice reúne os resultados completos dos modelos"), B_INTRO)
    for sec, intro, fig, tab_conv, tab_met, pontos, chave_pts, arquivo in (
            ("B.5", B5_INTRO, "Figura B.5 –", "Tabela B.9 –", "Tabela B.10 –",
             ("(sete pontos por ensaio)", "(oito pontos por ensaio, com o instante inicial)"), "p16", "fig_serial_4x4_todos.png"),
            ("B.6", B6_INTRO, "Figura B.6 –", "Tabela B.11 –", "Tabela B.12 –",
             ("(seis pontos por ensaio)", "(sete pontos por ensaio, com o instante inicial)"), "pn", "fig_serial_2x2_ensaios_novos.png")):
        k.reescrever(unico(f"A Figura {sec} apresenta as curvas previstas pelo modelo híbrido serial"), intro)
        v39.nova_imagem(doc, ed, anterior(unico(fig)), FIG39 / arquivo)

        leg = unico(tab_conv)
        ed.trocar(leg, "em cada instante de amostragem", "no instante inicial e em cada instante de amostragem")
        tb = seguinte(leg)
        assert tb.tag == W_TBL
        nova = v39.copia_tabela(tb)
        cab = [texto(c).strip() for c in v39.tcs(v39.linhas(nova)[0])]
        assert cab[:3] == ["Ensaio", "Conversão", "0,5 min"], cab
        v39.inserir_coluna(nova, 2)
        v39.larguras_conversao(nova)
        pts = v39.D[chave_pts]
        ensaio = None
        for i, tr in enumerate(v39.linhas(nova)):
            cs = v39.tcs(tr)
            if i == 0:
                k.celula(cs[2], "10⟨sup:−6⟩ min")
                continue
            if texto(cs[0]).strip():
                ensaio = texto(cs[0]).strip().rstrip("*")
            tipo = texto(cs[1]).strip()
            e = ensaio if chave_pts == "pn" else int(ensaio)
            s = pts[(pts["ensaio"].astype(str) == str(e)) & (pts["t_min"] == 1e-6)].iloc[0]
            casas_med = len(texto(cs[3]).strip().split(",")[1])
            if tipo == "Medida":
                assert s["XZn"] == 0.0
                k.celula(cs[2], num(0.0, casas_med))
            else:
                assert tipo == "Prevista", tipo
                k.celula(cs[2], num(s["X_hib"], 3))
        k.trocar_tabela(tb, nova)

        leg = unico(tab_met)
        ed.trocar(leg, *pontos)
        tb = seguinte(leg)
        nova = v39.copia_tabela(tb)
        assert [texto(c).strip() for c in v39.tcs(v39.linhas(nova)[0])][3:] == ["RMSE", "MAE", "Erro máximo", "R²"]
        v39.tirar_colunas(nova, [4])
        for tr in v39.linhas(nova)[1:]:
            cs = v39.tcs(tr)
            e = texto(cs[0]).strip().rstrip("*")
            e = e if chave_pts == "pn" else int(e)
            mod = v39.run_de(cs[3])
            k.celula(cs[3], E("hib", e, "RMSE"), mod)
            k.celula(cs[4], E("hib", e, "EMAX"), mod)
            k.celula(cs[5], E("hib", e, "R2"), mod)
        k.trocar_tabela(tb, nova)

    # ---------------------------------------------------------------- Referências
    log.append("== Referências")
    bortot = unico("BORTOT COELHO, F. E. Desenvolvimento e validação")
    modelo_ref = unico("BRADLEY, W.; KIM, J.")   # periódico em itálico no meio
    rr = [r for r in modelo_ref if r.tag == W_R and texto(r)]
    assert len(rr) >= 3, [texto(r) for r in rr]
    pref = v31.novo_paragrafo(modelo_ref, v38.REF[0])
    pref.append(v31.Editor._run_novo(rr[1], v38.REF[1]))
    pref.append(v31.Editor._run_novo(rr[2], v38.REF[2]))
    bortot.addnext(pref)
    ed.inserido(pref)
    for inicio in ("FAREA, A.; YLI-HARJA", "TERVEN, J.; CORDOVA-ESPARZA"):
        ed.apagar(unico(inicio))

    if not marcado:
        assert v24.ids_de_comentario(body) == comentarios, "marca de comentário perdida"
        usados = {b.get(v39.R_EMBED) for b in body.iter(v39.A_BLIP)}
        for rid, rel in list(doc.part.rels.items()):
            if rel.reltype.endswith("/image") and rid not in usados:
                doc.part.drop_rel(rid)
    return doc, log


def main() -> None:
    doc, log = gerar(True)
    doc.save(MARCADO)
    print("gravado:", MARCADO.name)
    doc, _ = gerar(False)
    doc.save(LIMPO)
    print("gravado:", LIMPO.name)
    print("\n".join(log))


if __name__ == "__main__":
    main()
