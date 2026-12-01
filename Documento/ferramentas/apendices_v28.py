"""Gera a v28 a partir da `RELATÓRIO FINAL LOP_v27_limpo.docx` editada pelo Matheus em 17/11/2026 (não é alterada).

Pedido de 17/11/2026:
1. Apêndice A: renumerar o que mudou com os cortes do usuário (saiu a antiga Figura A.4, então A.5 a A.11 passam a
   A.4 a A.10), atender aos comentários C185 a C188 e corrigir pontuação e concordância que ficaram da edição, sem
   acrescentar texto além do que os comentários pedem. As remissões provisórias à Seção 4.6 (4.XX.n, em amarelo)
   NÃO mudam: a numeração fica para o fim do trabalho (decisão do usuário).
   - C185: Figura A.3 no visual dos Resultados (quadro 4x4, números nos eixos x e y de todos os quadros, traço em t=0).
   - C186: "ln t" e "lnt" passam a "ln(t)" em todo o texto e nas figuras que desenham o termo.
   - C187: referência do formato do bloco residual (He et al., 2016; Bachlechner et al., 2021).
   - C188: referência do comitê (Hansen; Salamon, 1990; Lakshminarayanan; Pritzel; Blundell, 2017) aqui e nas outras
     partes que citam o comitê (Seções 4.3, 4.6, 5.2 e 5.5), e um parágrafo sobre comitês na Revisão (Seção 3.2).
2. Apêndice B: figuras B.1 a B.10 no visual dos Resultados (`figuras_metodologia/gerar_figuras_apendices_v28.py`),
   "fenomenológico puro" passa a "white-box", como nos Resultados e nas legendas, título do apêndice igual ao da
   versão do grupo e Seções B.9 e B.10 do Rodrigo trazidas sem alteração do `RELATÓRIO FINAL LOP - GRUPO-6.docx`,
   para a numeração do apêndice fechar (as partes dos outros integrantes não são mexidas).
3. Remissões a letras antigas dos apêndices na Seção 4.6 (Apêndice B, Figura B.2, Eq. D.8, Seção E.8), que apontavam
   para partes que não existem mais.

Marcas: VERMELHO TACHADO = sai; AZUL = entra. Como a base é a versão editada pelo usuário, as marcas mostram só o que
é novo em relação a ela. Saídas: `RELATÓRIO FINAL LOP_v28.docx` (marcada) e `RELATÓRIO FINAL LOP_v28_limpo.docx`.
Uso: python ../figuras_metodologia/gerar_figuras_apendices_v28.py && python apendices_v28.py
"""

from __future__ import annotations

import copy
import io
import re
import sys
from pathlib import Path

from docx.oxml.ns import qn

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adequar_grupo4_v24 as v24  # noqa: E402
import marcar_grupo_v21 as m  # noqa: E402
from docx_utils import pintar  # noqa: E402

DOC_DIR = v24.DOC_DIR
BASE = DOC_DIR / "RELATÓRIO FINAL LOP_v27_limpo.docx"
GRUPO = DOC_DIR / "RELATÓRIO FINAL LOP - GRUPO-6.docx"
DESTINO = DOC_DIR / "RELATÓRIO FINAL LOP_v28.docx"
LIMPO = DOC_DIR / "RELATÓRIO FINAL LOP_v28_limpo.docx"
FIG28 = DOC_DIR / "figuras_v28"
FIGMET = DOC_DIR / "figuras_metodologia"
W_P, W_TBL, W_R, W_T, M_T, M_R = v24.W_P, v24.W_TBL, v24.W_R, v24.W_T, v24.M_T, v24.M_R
M_OMATH = v24.M_OMATH
texto, cor_de, VERMELHO, AZUL, feito = v24.texto, v24.cor_de, v24.VERMELHO, v24.AZUL, v24.feito
COMITE = "Hansen; Salamon, 1990; Lakshminarayanan; Pritzel; Blundell, 2017"

REFS_NOVAS = [
    "BACHLECHNER, T.; MAJUMDER, B. P.; MAO, H. H.; COTTRELL, G. W.; McAULEY, J. ReZero is all you need: fast "
    "convergence at large depth. In: CONFERENCE ON UNCERTAINTY IN ARTIFICIAL INTELLIGENCE, 37., 2021. Proceedings "
    "of Machine Learning Research, v. 161, p. 1352-1361, 2021.",
    "HANSEN, L. K.; SALAMON, P. Neural network ensembles. IEEE Transactions on Pattern Analysis and Machine "
    "Intelligence, v. 12, n. 10, p. 993-1001, 1990.",
]

