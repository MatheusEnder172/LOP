"""Passo 1 do guia GRUPO-6 x v29: monta, para cada arquivo, um docx reduzido só com os trechos que entram na comparação.

A comparação do documento inteiro pelo Word passa de 10 min. Os trechos são separados por parágrafos-marcadores
(«BLOCO n»), iguais nos dois arquivos, para depois recortar o resultado da comparação e encaixá-lo no arquivo do grupo.
Marcas de comentário saem dos reduzidos (a comparação não trata comentários).
Uso: python guia_reduzir_v29.py <grupo.docx> <v29_limpo.docx> <pasta_saida>
"""

from __future__ import annotations

import copy
import re
import sys
import zipfile
from pathlib import Path

from lxml import etree

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
q = lambda t: f"{{{W}}}{t}"  # noqa: E731

# (início, fim exclusivo): títulos ou começos de parágrafo; o primeiro achado depois do bloco anterior
BLOCOS = [
    ("APRENDIZADO DE MÁQUINA", "Taxonomia estrutural"),
    ("Avaliação de desempenho e linhas de base", "IMPLEMENTAÇÃO DO MODELO WHITE BOX"),
    ("MODELO PURAMENTE ORIENTADO A DADOS (BLACK-BOX)", "MODELAGEM HÍBRIDA: REDES NEURAIS INFORMADAS PELA FÍSICA (PINN)"),
    ("MODELAGEM HÍBRIDA SERIAL", "RESULTADOS E DISCUSSÃO"),
    ("MODELO PURAMENTE ORIENTADO A DADOS (BLACK-BOX)", "MODELAGEM HÍBRIDA VIA REDES NEURAIS"),
    ("MODELAGEM HÍBRIDA SERIAL", "CONCLUSÕES"),
    ("REFERÊNCIAS BIBLIOGRÁFICAS", "APÊNDICES"),
    ("APÊNDICE A - DETALHAMENTO DO MODELO HÍBRIDO SERIAL", "B.9 Modelo white-box"),
]


def texto(el) -> str:
    return re.sub(r"\s+", " ", "".join(x.text or "" for x in el.iter() if x.tag in (q("t"), q("delText")))).strip()


def titulo(el) -> bool:
    s = el.find(f"{q('pPr')}/{q('pStyle')}")
    return el.tag == q("p") and s is not None and s.get(q("val")).startswith("Heading")


def desembrulhar(body) -> None:
    for sdt in list(body.iter(q("sdt"))):
        pr = sdt.find(q("sdtPr"))
        if pr is not None and pr.find(q("docPartObj")) is not None:
            continue
        cont = sdt.find(q("sdtContent"))
        for ch in (list(cont) if cont is not None else []):
            sdt.addprevious(ch)
        sdt.getparent().remove(sdt)


def limites(body) -> list[tuple[int, int]]:
    filhos = list(body)
    txt = [texto(el) for el in filhos]
    inicio_corpo = next(i for i, el in enumerate(filhos) if titulo(el) and txt[i] == "INTRODUÇÃO")
    out, pos = [], inicio_corpo
    for ini, fim in BLOCOS:
        a = next(i for i in range(pos, len(filhos)) if txt[i].startswith(ini) and (titulo(filhos[i]) or ini.isupper()))
        b = next(i for i in range(a + 1, len(filhos)) if txt[i].startswith(fim) and titulo(filhos[i]))
        if fim == "CONCLUSÕES":   # a "Comparação final" do grupo fica fora
            b = next((i for i in range(a, b) if txt[i] == "Comparação final"), b)
        out.append((a, b))
        pos = b
    return out


def marcador(n: int):
    p = etree.Element(q("p"))
    r = etree.SubElement(p, q("r"))
    t = etree.SubElement(r, q("t"))
    t.text = f"«BLOCO {n}»"
    return p


def reduzir(origem: Path, destino: Path) -> None:
    zin = zipfile.ZipFile(origem)
    doc = etree.fromstring(zin.read("word/document.xml"))
    body = doc.find(q("body"))
    desembrulhar(body)
    for t in ("commentRangeStart", "commentRangeEnd"):
        for x in list(body.iter(q(t))):
            x.getparent().remove(x)
    for x in list(body.iter(q("commentReference"))):
        r = x.getparent()
        r.getparent().remove(r)
    filhos = list(body)
    lim = limites(body)
    sect = filhos[-1]
    novos = []
    for n, (a, b) in enumerate(lim, start=1):
        novos.append(marcador(n))
        novos.extend(copy.deepcopy(el) for el in filhos[a:b])
        print(f"  {origem.name[:30]} bloco {n}: {texto(filhos[a])[:50]!r} ... {b - a} elementos")
    novos.append(marcador(len(lim) + 1))
    for el in filhos:
        body.remove(el)
    for el in novos:
        body.append(el)
    body.append(sect)
    zout = zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED)
    for it in zin.infolist():
        dado = zin.read(it.filename)
        if it.filename == "word/document.xml":
            dado = etree.tostring(doc, xml_declaration=True, encoding="UTF-8", standalone=True)
        zout.writestr(it, dado)
    zout.close()


if __name__ == "__main__":
    pasta = Path(sys.argv[3])
    reduzir(Path(sys.argv[1]), pasta / "red_grupo6.docx")
    reduzir(Path(sys.argv[2]), pasta / "red_v29.docx")
