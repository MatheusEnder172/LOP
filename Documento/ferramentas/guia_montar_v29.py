"""Passo 2 do guia GRUPO-6 x v29: encaixa a comparação dos trechos no arquivo do grupo.

Entrada: a cópia do GRUPO-6 com as marcas de comentário repetidas retiradas (o Word não abre o original por
automação) e a comparação feita pelo Word entre os dois docx reduzidos de `guia_reduzir_v29.py`.
Nos trechos 3 a 6 e 8 (Seções 4.3, 4.6, 5.2, 5.5 e Apêndices A e B até a B.8), ficam todas as alterações; nos
trechos 1, 2 e 7 (Revisão, Seção 4.1.4 e referências), só as dos parágrafos que a v27 a v29 mudaram, e o resto volta
ao texto do grupo. O resultado substitui os mesmos trechos no arquivo do grupo; o resto do documento fica intacto.
Os comentários do grupo que estavam dentro dos trechos substituídos não aparecem no guia (continuam no arquivo do grupo).

Saída: Documento/RELATÓRIO FINAL LOP - GRUPO-6 com alterações da v29.docx
Uso: python guia_montar_v29.py <grupo_ok.docx> <comparado_reduzido.docx>
"""

from __future__ import annotations

import copy
import io
import re
import sys
import zipfile
from pathlib import Path

import docx
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guia_grupo6_v29 as g  # noqa: E402
import guia_reduzir_v29 as red  # noqa: E402

q, texto = red.q, red.texto
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
DOC_DIR = Path(__file__).resolve().parents[1]
SAIDA = DOC_DIR / "RELATÓRIO FINAL LOP - GRUPO-6 com alterações da v30.docx"
BLOCOS_INTEIROS = {3, 4, 5, 6, 8}


def texto_antigo(el) -> str:
    """Texto como era no arquivo do grupo: sem o que foi inserido, com o que foi apagado."""
    partes = []
    for x in el.iter(q("t"), q("delText")):
        if x.tag == q("t") and any(a.tag in (q("ins"), q("moveTo")) for a in x.iterancestors()):
            continue
        partes.append(x.text or "")
    return re.sub(r"\s+", " ", "".join(partes)).strip()


def igual(a: str, b: str) -> bool:
    """Mesmo texto, sem contar espaços (a comparação foi feita ignorando diferenças de espaço)."""
    return re.sub(r"\s+", "", a) == re.sub(r"\s+", "", b)


ESTILOS: dict[str, str] = {}
LISTAS: dict[str, str] = {}


def mapear_estilos(comp, doc) -> None:
    """O Word em português grava os estilos da comparação com ids localizados (Ttulo3); o arquivo do grupo usa Heading3."""
    por_nome = {s.name: s.style_id for s in doc.styles}
    ids = {s.style_id for s in doc.styles}
    for s in comp.styles:
        if s.style_id not in ids and s.name and s.name in por_nome:
            ESTILOS[s.style_id] = por_nome[s.name]


def trocar_rels(novo, comp, doc, n):
    """Refaz as relações (imagens, links) e os estilos do elemento vindo do arquivo comparado."""
    novo = copy.deepcopy(novo)
    for x in novo.iter(q("pStyle"), q("rStyle"), q("tblStyle")):
        if x.get(q("val")) in ESTILOS:
            x.set(q("val"), ESTILOS[x.get(q("val"))])
    for x in novo.iter(q("numId")):
        if x.get(q("val")) in LISTAS:
            x.set(q("val"), LISTAS[x.get(q("val"))])
    for x in novo.iter():
        for at in list(x.attrib):
            if not at.startswith(f"{{{R}}}"):
                continue
            rel = comp.part.rels[x.get(at)]
            if rel.is_external:
                x.set(at, doc.part.relate_to(rel.target_ref, rel.reltype, is_external=True))
            elif rel.reltype == RT.IMAGE:
                x.set(at, doc.part.get_or_add_image(io.BytesIO(rel.target_part.blob))[0])
            else:
                raise AssertionError(f"relação não tratada no bloco {n}: {rel.reltype}")
    return novo


def blocos_do_comparado(body) -> dict[int, list]:
    filhos = list(body)
    marcas = [(i, int(m.group(1))) for i, el in enumerate(filhos)
              if el.tag == q("p") and (m := re.fullmatch(r"«BLOCO (\d+)»", texto(el)))]
    assert [n for _, n in marcas] == list(range(1, len(red.BLOCOS) + 2)), marcas
    return {n: filhos[i + 1:marcas[k + 1][0]] for k, (i, n) in enumerate(marcas[:-1])}


def filtrar(n: int, els: list) -> dict:
    tot = {"rejeitadas": 0, "formato": 0}
    for el in els:
        nosso = n in BLOCOS_INTEIROS or any(texto(el).startswith(c) for c in g.PARAGRAFOS_AVULSOS)
        if nosso:
            tot["formato"] += g.aceitar_formato(el)
        else:
            tot["rejeitadas"] += sum(g.rejeitar(el).values())
    return tot


