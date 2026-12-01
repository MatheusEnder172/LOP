"""Gera a v31 a partir da `RELATÓRIO FINAL LOP - GRUPO-7.docx` (que não é alterada).

Pedido de 18/11/2026 (o orientador achou o Apêndice B longo demais):
- saem inteiras as Seções B.1 (seleção da configuração), B.3 (variantes testadas depois da seleção) e
  B.4 (previsão a priori dos ensaios novos);
- a B.2 (desempenho do modelo final no teste cego) vai para o Apêndice A, como Seção A.9, com uma frase que diz
  o que era a configuração de referência (v1);
- o que ficaria solto no resto do texto vira uma frase curta ou some: remissões da 4.6, A.7, 5.5 e do próprio
  Apêndice B, uma frase na A.8 sobre as variantes descartadas, o teto de treino na A.2 e o resultado da
  seleção na A.7;
- o Apêndice B fica só com os resultados completos dos modelos (B.5–B.10 viram B.1–B.6, com figuras, tabelas e
  remissões renumeradas).

Saídas: `RELATÓRIO FINAL LOP_v31.docx` (alterações controladas do Word, autor "Atualização v31": riscado = sai,
sublinhado = entra; as cores que já vinham no GRUPO-7 ficam como estão) e `..._v31_limpo.docx` (tudo aplicado).
Uso: python apendice_b_v31.py
"""

from __future__ import annotations

import copy
import re
import sys
from pathlib import Path

from docx.oxml.ns import qn
from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adequar_grupo4_v24 as v24  # noqa: E402
import marcar_grupo_v21 as m  # noqa: E402

DOC_DIR = v24.DOC_DIR
BASE = DOC_DIR / "RELATÓRIO FINAL LOP - GRUPO-7.docx"
MARCADO = DOC_DIR / "RELATÓRIO FINAL LOP_v31.docx"
LIMPO = DOC_DIR / "RELATÓRIO FINAL LOP_v31_limpo.docx"
W_P, W_TBL, W_R, W_T, M_R, M_T = v24.W_P, v24.W_TBL, v24.W_R, v24.W_T, v24.M_R, v24.M_T
texto = v24.texto
AUTOR, DATA = "Atualização v31", "2026-11-18T12:00:00Z"
W_INS, W_DEL = qn("w:ins"), qn("w:del")
MARCAS_COMENTARIO = (qn("w:commentRangeStart"), qn("w:commentRangeEnd"))
XML_SPACE = "{http://www.w3.org/XML/1998/namespace}space"

# ------------------------------------------------------------------------------------------------- textos novos
INTRO_A_ANTIGO = " e a seleção da configuração."
INTRO_A_NOVO = ", a seleção da configuração e o desempenho do modelo final no teste cego."
TETO_TREINO = " e de 0,0142 nos 91 pontos dos 13 ensaios de treino"
SELECAO = (" Com dez sementes, a configuração escolhida teve RMSE fora da dobra de 0,0326 ± 0,0050, contra "
           "0,0363 ± 0,0053 da escolhida no primeiro estágio.")
VARIANTES = ("Depois da seleção, foram testadas ainda duas penalizações físicas na função de perda e um ajuste fino "
             "da rede feito diretamente na conversão medida, e nenhum deles teve ganho confiável na validação "
             "cruzada, de modo que a configuração final foi mantida.")
V1 = (" A configuração de referência, indicada como MLP de referência (v1) nas Tabelas A.12 e A.13, é a primeira "
      "versão da rede, definida antes da busca de hiperparâmetros, com duas camadas ocultas de 64 e 32 neurônios, "
      "ativação GELU, normalização de camada e parada antecipada.")
INTRO_B = ("Este apêndice reúne os resultados completos dos modelos white-box (Seções B.1 e B.2), black-box "
           "(Seções B.3 e B.4) e híbrido serial (Seções B.5 e B.6), resumidos nas Seções 5.1, 5.2 e 5.5, com as "
           "curvas, as métricas e a conversão de zinco medida e prevista em cada instante, nos 16 ensaios de "
           "Bortot Coelho (2017) e nos quatro ensaios novos. Os erros estão na mesma escala da conversão de zinco, "
           "adimensional e entre 0 e 1.")

# renumeração do Apêndice B (rótulos antigos -> novos)
TAB_B = {18: 1, 19: 2, 20: 3, 14: 4, 15: 5, 16: 6, 17: 7, 10: 8, 11: 9, 12: 10, 13: 11}
FIG_B = {13: 1, 12: 2, 11: 3}
SEC_B = {5: 1, 6: 2, 7: 3, 8: 4, 9: 5, 10: 6}


