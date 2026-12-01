"""Guia de atualização: versão do grupo (GRUPO-6) com as mudanças da v29 como alterações controladas do Word.

Pedido de 17/11/2026: "gere um arquivo em relação ao documento mais atual do grupo, para me facilitar e me guiar".
O Word compara o `RELATÓRIO FINAL LOP - GRUPO-6.docx` (original) com a `RELATÓRIO FINAL LOP_v29_limpo.docx` (revisado),
com autor "Atualização v29". Este script fica só com as alterações das nossas partes e rejeita as demais, de modo que
as seções dos colegas continuam exatamente como no arquivo do grupo (a comparação também acusaria, ao contrário,
o que os colegas mudaram depois da nossa base).

Partes mantidas: Seções 4.3 (black-box), 4.6 (serial), 5.2 e 5.5 (Resultados), Apêndice A, Apêndice B até a B.8 e,
fora delas, só os parágrafos que a v27 a v29 mudaram: os da Revisão (funções de ativação, inicialização, treinamento,
comitê e o parágrafo de abertura da modelagem híbrida), a frase da Seção 4.1.4 com ln(t) e as duas referências novas.

Entrada: a comparação bruta gravada pelo Word (`comparado_bruto.docx`).
Saída: `Documento/RELATÓRIO FINAL LOP - GRUPO-6 com alterações da v29.docx`.
Uso: python guia_grupo6_v29.py <comparado_bruto.docx>
"""

from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
q = lambda t: f"{{{W}}}{t}"  # noqa: E731
DOC_DIR = Path(__file__).resolve().parents[1]
SAIDA = DOC_DIR / "RELATÓRIO FINAL LOP - GRUPO-6 com alterações da v29.docx"

PARAGRAFOS_AVULSOS = (
    "Além dessas funções, existem outras com ativações suaves",
    "Associada à escolha da função de ativação",
    "No treinamento, os pesos são ajustados pela retropropagação",
    "Outra forma de reduzir a variância",
    "A modelagem matemática de processos químicos e metalúrgicos",
    "Por sua vez, o atendimento às restrições da Seção 4.1.3",
    "BACHLECHNER, T.",
    "HANSEN, L. K.",
)


def texto(el, com_del: bool = True) -> str:
    tags = {q("t")} | ({q("delText")} if com_del else set())
    return "".join(x.text or "" for x in el.iter() if x.tag in tags)


def estilo(p) -> str:
    s = p.find(f"{q('pPr')}/{q('pStyle')}")
    return s.get(q("val")) if s is not None else ""


def regioes(body) -> list[bool]:
    """Para cada filho do corpo, se ele pertence a uma parte nossa."""
    filhos = list(body)
    txt = [re.sub(r"\s+", " ", texto(el)).strip() for el in filhos]
    tit = [estilo(el).startswith("Heading") if el.tag == q("p") else False for el in filhos]

    def ach(t: str, a: int = 0, exato: bool = True) -> int:
        for i in range(a, len(filhos)):
            if tit[i] and ((txt[i] == t) if exato else txt[i].startswith(t)):
                return i
        raise AssertionError(f"título não encontrado: {t}")

    met = ach("MATERIAIS E MÉTODOS")
    res = ach("RESULTADOS E DISCUSSÃO", met)
    bb = ach("MODELO PURAMENTE ORIENTADO A DADOS (BLACK-BOX)", met)
    pinn = ach("MODELAGEM HÍBRIDA: REDES NEURAIS INFORMADAS PELA FÍSICA (PINN)", bb)
    ser = ach("MODELAGEM HÍBRIDA SERIAL", pinn)
    r52 = ach("MODELO PURAMENTE ORIENTADO A DADOS (BLACK-BOX)", res, exato=False)
    r53 = ach("MODELAGEM HÍBRIDA VIA REDES NEURAIS", r52, exato=False)
    r55 = ach("MODELAGEM HÍBRIDA SERIAL", r53)
    fim = ach("CONCLUSÕES", r55)
    comp = next((i for i in range(r55, fim) if txt[i] == "Comparação final"), fim)   # comparação do grupo fica de fora
    apa = ach("APÊNDICE A - DETALHAMENTO DO MODELO HÍBRIDO SERIAL", fim, exato=False)
    apb = ach("APÊNDICE B - RESULTADOS COMPLEMENTARES", apa, exato=False)
    b9 = ach("B.9 Modelo white-box", apb, exato=False)
    nosso = [False] * len(filhos)
    for a, b in ((bb, pinn), (ser, res), (r52, r53), (r55, comp), (apa, b9)):
        for i in range(a, b):
            nosso[i] = True
    for i, t in enumerate(txt):
        if i < apa and any(t.startswith(c) for c in PARAGRAFOS_AVULSOS):
            nosso[i] = True
    return nosso


