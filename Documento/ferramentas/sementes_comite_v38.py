"""Gera a v38 a partir da `RELATÓRIO FINAL LOP - GRUPO-10.docx` (que não é alterada).

Pedido de 25/11/2026: o documento não explicava o que é uma semente nem tinha, em Métodos, o protocolo comum de
sementes e comitê, embora todas as seções de modelo usem os dois (42 a 51, comitê de 10 ou 5 membros).

1. Revisão (parágrafo do treinamento de redes MLP): a última frase ("Como os pesos iniciais e a ordem dos lotes são
   sorteados...") vira uma explicação curta do que é a semente e de por que se compara a média de várias
   (Bouthillier et al., 2021). O parágrafo do comitê, mais adiante, fica como está.
2. Métodos: nova Seção 4.1.5 "Sementes e comitê de modelos", no fim da seção comum, com dois parágrafos e a
   Tabela 4.1.5.1 (sementes na seleção e no comitê final de cada modelo; o white-box é determinístico).
3. Referências: BOUTHILLIER et al. (2021), entre BORTOT COELHO e BRADLEY.

Números conferidos no código e no texto do documento: black-box `mlp_puro_xzn.py` (SEMENTES_CV = 42–44,
SEMENTES_ENSEMBLE = 42–51); serial `fase_b_optuna_hpo.py` (busca 42–44, finalistas 42–51) e Seção 4.6.6; PINN
Seções 4.4.4/4.4.5 (três sementes por configuração; comitê 42–46); paralelo Seções 4.5.3 (validação com dez
sementes; comitê 42–51; a semente só muda os reinícios do otimizador).

Saídas: `RELATÓRIO FINAL LOP_v38.docx` (alterações controladas, autor "Atualização v38") e `..._v38_limpo.docx`.
Uso: python sementes_comite_v38.py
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
import marcar_grupo_v21 as m  # noqa: E402

DOC_DIR = v24.DOC_DIR
BASE = DOC_DIR / "RELATÓRIO FINAL LOP - GRUPO-10.docx"
MARCADO = DOC_DIR / "RELATÓRIO FINAL LOP_v38.docx"
LIMPO = DOC_DIR / "RELATÓRIO FINAL LOP_v38_limpo.docx"
W_P, W_TBL, W_R, W_T = v24.W_P, v24.W_TBL, v24.W_R, v24.W_T
W_DEL = v31.W_DEL
texto = v24.texto
v31.AUTOR, v31.DATA = "Atualização v38", "2026-11-25T12:00:00Z"

# ------------------------------------------------------------------------------------------------- textos
FRASE_ANTIGA = ("Como os pesos iniciais e a ordem dos lotes são sorteados, redes idênticas treinadas com sementes "
                "diferentes chegam a soluções distintas.")
# o trecho em itálico ("seed") é separado depois
FRASE_NOVA = (
    "Parte desse treinamento é aleatória, pois os pesos iniciais e a divisão dos dados em mini-lotes são sorteados. "
    "Esses sorteios são feitos por um gerador de números pseudoaleatórios, que repete sempre a mesma sequência a "
    "partir de um mesmo valor inicial, chamado semente (seed). Fixar a semente torna o treinamento reprodutível, "
    "mas redes com a mesma configuração e sementes diferentes chegam a soluções distintas, e essa diferença pode ser "
    "da mesma ordem que a diferença entre duas configurações. Por isso, ao comparar configurações, recomenda-se "
    "repetir o treinamento com várias sementes e comparar as médias (Bouthillier et al., 2021).")

TITULO = "Sementes e comitê de modelos"
P1 = (
    "Com exceção do white-box, que é determinístico, todos os modelos têm etapas sorteadas no treinamento. Nas redes "
    "neurais do black-box, da PINN e do modelo serial, a semente define os pesos iniciais e os demais sorteios do "
    "treinamento, como a divisão dos dados em mini-lotes. No processo gaussiano do modelo paralelo, ela altera apenas "
    "os pontos de partida dos reinícios do otimizador (Seção 4.5.3). Para que os resultados possam ser reproduzidos, "
    "todos os sorteios foram controlados por sementes fixas, numeradas a partir de 42 e iguais em todos os modelos.")
P2 = (
    "As sementes entram em duas etapas. Na escolha da configuração, feita pela validação cruzada por ensaio "
    "(Seção 4.1.1), cada configuração foi treinada com mais de uma semente em cada dobra e recebeu como nota a média "
    "entre elas, para que a escolha não dependesse de um sorteio favorável (Bouthillier et al., 2021). No modelo "
    "final, em vez de uma única rede, treinou-se um comitê de membros com a configuração escolhida e sementes "
    "diferentes, todos com os 13 ensaios de treino, e a previsão é a média das previsões dos membros (Hansen; "
    "Salamon, 1990; Lakshminarayanan; Pritzel; Blundell, 2017). A dispersão entre os membros indica a incerteza do "
    "modelo, e o número de membros foi fixado antes da consulta ao teste cego. A Tabela 4.1.5.1 resume as sementes "
    "usadas em cada modelo, e os detalhes estão nas seções de cada um.")
LEGENDA = ("Tabela 4.1.5.1", " – ", "Sementes usadas na escolha da configuração e no comitê final de cada modelo")
TABELA = [
    ["Etapa", "Black-box", "PINN", "Paralelo cooperativo", "Serial"],
    ["Escolha da configuração", "3 (42 a 44)", "3", "10",
     "3 (42 a 44) na busca e 10 (42 a 51) nas cinco melhores"],
    ["Comitê final", "10 redes (42 a 51)", "5 redes (42 a 46)", "10 processos gaussianos (42 a 51)",
     "10 redes (42 a 51)"],
]
REF = ("BOUTHILLIER, X. et al. Accounting for variance in machine learning benchmarks. ",
       "Proceedings of Machine Learning and Systems", ", v. 3, p. 747-769, 2021.")


# ------------------------------------------------------------------------------------------------- auxiliares
def italico(p, trecho: str, seguinte: str | None = None) -> None:
    """Põe em itálico o run (já isolado) cujo texto é exatamente `trecho` (e, se dado, seguido de `seguinte`)."""
    rs = [r for r in p.iter(W_R) if not any(x.tag == W_DEL for x in r.iterancestors())]
    for i, r in enumerate(rs):
        if texto(r) == trecho and (seguinte is None or "".join(texto(x) for x in rs[i + 1:]).startswith(seguinte)):
            rpr = r.find(qn("w:rPr"))
            if rpr is None:
                rpr = etree.Element(qn("w:rPr"))
                r.insert(0, rpr)
            if rpr.find(qn("w:i")) is None:
                rpr.insert(0, etree.Element(qn("w:i")))
            return
    raise AssertionError(trecho)


def isolar(ed, p, trecho: str, contexto: str | None = None) -> None:
    """Divide os runs para que `trecho` (dentro de `contexto`, se dado) fique sozinho num run."""
    total = texto(p)
    ctx = contexto or trecho
    a = total.find(ctx)
    assert a >= 0 and total.find(ctx, a + 1) < 0, ctx
    a += ctx.index(trecho)
    # depois da troca, o trecho está dentro de um w:ins (marcado) ou solto (limpo)
    alvo = None
    pos = 0
    for r in p.iter(W_R):
        if any(x.tag == W_DEL for x in r.iterancestors()):
            continue
        n = len(texto(r))
        if pos <= a < pos + n:
            alvo, ini = r, pos
            break
        pos += n
    assert alvo is not None
    k0, k1 = a - ini, a - ini + len(trecho)
    if k1 < len(texto(alvo)):
        _dividir_mesmo_pai(alvo, k1)
    if k0 > 0:
        _dividir_mesmo_pai(alvo, k0)


def _dividir_mesmo_pai(r, k: int):
    """Como Editor._dividir, mas se o run estiver num w:ins o pedaço novo vai no mesmo w:ins."""
    novo = copy.deepcopy(r)
    t0, t1 = r.find(W_T), novo.find(W_T)
    s = t0.text
    t0.text, t1.text = s[:k], s[k:]
    t0.set(v31.XML_SPACE, "preserve")
    t1.set(v31.XML_SPACE, "preserve")
    r.addnext(novo)
    return novo


def preencher_celula(tc, txt: str, modelo_run) -> None:
    ps = tc.findall(W_P)
    for p in ps[1:]:
        tc.remove(p)
    p = ps[0]
    for ch in list(p):
        if ch.tag != qn("w:pPr"):
            p.remove(ch)
    p.append(v31.Editor._run_novo(modelo_run, txt))


def primeiro_run(el):
    return next(r for r in el.iter(W_R) if texto(r).strip())


# ------------------------------------------------------------------------------------------------- geração
def gerar(marcado: bool):
    log: list[str] = []
    ed = v31.Editor(marcado, log)
    ed.rid = 980000
    doc = m.abrir(BASE)
    body = doc.element.body
    m.desembrulhar(body)
    m.garantir_rpr(body)
    log.append(f"(marcas de comentário repetidas retiradas: {v31.tirar_marcas_repetidas(body)})")
    comentarios = v24.ids_de_comentario(body)
    G = [el for el in body if el.tag in (W_P, W_TBL)]

    def unico(inicio: str):
        hits = [el for el in G if texto(el).strip().startswith(inicio)]
        assert len(hits) == 1, (inicio, len(hits))
        return hits[0]

    # 1. Revisão: a frase das sementes vira a explicação
    log.append("== Revisão: treinamento de redes MLP")
    p = unico("No treinamento, os pesos são ajustados pela retropropagação do erro")
    ed.trocar(p, FRASE_ANTIGA, FRASE_NOVA)
    isolar(ed, p, "seed")
    italico(p, "seed")
    isolar(ed, p, "et al.", "Bouthillier et al.")
    italico(p, "et al.", ", 2021)")

    # 2. Métodos: Seção 4.1.5 depois do último parágrafo da 4.1.4
    log.append("== Métodos: nova Seção 4.1.5")
    tit_414 = unico("Avaliação de desempenho e linha de base")
    corpo = unico("O desempenho de todos os modelos é quantificado pelo coeficiente")
    ultimo = unico("Para quantificar o ganho de cada arquitetura")
    leg_413 = unico("Tabela 4.1.3.1")
    tab_413 = leg_413.getnext()
    assert tab_413.tag == W_TBL
    fonte_413 = tab_413.getnext()
    assert texto(fonte_413).strip().startswith("Fonte"), texto(fonte_413)
    # o próximo título (4.2) tem de vir logo depois
    prox = ultimo.getnext()
    while prox.tag == W_P and not texto(prox).strip():
        prox = prox.getnext()
    assert texto(prox).strip().startswith("IMPLEMENTAÇÃO DO MODELO WHITE BOX"), texto(prox)[:60]

    novos = []
    tit = v31.novo_paragrafo(tit_414, TITULO)
    novos.append(tit)
    for txt in (P1, P2):
        novos.append(v31.novo_paragrafo(corpo, txt))
    # legenda: mesma formatação da 4.1.3.1 (rótulo em negrito)
    leg = copy.deepcopy(leg_413)
    v31.limpar_copia(leg, sem_comentarios=True)
    runs = [r for r in leg if r.tag == W_R and texto(r)]
    assert len(runs) >= 3
    for r, txt in zip(runs[:3], LEGENDA):
        r.find(W_T).text = txt
    for r in runs[3:]:
        leg.remove(r)
    novos.append(leg)
    # tabela: cópia da 4.1.3.1 (mesmas 5 colunas), com 2 linhas de dados
    tb = copy.deepcopy(tab_413)
    v31.limpar_copia(tb, sem_comentarios=True)
    for x in list(tb.iter(W_P)):
        for mm in list(x.iter(qn("m:oMath"), qn("m:oMathPara"))):
            mm.getparent().remove(mm)
    trs = tb.findall(qn("w:tr"))
    assert len(trs) == 4, len(trs)
    tb.remove(trs[3])
    trs = trs[:3]
    run_cab = primeiro_run(trs[0])
    run_corpo = next(r for tr in trs[1:] for r in tr.iter(W_R) if texto(r).strip())
    for i, (tr, linha) in enumerate(zip(trs, TABELA)):
        tcs = tr.findall(qn("w:tc"))
        assert len(tcs) == 5, len(tcs)
        for tc, txt in zip(tcs, linha):
            preencher_celula(tc, txt, run_cab if i == 0 else run_corpo)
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
        isolar(ed, novos[1], trecho)
        italico(novos[1], trecho)
    isolar(ed, novos[2], "et al.", "Bouthillier et al.")
    italico(novos[2], "et al.")
    # nas células, black-box também em itálico, como no resto do documento
    for tc in trs[0].findall(qn("w:tc"))[1:2]:
        for r in tc.iter(W_R):
            rpr = r.find(qn("w:rPr"))
            if rpr is not None and rpr.find(qn("w:i")) is None:
                rpr.insert(0, etree.Element(qn("w:i")))

    # 3. Referência
    log.append("== Referências")
    bortot = unico("BORTOT COELHO, F. E. Desenvolvimento e validação")
    assert texto(bortot.getnext()).strip().startswith("BRADLEY") or not texto(bortot.getnext()).strip()
    modelo_ref = unico("BERGSTRA, J.; BENGIO, Y. Random search")
    rr = [r for r in modelo_ref if r.tag == W_R and texto(r)]
    pref = v31.novo_paragrafo(modelo_ref, REF[0])
    pref.append(v31.Editor._run_novo(rr[1], REF[1]))
    pref.append(v31.Editor._run_novo(rr[2], REF[2]))
    # mesmo espaçamento: se há parágrafo vazio entre as referências, repete-o
    vazio = bortot.getnext()
    if not texto(vazio).strip() and vazio.tag == W_P:
        v_novo = copy.deepcopy(vazio)
        vazio.addnext(pref)
        pref.addnext(v_novo)
        ed.inserido(pref)
        ed.inserido(v_novo)
    else:
        bortot.addnext(pref)
        ed.inserido(pref)

    if not marcado:
        assert v24.ids_de_comentario(body) == comentarios, "marca de comentário perdida"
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