# ------------------------------------------------------------------------------------------------- editor
class Editor:
    """Mesmas operações nos dois modos: `marcado` grava alterações controladas; senão, edita direto."""

    def __init__(self, marcado: bool, log: list[str]):
        self.marcado, self.log, self.rid = marcado, log, 910000

    # --- marcas de revisão
    def _attrs(self) -> dict:
        self.rid += 1
        return {qn("w:id"): str(self.rid), qn("w:author"): AUTOR, qn("w:date"): DATA}

    def _envolver(self, el, tipo):
        w = etree.Element(tipo, self._attrs())
        el.addprevious(w)
        w.append(el)
        if tipo == W_DEL:
            for t in list(el.iter(W_T)):
                t.tag = qn("w:delText")
            for t in list(el.iter(qn("w:instrText"))):
                t.tag = qn("w:delInstrText")
        return w

    def _marca_paragrafo(self, p, tipo):
        ppr = p.find(qn("w:pPr"))
        if ppr is None:
            ppr = etree.Element(qn("w:pPr"))
            p.insert(0, ppr)
        rpr = ppr.find(qn("w:rPr"))
        if rpr is None:
            rpr = etree.Element(qn("w:rPr"))
            depois = next((c for c in ppr if c.tag in (qn("w:sectPr"), qn("w:pPrChange"))), None)
            if depois is not None:
                depois.addprevious(rpr)
            else:
                ppr.append(rpr)
        rpr.insert(0, etree.Element(tipo, self._attrs()))

    def _marca_tudo(self, el, tipo):
        for r in list(el.iter(W_R, M_R)):
            if any(a.tag in (W_INS, W_DEL) for a in r.iterancestors()):
                continue
            self._envolver(r, tipo)
        for p in list(el.iter(W_P)):
            self._marca_paragrafo(p, tipo)
        for tr in el.iter(qn("w:tr")):
            trpr = tr.find(qn("w:trPr"))
            if trpr is None:
                trpr = etree.Element(qn("w:trPr"))
                ex = tr.find(qn("w:tblPrEx"))
                (ex.addnext if ex is not None else (lambda x: tr.insert(0, x)))(trpr)
            trpr.append(etree.Element(tipo, self._attrs()))

    # --- elementos inteiros
    def apagar(self, el, guardar_comentarios: bool = True):
        self.log.append(f"− {texto(el).strip()[:90] or '[figura ou parágrafo vazio]'}")
        if self.marcado:
            self._marca_tudo(el, W_DEL)
        else:
            if guardar_comentarios:
                v24.guardar_marcas(el)
            el.getparent().remove(el)

    def inserido(self, el):
        self.log.append(f"+ {texto(el).strip()[:90] or '[figura]'}")
        if self.marcado:
            self._marca_tudo(el, W_INS)

    # --- trechos dentro de um parágrafo
    @staticmethod
    def _runs(p, a: int, b: int) -> list:
        """Runs (filhos diretos) que cobrem exatamente [a, b) do texto visível, divididos se preciso."""
        pos, alvo = 0, []
        for ch in list(p):
            n = len(texto(ch))
            ini, fim = pos, pos + n
            pos = fim
            if n == 0 or fim <= a or ini >= b:
                continue
            assert ch.tag == W_R, f"trecho atravessa {ch.tag} em {texto(p)[:60]!r}"
            ts = ch.findall(W_T)
            assert len(ts) == 1, "run com mais de um w:t"
            r = ch
            if ini < a:
                r = Editor._dividir(r, a - ini)
                ini = a
            if fim > b:
                Editor._dividir(r, b - ini)
            alvo.append(r)
        assert texto(p)[a:b] == "".join(texto(r) for r in alvo)
        return alvo

    @staticmethod
    def _dividir(r, k: int):
        """Divide o run em k; devolve o pedaço da direita (o da esquerda fica no lugar)."""
        novo = copy.deepcopy(r)
        t0, t1 = r.find(W_T), novo.find(W_T)
        s = t0.text
        t0.text, t1.text = s[:k], s[k:]
        t0.set(XML_SPACE, "preserve")
        t1.set(XML_SPACE, "preserve")
        r.addnext(novo)
        return novo

    @staticmethod
    def _run_novo(modelo, txt: str):
        n = copy.deepcopy(modelo)
        for ch in list(n):
            if ch.tag != qn("w:rPr"):
                n.remove(ch)
        t = etree.SubElement(n, W_T)
        t.text = txt
        t.set(XML_SPACE, "preserve")
        return n

    def trocar_em(self, p, a: int, b: int, novo: str):
        runs = self._runs(p, a, b)
        antigo = "".join(texto(r) for r in runs)
        n = self._run_novo(runs[0], novo) if novo else None
        if self.marcado:
            ult = None
            for r in runs:
                ult = self._envolver(r, W_DEL)
            if n is not None:
                ult.addnext(n)
                self._envolver(n, W_INS)
        else:
            if n is not None:
                runs[-1].addnext(n)
            for r in runs:
                r.getparent().remove(r)
        self.log.append(f"   «{antigo[:60]}» -> «{novo[:60]}»")

    def trocar(self, p, antigo: str, novo: str):
        total = texto(p)
        a = total.find(antigo)
        assert a >= 0, f"não encontrado: {antigo!r} em {total[:70]!r}"
        assert total.find(antigo, a + 1) < 0, f"mais de uma ocorrência: {antigo!r}"
        self.trocar_em(p, a, a + len(antigo), novo)

    def acrescentar(self, p, depois_de: str | None, novo: str):
        """Texto novo logo depois de `depois_de` (None = no fim do parágrafo), com a formatação do caractere anterior."""
        total = texto(p)
        if depois_de is None:
            k = len(total.rstrip())
        else:
            k = total.find(depois_de)
            assert k >= 0 and total.find(depois_de, k + 1) < 0, depois_de
            k += len(depois_de)
        ref = self._runs(p, k - 1, k)[-1]
        n = self._run_novo(ref, novo)
        ref.addnext(n)
        if self.marcado:
            self._envolver(n, W_INS)
        self.log.append(f"   + «{novo.strip()[:80]}»")

    def renumerar(self, p, rotulos: bool = True, secoes: bool = True, titulo: bool = False):
        """Troca os rótulos do Apêndice B pelo mapa novo (da direita para a esquerda, para as posições valerem)."""
        total = texto(p)
        achados = []
        if rotulos or secoes:
            for k in re.finditer(r"(Tabelas?|Figuras?|Seç(?:ão|ões)) B\.(\d+)", total):
                tipo, num = k.group(1), int(k.group(2))
                mapa = TAB_B if tipo.startswith("Tab") else FIG_B if tipo.startswith("Fig") else SEC_B
                if (tipo.startswith("Se") and not secoes) or (not tipo.startswith("Se") and not rotulos):
                    continue
                if num in mapa:
                    achados.append((k.start(2), k.end(2), str(mapa[num])))
        if titulo:
            k = re.match(r"B\.(\d+) ", total)
            achados.append((k.start(1), k.end(1), str(SEC_B[int(k.group(1))])))
        for a, b, novo in sorted(achados, reverse=True):
            self.trocar_em(p, a, b, novo)
        return len(achados)