def rejeitar(el) -> dict:
    """Rejeita todas as alterações controladas dentro de `el` (o texto volta a ser o do arquivo do grupo)."""
    n = {"ins": 0, "del": 0, "formato": 0, "parágrafo": 0}
    for t in ("ins", "moveTo"):
        for x in list(el.iter(q(t))):
            pai = x.getparent()
            if pai is None:
                continue
            if pai.tag == q("rPr") and pai.getparent() is not None and pai.getparent().tag == q("pPr"):
                pai.remove(x)            # marca de parágrafo inserida: fica o parágrafo, sem a marca
                n["parágrafo"] += 1
            elif pai.tag == q("trPr"):
                tr = pai.getparent()
                tr.getparent().remove(tr)
                n["ins"] += 1
            elif pai.tag in (q("rPr"), q("tcPr"), q("numPr")):
                pai.remove(x)
            else:
                pai.remove(x)
                n["ins"] += 1
    for t in ("del", "moveFrom"):
        for x in list(el.iter(q(t))):
            pai = x.getparent()
            if pai is None:
                continue
            if pai.tag in (q("rPr"), q("trPr"), q("tcPr"), q("numPr")):
                pai.remove(x)
                n["parágrafo"] += 1
                continue
            for dt in x.iter(q("delText")):
                dt.tag = q("t")
            for dt in x.iter(q("delInstrText")):
                dt.tag = q("instrText")
            i = list(pai).index(x)
            for k, ch in enumerate(list(x)):
                pai.insert(i + k, ch)
            pai.remove(x)
            n["del"] += 1
    for t in ("rPrChange", "pPrChange", "tblPrChange", "trPrChange", "tcPrChange", "sectPrChange", "tblGridChange"):
        for x in list(el.iter(q(t))):
            pr = x.getparent()
            antigo = x[0] if len(x) else None
            for ch in list(pr):
                if ch is not x and not (t == "pPrChange" and ch.tag in (q("rPr"), q("sectPr"))):
                    if t != "tblGridChange":
                        pr.remove(ch)
            pr.remove(x)
            if antigo is not None and t != "tblGridChange":
                for ch in list(antigo):
                    pr.append(ch)
            n["formato"] += 1
    for t in ("moveFromRangeStart", "moveFromRangeEnd", "moveToRangeStart", "moveToRangeEnd", "cellIns", "cellDel"):
        for x in list(el.iter(q(t))):
            x.getparent().remove(x)
    return n


def aceitar_formato(el) -> int:
    """Nas nossas partes, mudanças só de formatação (fonte, realce) são aceitas: não ajudam a guiar a cópia."""
    n = 0
    for t in ("rPrChange", "pPrChange", "tblPrChange", "trPrChange", "tcPrChange", "tblGridChange"):
        for x in list(el.iter(q(t))):
            x.getparent().remove(x)
            n += 1
    return n


def main(bruto: Path) -> None:
    zin = zipfile.ZipFile(bruto)
    doc = etree.fromstring(zin.read("word/document.xml"))
    body = doc.find(q("body"))
    nosso = regioes(body)
    tot_r = {"ins": 0, "del": 0, "formato": 0, "parágrafo": 0}
    n_fmt = 0
    for el, ok in zip(list(body), nosso):
        if ok:
            n_fmt += aceitar_formato(el)
        else:
            for k, v in rejeitar(el).items():
                tot_r[k] += v
    restam = {t: len(doc.findall(f".//{q(t)}")) for t in ("ins", "del", "moveFrom", "moveTo")}
    print("rejeitadas fora das nossas partes:", tot_r)
    print("formatação aceita nas nossas partes:", n_fmt)
    print("alterações que ficam (nossas partes):", restam)
    zout = zipfile.ZipFile(SAIDA, "w", zipfile.ZIP_DEFLATED)
    for it in zin.infolist():
        dado = zin.read(it.filename)
        if it.filename == "word/document.xml":
            dado = etree.tostring(doc, xml_declaration=True, encoding="UTF-8", standalone=True)
        zout.writestr(it, dado)
    zout.close()
    print("gravado:", SAIDA.name)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