PARAGRAFO_COMITE = (
    "Outra forma de reduzir a variância é treinar várias redes com a mesma configuração e combinar as suas "
    "previsões, formando um comitê (*ensemble*). Hansen e Salamon (1990) mostraram que um comitê de redes "
    "semelhantes reduz o erro de generalização, desde que os erros das redes não sejam fortemente correlacionados. "
    "Lakshminarayanan, Pritzel e Blundell (2017) retomaram a ideia para redes profundas, com cada membro partindo de "
    "uma semente diferente, e propuseram usar a dispersão entre os membros como estimativa da incerteza do modelo, "
    "sem alterar o procedimento de treinamento."
)


def tr(p, antigo: str, novo: str) -> None:
    if "$" in novo:   # equação no texto novo: só a troca longa converte $...$ em equação do Word
        v24.troca_longa(p, antigo, novo)
        return
    try:
        v24.troca(p, antigo, novo)
    except AssertionError:
        v24.troca_longa(p, antigo, novo)


def sem_cor(p, cor: str) -> int:
    """Tira a cor `cor` do texto do parágrafo (texto que veio colorido da edição do usuário)."""
    n = 0
    for c in list(p.iter(qn("w:color"))):
        if (c.get(qn("w:val")) or "").upper() == cor:
            c.getparent().remove(c)
            n += 1
    return n


def ln_t(el) -> int:
    """'lnt' e 'ln t' em equações passam a 'ln(t)'; o trecho novo fica azul (a versão limpa o deixa preto)."""
    n = 0
    for r in el.iter(M_R):
        t = r.find(M_T)
        if t is None or not t.text:
            continue
        novo = re.sub(r"\bln ?t\b", "ln(t)", t.text)
        if novo != t.text:
            t.text = novo
            v24.v19.pintar_run(r, AZUL)
            n += 1
    if n:
        feito.append(f"ln(t) em equação ({n}x): {texto(el)[:60]}")
    return n


def trocar_imagem(doc, p, arquivo: Path) -> None:
    """Troca a imagem do parágrafo mantendo a largura que ela tinha no documento."""
    ext = next(p.iter(v24.WP_EXTENT))
    largura_cm = int(ext.get("cx")) / 360000
    v24.por_imagem(doc, p, arquivo, largura_cm)


def copiar_do_grupo(doc, origem_doc, els, depois_de):
    """Copia elementos do arquivo do grupo (imagens incluídas), sem marcas de comentário, pintados de azul."""
    ult = depois_de
    for el in els:
        novo = copy.deepcopy(el)
        for x in list(novo.iter(qn("w:commentRangeStart"), qn("w:commentRangeEnd"))):
            x.getparent().remove(x)
        for r in list(novo.iter(W_R)):
            if r.find(qn("w:commentReference")) is not None:
                r.getparent().remove(r)
        for blip in novo.iter(v24.A_BLIP):
            parte = origem_doc.part.related_parts[blip.get(v24.R_EMBED)]
            rid, _ = doc.part.get_or_add_image(io.BytesIO(parte.blob))
            blip.set(v24.R_EMBED, rid)
        ids = [int(d.get("id")) for d in doc.element.body.iter(v24.WP_DOCPR)]
        for k, d in enumerate(novo.iter(v24.WP_DOCPR)):
            d.set("id", str(max(ids) + 1 + k))
        pintar([novo], AZUL)
        ult.addnext(novo)
        ult = novo
        feito.append(f"+ (do grupo) {texto(novo).strip()[:70]}")
    return ult