# ------------------------------------------------------------------------------------------------- auxiliares
def novo_paragrafo(modelo, txt: str):
    """Parágrafo com a formatação de parágrafo e do primeiro run de `modelo`."""
    p = etree.Element(W_P)
    ppr = modelo.find(qn("w:pPr"))
    if ppr is not None:
        ppr = copy.deepcopy(ppr)
        rpr = ppr.find(qn("w:rPr"))
        if rpr is not None:
            for x in list(rpr):
                if x.tag in (W_INS, W_DEL):
                    rpr.remove(x)
        p.append(ppr)
    run = next(r for r in modelo if r.tag == W_R and texto(r))
    p.append(Editor._run_novo(run, txt))
    return p


def limpar_copia(el, sem_comentarios: bool):
    for x in list(el.iter(qn("w:bookmarkStart"), qn("w:bookmarkEnd"))):
        x.getparent().remove(x)
    if sem_comentarios:
        for x in list(el.iter(*MARCAS_COMENTARIO)):
            x.getparent().remove(x)
        for r in list(el.iter(W_R)):
            if r.find(qn("w:commentReference")) is not None:
                r.getparent().remove(r)


def tirar_marcas_repetidas(body) -> int:
    """O GRUPO-7 repete o fim e a referência dos comentários 160–162 (tabela 5.1.2); o Word não abre assim.

    Fica a primeira ocorrência de cada marca; as repetidas saem.
    """
    n = 0
    for tag in ("w:commentRangeStart", "w:commentRangeEnd"):
        vistos = set()
        for x in list(body.iter(qn(tag))):
            i = x.get(qn("w:id"))
            if i in vistos:
                x.getparent().remove(x)
                n += 1
            vistos.add(i)
    vistos = set()
    for x in list(body.iter(qn("w:commentReference"))):
        i = x.get(qn("w:id"))
        if i in vistos:
            r = x.getparent()
            r.getparent().remove(r) if not texto(r) else r.remove(x)
            n += 1
        vistos.add(i)
    return n