def main(grupo: Path, comparado: Path) -> None:
    comp = docx.Document(str(comparado))
    cbody = comp.element.body
    blocos = blocos_do_comparado(cbody)

    doc = docx.Document(str(grupo))
    body = doc.element.body
    red.desembrulhar(body)
    mapear_estilos(comp, doc)
    print("estilos remapeados:", ESTILOS)
    lim = red.limites(body)
    filhos = list(body)

    # listas numeradas (títulos): o mesmo trecho usa uma lista no comparado e outra no arquivo do grupo
    for n, els in blocos.items():
        a, b = lim[n - 1]
        nc = {x.get(q("val")) for el in els for x in el.iter(q("numId"))}
        ng = {x.get(q("val")) for el in filhos[a:b] for x in el.iter(q("numId"))}
        if len(nc) == 1 and len(ng) == 1 and nc != ng:
            LISTAS[nc.pop()] = ng.pop()
    print("listas remapeadas:", LISTAS)

    for n in sorted(blocos, reverse=True):
        els = blocos[n]
        print(f"bloco {n}: {texto(els[0])[:45]!r}", filtrar(n, els))
        a, b = lim[n - 1]
        originais = filhos[a:b]
        if n in BLOCOS_INTEIROS:
            sequencia = [trocar_rels(el, comp, doc, n) for el in els]
        else:
            # só os parágrafos alterados vêm da comparação; os demais continuam os do grupo (com os comentários)
            sequencia, ptr, mudados = [], 0, 0
            for el in els:
                tem = el.find(f".//{q('ins')}") is not None or el.find(f".//{q('del')}") is not None
                if not tem and not texto(el) and el.find(f".//{q('drawing')}") is None and                         (ptr >= len(originais) or texto(originais[ptr])):
                    continue   # parágrafo vazio que sobrou de uma inserção rejeitada
                if not tem:
                    assert igual(texto_antigo(el), texto(originais[ptr])), (n, texto(el)[:60], texto(originais[ptr])[:60])
                    sequencia.append(originais[ptr])
                    ptr += 1
                    continue
                mudados += 1
                if texto_antigo(el):
                    assert igual(texto_antigo(el), texto(originais[ptr])), (n, texto_antigo(el)[:60], texto(originais[ptr])[:60])
                    ptr += 1
                sequencia.append(trocar_rels(el, comp, doc, n))
            resto = originais[ptr:]
            assert all(not texto(el) for el in resto), (n, [texto(el)[:40] for el in resto])
            sequencia.extend(resto)   # parágrafos vazios do fim do trecho, que a comparação juntou
            print(f"   parágrafos alterados no bloco {n}: {mudados}")
        marca = etree.Element(q("p"))
        originais[0].addprevious(marca)
        for el in originais:
            body.remove(el)
        for el in sequencia:
            marca.addprevious(el)
        body.remove(marca)

    # marcas de comentário: as que sobraram apontam para comentários do arquivo do grupo
    usados = {x.get(q("id")) for x in body.iter(q("commentReference"))}
    # estilos sem nome (um por tabela, vindos do Google Docs) passam do arquivo comparado para o guia
    ids_estilo = {s.style_id for s in doc.styles}
    sem = {x.get(q("val")) for x in body.iter(q("pStyle"), q("rStyle"), q("tblStyle"))} - ids_estilo
    raiz_estilos = doc.styles.element
    for st in comp.styles.element.findall(q("style")):
        if st.get(q("styleId")) in sem:
            raiz_estilos.append(copy.deepcopy(st))
            sem.discard(st.get(q("styleId")))
    assert not sem, f"estilos sem definição no guia: {sem}"
    nums = {x.get(q("val")) for x in body.iter(q("numId"))}
    print("listas numeradas usadas no guia:", sorted(nums))
    for i, d in enumerate(body.iter("{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}docPr"),
                          start=1):
        d.set("id", str(i))
    restam = {t: len(body.findall(f".//{q(t)}")) for t in ("ins", "del")}
    print("alterações controladas no guia:", restam)
    tmp = io.BytesIO()
    doc.save(tmp)

    # comentários sem âncora (os que estavam nos trechos substituídos) saem do comments.xml
    zin = zipfile.ZipFile(tmp)
    zout = zipfile.ZipFile(SAIDA, "w", zipfile.ZIP_DEFLATED)
    for it in zin.infolist():
        dado = zin.read(it.filename)
        if it.filename == "word/comments.xml":
            c = etree.fromstring(dado)
            fora = [x for x in c if x.get(q("id")) not in usados]
            for x in fora:
                c.remove(x)
            print("comentários retirados (estavam nos trechos substituídos):", len(fora))
            dado = etree.tostring(c, xml_declaration=True, encoding="UTF-8", standalone=True)
        zout.writestr(it, dado)
    zout.close()
    print("gravado:", SAIDA.name)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