def main() -> None:
    doc = m.abrir(BASE)
    body = doc.element.body
    print("sdt desembrulhados:", m.desembrulhar(body))
    m.garantir_rpr(body)
    comentarios = v24.ids_de_comentario(body)
    G = [el for el in body if el.tag in (W_P, W_TBL)]

    def pos(comeco: str, a: int = 0, b: int | None = None, exato: bool = False) -> int:
        alvo = m.sem_espaco(comeco)
        for i in range(a, len(G) if b is None else b):
            t = m.sem_espaco(texto(G[i]))
            if G[i].tag == W_P and (t == alvo if exato else t.startswith(alvo)):
                return i
        raise AssertionError(f"parágrafo não encontrado: {comeco!r}")

    i_rev = pos("REVISÃO BIBLIOGRÁFICA", exato=True)
    i_met = pos("MATERIAIS E MÉTODOS", exato=True)
    i_res = pos("RESULTADOS E DISCUSSÃO", exato=True)
    i_fim = pos("CONCLUSÕES", i_res, exato=True)
    i_ref = pos("REFERÊNCIAS BIBLIOGRÁFICAS", i_fim)
    i_aps = pos("APÊNDICES", i_ref, exato=True)
    i_apa = pos("APÊNDICE A - DETALHAMENTO DO MODELO HÍBRIDO SERIAL", i_aps)
    i_apb = pos("APÊNDICE B - RESULTADOS COMPLEMENTARES", i_apa)
    i_apc = pos("APÊNDICE C", i_apb)
    i_bb = pos("MODELO PURAMENTE ORIENTADO A DADOS (BLACK-BOX)", i_met, i_res, exato=True)
    i_pinn = pos("MODELAGEM HÍBRIDA: REDES NEURAIS INFORMADAS PELA FÍSICA (PINN)", i_bb, i_res)
    i_ser = pos("MODELAGEM HÍBRIDA SERIAL", i_pinn, i_res, exato=True)
    i_r52 = pos("MODELO PURAMENTE ORIENTADO A DADOS (BLACK-BOX)", i_res, i_fim, exato=True)
    i_r53 = pos("MODELAGEM HÍBRIDA VIA REDES NEURAIS INFORMADAS PELA FÍSICA", i_r52, i_fim)
    i_r55 = pos("MODELAGEM HÍBRIDA SERIAL", i_r53, i_fim, exato=True)

    def rev(c): return G[pos(c, i_rev, i_met)]
    def com(c): return G[pos(c, i_met, i_bb)]
    def bbm(c): return G[pos(c, i_bb, i_pinn)]
    def ser(c): return G[pos(c, i_ser, i_res)]
    def r52(c): return G[pos(c, i_r52, i_r53)]
    def r55(c): return G[pos(c, i_r55, i_fim)]
    def apa(c, a=None): return G[pos(c, a or i_apa, i_apb)]
    def apb(c): return G[pos(c, i_apb, i_apc)]

    def figura_antes(legenda: str, a: int, b: int):
        k = pos(legenda, a, b)
        p = G[k - 1]
        assert p.find(".//" + qn("w:drawing")) is not None, legenda
        return p

    # ============================================================== cores que vieram da edição do usuário
    p = apa("Este apêndice detalha as etapas de desenvolvimento")
    assert sem_cor(p, VERMELHO) > 0
    assert sem_cor(apa("A composição das dobras é apresentada na Tabela A.8"), "1155CC") > 0
    cores = {cor_de(r) for r in body.iter(W_R)}
    assert VERMELHO not in cores and AZUL not in cores, "a base já tem marcas"

    # ============================================================== APÊNDICE A
    # C185: Figura A.3 no visual dos Resultados (passa a 4x4, um quadro por ensaio, como a Figura B.11)
    trocar_imagem(doc, figura_antes("Figura A.3 –", i_apa, i_apb), FIG28 / "fig_A3_reconstrucao_problema_inverso.png")
    tr(apa("Figura A.3 –"), "nos 16 ensaios, agrupados por razão molar; as linhas tracejadas indicam os ensaios de teste cego",
       "nos 16 ensaios; o asterisco indica ensaio de teste cego")

    # renumeração das figuras: saiu a antiga A.4
    for comeco, antigo, novo in [
        ("A Figura A.5 resume a preparação", "Figura A.5", "Figura A.4"),
        ("Figura A.5 –", "Figura A.5", "Figura A.4"),
        ("A variável de saída exigiu", "Figura A.6(a)", "Figura A.5(a)"),
        ("A variável de saída exigiu", "Figura A.6(b)", "Figura A.5(b)"),
        ("Figura A.6 –", "Figura A.6", "Figura A.5"),
        ("A camada de saída é a das Equações", "Figura A.7", "Figura A.6"),
        ("Figura A.7 –", "Figura A.7", "Figura A.6"),
        ("A função de perda é a da Equação", "Figura A.8(a)", "Figura A.7(a)"),
        ("Figura A.8 –", "Figura A.8", "Figura A.7"),
        ("Foram utilizadas 3 sementes", "Figura A.9", "Figura A.8"),
        ("Figura A.9 –", "Figura A.9", "Figura A.8"),
        ("A busca foi feita com o algoritmo TPE", "Figura A.10(a)", "Figura A.9(a)"),
        ("A sequência completa de seleção", "Figura A.10(b)", "Figura A.9(b)"),
        ("Figura A.10 –", "Figura A.10", "Figura A.9"),
        ("Essa faixa expressa apenas a variabilidade", "Figura A.11", "Figura A.10"),
        ("Figura A.11 –", "Figura A.11", "Figura A.10"),
    ]:
        tr(apa(comeco), antigo, novo)
    # rótulo "ln t" desenhado na figura da busca (agora A.9)
    trocar_imagem(doc, figura_antes("Figura A.10", i_apa, i_apb), FIGMET / "fig_hs_15_busca_hiperparametros.png")

    # pontuação e concordância que ficaram da edição
    tr(apa("O coeficiente de determinação por ensaio varia"), ") e ,por isso,", "), e, por isso,")
    tr(apa("As entradas foram padronizadas pela Equação"), "aos registros de teste e os mesmos valores",
       "aos registros de teste. Os mesmos valores")
    tr(apa("Como a padronização envolve apenas as três entradas"), "em que valores são fixados", "cujos valores são fixados")
    tr(apa("As camadas ocultas foram organizadas em três blocos"), "respectivamente e cada", "respectivamente, e cada")
    tr(apa("A camada de saída é a das Equações"), ", que é a saída linear da rede representa",
       ", ou seja, a saída linear $z$ da rede representa")
    tr(apa("A função de perda é a da Equação"), " e o ciclo de treinamento", ". O ciclo de treinamento")
    tr(apa("Em que γ0"), ", que foi definido a partir da busca de hiperparâmetros e o modelo foi treinado",
       ", definido pela busca de hiperparâmetros, e o modelo foi treinado")
    tr(apa("A busca foi realizada em dois estágios"), "estágios(Tabela", "estágios (Tabela")
    tr(apa("Assim, o segundo estágio foi definido"), "(Seção B.1), pois como", "(Seção B.1), pois, como")
    tr(apa("A escolha final seguiu a regra de um erro-padrão"), "configurações finais que a nota média",
       "configurações finais cuja nota média")
    p = apa("Em que M=10")
    tr(p, " e a média é calculada na escala física de.", ", e a média é calculada na escala física de $\\nu$.")
    tr(p, "p1’ara", "para")
    tr(apa("Somente depois de treinados e salvo o comitê"), "depois de treinados e salvo", "depois de treinado e salvo")
    tr(apa("O desempenho do modelo híbrido foi quantificado"), "(Chicco; Warrens; Jurman, 2021) e as métricas",
       "(Chicco; Warrens; Jurman, 2021). As métricas")

    # C186: ln(t)
    ln_t(apa("Assim, o segundo estágio foi definido"))
    ln_t(G[pos("Tabela A.11 –", i_apa, i_apb) + 1])

    # C187: formato do bloco residual
    k = pos("As camadas ocultas foram organizadas em três blocos", i_apa, i_apb)
    p = G[pos("Em que", k, i_apb)]
    assert "matriz de projeção" in texto(p)
    v24.acrescentar(p, " O atalho com projeção segue He et al. (2016), e o escalar que pondera o ramo não linear segue "
                       "a proposta de Bachlechner et al. (2021), que o iniciam em zero.")
    # C188: referência do comitê
    v24.inserir(apa("Definida a configuração, o modelo final foi treinado"), "formando um comitê (ensemble)",
                f" ({COMITE})")

    # ============================================================== MÉTODOS e RESULTADOS: ln(t) e comitê
    ln_t(com("Por sua vez, o atendimento às restrições da Seção 4.1.3"))
    tr(bbm("As três entradas foram padronizadas pelo escore Z"), "como ln t, pois", "como ln(t), pois")
    ln_t(bbm("O modelo black-box é um perceptron multicamadas"))
    tr(bbm("Com o gradiente fornecido pelo backpropagation"), "e sementes diferentes (42 a 51).",
       f"e sementes diferentes (42 a 51), formando um comitê ({COMITE}).")
    trocar_imagem(doc, figura_antes("Figura 4.3.1 –", i_bb, i_pinn), FIGMET / "fig_mlp_02_arquitetura_mlp_pura.png")

    tr(ser("Figura 4.XX.11 –"), "entrada temporal em ln t,", "entrada temporal em ln(t),")
    trocar_imagem(doc, figura_antes("Figura 4.XX.11 –", i_ser, i_res), FIGMET / "fig_hs_11_arquitetura_mlp.png")
    ln_t(G[pos("A rede recebe as três entradas padronizadas", i_ser, i_res) + 1])   # Equação (4.XX.11)
    ln_t(G[pos("Em que", pos("A rede recebe as três entradas padronizadas", i_ser, i_res), i_res)])
    tr(ser("O modelo final é a média das taxas previstas por dez redes"), "(Lakshminarayanan; Pritzel; Blundell, 2017)",
       f"({COMITE})")
    # remissões a letras antigas dos apêndices
    tr(ser("A minimização foi feita com o algoritmo L-BFGS-B"), "no Apêndice B)", "no Apêndice A)")
    tr(ser("A positividade da taxa é a única restrição física"), "(Seção E.8)", "(Seção B.3)")
    tr(ser("Primeiramente, é escolhida a"), "(Figura B.2)", "(Figura A.2)")
    tbl = G[pos("Tabela 4.XX.8 –", i_ser, i_res) + 1]
    pc = next(x for x in tbl.iter(W_P) if "Eq. D.8" in texto(x))
    tr(pc, "Eq. D.8", "Eq. A.3")

    p = r52("Esta seção apresenta os resultados do modelo puramente orientado a dados")
    ln_t(p)
    v24.inserir(p, "O modelo é a média de dez redes MLP", f" ({COMITE})")
    v24.inserir(r55("Esta seção apresenta os resultados do modelo híbrido serial"), "A versão final é a média de dez redes",
                f" ({COMITE})")

    # ============================================================== REVISÃO: parágrafo sobre comitês
    p = rev("Portanto, com o intuito de equilibrar essa relação")
    v24.novo_par(p, p, PARAGRAFO_COMITE)

    # ============================================================== REFERÊNCIAS (ordem alfabética)
    refs = [G[i] for i in range(i_ref + 1, i_aps) if G[i].tag == W_P and texto(G[i]).strip()]
    for nova in REFS_NOVAS:
        chave = nova.upper()
        antes = [r for r in refs if texto(r).strip().upper() < chave]
        assert antes, nova
        modelo = antes[-1]
        par = v24.novo_par(modelo, modelo, nova)
        refs.insert(refs.index(modelo) + 1, par)

    # ============================================================== APÊNDICE B
    tr(apb("APÊNDICE B - RESULTADOS COMPLEMENTARES"), "HÍBRIDO SERIAL E BLACK-BOX", "EMPREGADOS")
    v24.acrescentar(apb("Este apêndice reúne os resultados da seleção da configuração"),
                    " As Seções B.9 e B.10 reúnem os resultados completos do modelo white-box.")
    ln_t(apb("O segundo estágio teve 523 tentativas"))
    for n, arq in [(1, "fig_B1_configuracao_referencia_protocolos"), (2, "fig_B2_primeiro_estagio_hiperparametros"),
                   (3, "fig_B3_primeiro_estagio_finalistas"), (4, "fig_B4_segundo_estagio_hiperparametros"),
                   (5, "fig_B5_segundo_estagio_finalistas"), (6, "fig_B6_rmse_por_ensaio_estagios"),
                   (7, "fig_B7_teste_cego_curvas"), (8, "fig_B8_evolucao_do_erro"),
                   (9, "fig_B9_taxa_antes_depois_ajuste_fino"), (10, "fig_B10_previsao_a_priori_ensaios_novos")]:
        trocar_imagem(doc, figura_antes(f"Figura B.{n} –", i_apb, i_apc), FIG28 / f"{arq}.png")
    tr(apb("Figura B.3 –"), "configuração de referência (v1)", "configuração de referência")
    # mesmo nome dos Resultados e das legendas das figuras
    tr(apb("O comitê de dez redes foi avaliado uma única vez"), "do modelo fenomenológico puro", "do modelo white-box")
    tr(apb("Tabela B.4 –"), "do modelo fenomenológico puro,", "do modelo white-box,")
    tbl = G[pos("Tabela B.4 –", i_apb, i_apc) + 1]
    for pc in tbl.iter(W_P):
        if texto(pc).strip() == "Fenomenológico puro":
            tr(pc, "Fenomenológico puro", "White-box")
    tbl = G[pos("Tabela B.5 –", i_apb, i_apc) + 1]
    for pc in tbl.iter(W_P):
        if texto(pc).strip() == "Fenomenológico puro":
            tr(pc, "Fenomenológico puro", "White-box")
    tr(apb("Figura B.7 –"), "pelo modelo fenomenológico puro", "pelo modelo white-box")
    tr(apb("Figura B.10 –"), "modelo fenomenológico puro,", "modelo white-box,")

    # B.9 e B.10 (white-box), do Rodrigo, copiadas do arquivo do grupo sem alteração
    grupo = m.abrir(GRUPO)
    gb = grupo.element.body
    m.desembrulhar(gb)
    m.garantir_rpr(gb)
    GG = [el for el in gb if el.tag in (W_P, W_TBL)]
    a = next(i for i, el in enumerate(GG) if el.tag == W_P and texto(el).strip().startswith("B.9 Modelo white-box"))
    b = next(i for i, el in enumerate(GG) if i > a and el.tag == W_P and texto(el).strip().startswith("APÊNDICE C"))
    while not texto(GG[b - 1]).strip() and GG[b - 1].find(".//" + qn("w:drawing")) is None:
        b -= 1
    assert texto(GG[b - 1]).strip().startswith("B.10 Modelo white-box") or texto(GG[b - 2]).strip().startswith("B.10")
    ultimo_b = G[i_apc - 1]
    while not texto(ultimo_b).strip() and ultimo_b.find(".//" + qn("w:drawing")) is None:
        ultimo_b = ultimo_b.getprevious()
    copiar_do_grupo(doc, grupo, GG[a:b], ultimo_b)

    # ============================================================== fonte Gungsuh herdada do Google Docs (só nas nossas partes)
    n_fonte = 0
    nossos = [(i_bb, i_pinn), (i_ser, i_res), (i_r52, i_r53), (i_r55, i_fim), (i_apa, i_apc)]
    for a, b in nossos:
        for el in G[a:b]:
            for f in list(el.iter(qn("w:rFonts"))):
                if "Gungsuh" in f.attrib.values():
                    f.getparent().remove(f)
                    n_fonte += 1
    feito.append(f"fonte Gungsuh retirada de {n_fonte} trechos (Seções 4.3, 4.6, 5.2, 5.5 e Apêndices A e B)")

    # ============================================================== conferência e gravação
    def vivo(el) -> str:
        return "".join((x.text or "") for r in el.iter() if r.tag in (W_R, M_R) and cor_de(r) != VERMELHO
                       for x in r if x.tag in (W_T, M_T))
    i0 = next(i for i, el in enumerate(body) if el is G[i_apa])
    resto_ap = "".join(vivo(el) for el in list(body)[i0:])
    for ruim in ("Figura A.11", "lnt", "ln t,", "p1’ara", "e ,por", "fenomenológico puro", "Fenomenológico puro",
                 "(v1) com dez"):
        assert ruim not in resto_ap, f"sobrou no apêndice: {ruim}"
    tudo = "".join(vivo(el) for el in body)
    for ruim in ("lnt", "Eq. D.8", "(Seção E.8)", "construção da base de dados (Figura B.2)"):
        assert ruim not in tudo, f"sobrou: {ruim}"
    assert v24.ids_de_comentario(body) == comentarios, "marca de comentário perdida"
    doc.save(DESTINO)
    print(f"{len(feito)} alterações; gravado: {DESTINO.name}")
    for linha in feito:
        print("  ", linha)
    print("versão limpa:", v24.aceitar(body))
    assert v24.ids_de_comentario(body) == comentarios, "marca de comentário perdida na versão limpa"
    doc.save(LIMPO)
    print("gravado:", LIMPO.name)


if __name__ == "__main__":
    main()