def achar(G, inicio: str, a_partir: int = 0) -> int:
    hits = [i for i, el in enumerate(G) if i >= a_partir and texto(el).strip().startswith(inicio)]
    assert len(hits) >= 1, inicio
    return hits[0]


# ------------------------------------------------------------------------------------------------- principal
def gerar(marcado: bool) -> tuple:
    log: list[str] = []
    ed, direto = Editor(marcado, log), Editor(False, [])
    doc = m.abrir(BASE)
    body = doc.element.body
    m.desembrulhar(body)
    m.garantir_rpr(body)
    assert tirar_marcas_repetidas(body) == 6
    comentarios = v24.ids_de_comentario(body)
    G = [el for el in body if el.tag in (W_P, W_TBL)]

    i_apA = achar(G, "APÊNDICE A - DETALHAMENTO")
    i_apB = achar(G, "APÊNDICE B - RESULTADOS COMPLEMENTARES")
    i_apC = achar(G, "APÊNDICE C -")
    b = {k: achar(G, f"B.{k} ", i_apB) for k in range(1, 11)}
    a8, a7, a2 = (achar(G, f"A.{k} ", i_apA) for k in (8, 7, 2))
    assert i_apA < a2 < a7 < a8 < i_apB < b[1] < b[2] < b[3] < b[4] < b[5] < i_apC
    for k in (1, 2, 3, 4):   # nada de quebra de seção no que sai
        for el in G[b[k]:b[k + 1]]:
            assert el.find(".//" + qn("w:sectPr")) is None
    # tudo fica guardado antes de mexer (as listas não mudam de índice)
    B1, B2, B3, B4 = G[b[1]:b[2]], G[b[2]:b[3]], G[b[3]:b[4]], G[b[4]:b[5]]
    fim_A8 = G[i_apB - 1]
    assert texto(fim_A8).startswith("As métricas dos ensaios de treino medem")

    def P(inicio, de=0, ate=None):
        i = achar(G, inicio, de)
        assert ate is None or i < ate, inicio
        return G[i]

    # ---- Métodos (4.6) e Resultados (5.1, 5.5)
    log.append("== Seção 4.6")
    ed.trocar(P("A positividade da taxa é a única restrição"), " (Seção B.3)", "")
    ed.trocar(P("Primeiramente, é escolhida a malha temporal de cálculo"), "Figura B.2", "Figura A.2")
    log.append("== Seção 5.1 (remissão ao apêndice)")
    ed.trocar(P("Mantendo a comparação com as abordagens seguintes"), "Apêndice B5", "Apêndice B (Seção B.1)")
    log.append("== Seção 5.5")
    ed.trocar(P("Nos Ensaios 7, 8 e 14, reservados para o teste cego, o RMSE foi de 0,020"), "(Tabela B.1)", "(Seção A.2)")
    ed.renumerar(P("A Figura 5.5.1 compara as curvas previstas"))
    ed.renumerar(P("Como o teste cego contém apenas três ensaios, a capacidade de previsão foi avaliada também pela "
                   "validação cruzada por ensaio (Seções 4.6.3"))
    ed.trocar(P("O modelo foi confrontado também com quatro ensaios novos"), " (Seção B.4)", "")

    # ---- Apêndice A
    log.append("== Apêndice A")
    ed.trocar(G[i_apA + 1], INTRO_A_ANTIGO, INTRO_A_NOVO)
    ed.acrescentar(P("Com os parâmetros ótimos de cada ensaio, a conversão reconstruída", a2), "nos 112 pontos", TETO_TREINO)
    ed.trocar(P("Assim, o segundo estágio foi definido a partir do que o primeiro mostrou", a7), " (Seção B.1)", "")
    ed.acrescentar(P("A sequência completa de seleção está resumida na Figura A.9(b)", a7), None, SELECAO)
    p_somente = P("Somente depois de treinado e salvo o comitê", a8)
    p_var = novo_paragrafo(p_somente, VARIANTES)
    p_somente.addprevious(p_var)
    ed.inserido(p_var)

    # A.9 = antiga B.2 (cópia inserida no fim da A.8; o original sai)
    log.append("== Seção A.9 (antiga B.2, movida)")
    copias = [copy.deepcopy(el) for el in B2]
    for c in copias:
        limpar_copia(c, sem_comentarios=marcado)
    WP_DOCPR = v24.WP_DOCPR
    prox = max(int(x.get("id")) for x in body.iter(WP_DOCPR)) + 1
    for el in copias:
        for x in el.iter(WP_DOCPR):
            x.set("id", str(prox))
            prox += 1
    direto.trocar(copias[0], "B.2 ", "A.9 ")
    p1 = copias[1]
    direto.trocar(p1, "Tabela B.4 e Figura B.7", "Tabela A.12 e Figura A.11")
    direto.acrescentar(p1, None, V1)
    trocas = [("Tabela B.4 –", "Tabela A.12 –"), ("Figura B.7 –", "Figura A.11 –"), ("Tabela B.5 –", "Tabela A.13 –"),
              ("A Figura B.8 resume", "A Figura A.12 resume"), ("Figura B.8 –", "Figura A.12 –")]
    for antigo, novo in trocas:
        alvo = [el for el in copias if el.tag == W_P and antigo in texto(el)]
        assert len(alvo) == 1, antigo
        direto.trocar(alvo[0], antigo, novo)
    assert not any(re.search(r"(Tabela|Figura|Seção) B\.", texto(el)) for el in copias), "rótulo B. na A.9"
    ancora = fim_A8
    for el in copias:
        ancora.addnext(el)
        ancora = el
        ed.inserido(el)

    # ---- Apêndice B: saem B.1, B.2 (já copiada), B.3 e B.4
    log.append("== Apêndice B: sai a Seção B.1")
    for el in B1:
        ed.apagar(el)
    log.append("== Apêndice B: sai a Seção B.2 do lugar antigo (foi para a A.9)")
    for el in B2:
        ed.apagar(el, guardar_comentarios=False)   # no modo limpo, os comentários foram junto com a cópia
    log.append("== Apêndice B: sai a Seção B.3")
    for el in B3:
        ed.apagar(el)
    log.append("== Apêndice B: sai a Seção B.4")
    for el in B4:
        ed.apagar(el)

    log.append("== Apêndice B: introdução e renumeração")
    p_intro = G[i_apB + 1]
    ed.trocar(p_intro, texto(p_intro).strip(), INTRO_B)
    ed.trocar(P("A Figura B.11 apresenta as curvas previstas nos 16 ensaios", b[9]), "(Seção B.1)", "(Seção A.7)")
    ed.trocar(P("As medições dos quatro ensaios novos (condições na Tabela B.9)", b[10]), "Tabela B.9", "Tabela 4.1.2.1")
    for k in range(5, 11):
        ed.renumerar(G[b[k]], rotulos=False, secoes=False, titulo=True)
    n = 0
    for el in G[b[5]:i_apC]:
        if el.tag != W_P:
            continue
        secoes = not texto(el).startswith("A Tabela B.16 lista a conversão prevista pelo modelo black-box")
        n += ed.renumerar(el, secoes=secoes)
    log.append(f"   ({n} rótulos renumerados no Apêndice B)")

    # ---- conferências
    if not marcado:
        assert v24.ids_de_comentario(body) == comentarios, "marca de comentário perdida"
        vis = "\n".join(texto(el) for el in body.iter(W_P))
        for proibido in ("Seção B.7", "Seção B.8", "Seção B.9", "Seção B.10", "Tabela B.12", "Figura B.4",
                         "Apêndice B5", "SHA-256", "ajuste fino ponta a ponta", "Tentativa 354", "Tabela B.20"):
            assert proibido not in vis, proibido
        assert vis.count("A.9 Desempenho do modelo final no teste cego") == 1
    return doc, log


def main() -> None:
    doc, log = gerar(marcado=True)
    doc.save(MARCADO)
    print(f"gravado: {MARCADO.name}")
    doc, _ = gerar(marcado=False)
    doc.save(LIMPO)
    print(f"gravado: {LIMPO.name}")
    print("\n".join(log))


if __name__ == "__main__":
    main()
