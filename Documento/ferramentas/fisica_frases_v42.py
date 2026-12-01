"""Gera a v42 a partir da `RELATÓRIO FINAL LOP_GRUPO 14.docx` (que não é alterada).

Revisão final de 28/11/2026, bloco "Física e frases" da lista `Documento/revisao_GRUPO14_achados.md`:
correções de física e conceito (itens 10 a 27, exceto o 14, retirado depois de conferir o código) e frases quebradas
ou com erro de digitação (seção 5 da lista). Numeração, métricas e o black-box ficam para depois.

Fora de Materiais e Métodos o texto novo sai em vermelho (regra do grupo); em Métodos, na cor normal.
Saídas: `RELATÓRIO FINAL LOP_v42.docx` (alterações controladas, autor "Revisão v42") e `..._v42_limpo.docx`.
Uso: python fisica_frases_v42.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

sys.path.insert(0, str(Path(__file__).resolve().parent))
import apendice_b_v31 as v31  # noqa: E402
from docx_utils import COR_FORA_METODOS, definir_cor  # noqa: E402

DOC_DIR = v31.DOC_DIR
BASE = DOC_DIR / "RELATÓRIO FINAL LOP_GRUPO 14.docx"
MARCADO = DOC_DIR / "RELATÓRIO FINAL LOP_v42.docx"
LIMPO = DOC_DIR / "RELATÓRIO FINAL LOP_v42_limpo.docx"
W_P, W_R = qn("w:p"), qn("w:r")
texto = v31.texto
v31.AUTOR, v31.DATA = "Revisão v42", "2026-11-28T18:00:00Z"


class Editor(v31.Editor):
    """Editor da v31 com o texto novo em vermelho quando o parágrafo está fora de Métodos."""

    vermelho = False

    def _run_novo(self, modelo, txt):
        n = v31.Editor._run_novo(modelo, txt)
        if self.vermelho:
            rpr = n.find(qn("w:rPr"))
            if rpr is None:
                rpr = n.makeelement(qn("w:rPr"), {})
                n.insert(0, rpr)
            definir_cor(rpr, COR_FORA_METODOS)
        return n


# (início do parágrafo, trecho antigo, trecho novo). Trecho antigo None = acrescentar no fim do parágrafo.
TROCAS = [
    # ---------------------------------------------------------------- 3.1.1 Termodinâmica
    ("Os diagramas Eh-pH apresentados estabelecem",
     "convertendo-se espontaneamente no cátion solúvel Zn⁺²", "convertendo-se espontaneamente no cátion solúvel Zn²⁺"),
    ("Os diagramas Eh-pH apresentados estabelecem",
     "tornando-se desfavorável em pH próximo de 5,5, com maior consumo do lixiviante.",
     "tornando-se desfavorável quando, com o consumo do lixiviante, o pH se aproxima de 5,5."),
    ("Os diagramas Eh-pH apresentados estabelecem",
     "Esse comportamento fundamenta o limite estequiométrico adotado como restrição aos modelos híbridos na Seção 4.1.3.",
     "Esse comportamento é coerente com o limite estequiométrico adotado como restrição aos modelos na Seção 4.1.3, "
     "que decorre do balanço de ácido: esgotado o ácido, a dissolução cessa."),
    ("Por sua vez, o diagrama do ferro demonstra",
     "sua transferência para a solução ocorre em cenários de maior escassez de ácido",
     "sua transferência para a solução só ocorre em meio mais ácido, com pH mais baixo"),
    ("A partir do estudo de Bortot Coelho (2017), a ferrita",
     "refere-se ao zinco elementar contido na fase ZnO", "refere-se ao zinco contido na fase ZnO"),
    ("A partir do estudo de Bortot Coelho (2017), a ferrita", "Seção 3.1.4.)", "Seção 3.1.4."),
    ("Além da estabilidade das fases sólidas, o ácido sulfúrico",
     "praticamente irreversível", "praticamente completa"),
    ("Além da estabilidade das fases sólidas, o ácido sulfúrico", ", por sua vez, é reversível", " é apenas parcial"),
    # ---------------------------------------------------------------- 3.1.3 Diagnóstico
    ("Primeiramente, a agitação permite avaliar",
     "a espessura da camada limite deixa de variar, e o aumento na rotação do impelidor não altera a velocidade de "
     "dissolução",
     "a resistência do filme torna-se desprezível frente às demais etapas, e o aumento na rotação do impelidor deixa "
     "de alterar a velocidade de dissolução"),
    # ---------------------------------------------------------------- 3.1.4 Concentrados reais
    ("Nesse contexto, os estudos evidenciam a alta complexidade",
     "Conforme discutido na Seção 3.1.1, a fração de ZnO é caracterizada por dissolução quase instantânea na presença "
     "de soluções ácidas moderadas.",
     "A dissolução do ZnO é termodinamicamente favorável em meio ácido (Seção 3.1.1) e, como mostram os ensaios "
     "cinéticos, quase instantânea em soluções ácidas moderadas."),
    # ---------------------------------------------------------------- 3.1.5 Balanço
    ("Além disso, a conversão da fase ZnO em regime batelada", ", que são avaliadas :", ":"),
    # ---------------------------------------------------------------- 3.2 Aprendizado de máquina
    ("Entre os métodos de regressão, destacam-se", " representa pela equação", ", representada pela equação"),
    ("Neste contexto, com intuito de diminuir essa limitação",
     "a função unidade linear retificada, RELU, a qual reduz o custo computacional, evita o problema do gradiente e é "
     "não diferenciável na origem, o que pode causar transtornos ao zerar o gradiente, resultando em uma rede que "
     "também não ocorre a retropropagação do erro.",
     "a função unidade linear retificada, ReLU, que reduz o custo computacional e atenua o desaparecimento do "
     "gradiente, pois sua derivada vale 1 para entradas positivas. Em contrapartida, a derivada é nula para entradas "
     "negativas, de modo que um neurônio que passe a receber apenas valores negativos deixa de ser atualizado pela "
     "retropropagação do erro; além disso, a função não é diferenciável na origem."),
    ("Associada à escolha da função de ativação", "inicialização de Globo", "inicialização de Glorot"),
    ("Outra estratégia que pode ser adotada", "chegam a soluções distintas", "cheguem a soluções distintas"),
    ("Um GP é definido pela função média", "sendo x e x’ são dois pontos", "sendo x e x’ dois pontos"),
    ("Antes de qualquer observação, a Equação",
     "Em cada ponto experimental, a previsão é distribuição normal",
     "Em qualquer ponto do domínio, a previsão é uma distribuição normal"),
    ("O núcleo tem o papel de representar",
     "como por exemplo, funções logarítmicas, exponenciais, quadráticas, dentre outras",
     "como a suavidade, a escala em que elas variam e uma eventual periodicidade"),
    ("Em processos químicos e hidrometalúrgicos", "atrapalhao", "atrapalha o"),
    ("Além disso, a confiabilidade da predição requer",
     "a de validação orienta o ajuste de hiperparâmetros e a evitar",
     "a de validação orienta o ajuste de hiperparâmetros e ajuda a evitar o"),
    ("Por fim, com intuito de encerrar o tópico",
     "entre as predições geradas e os dados experimentais de treino",
     "entre as predições geradas e os dados experimentais, tanto os de treino quanto os de validação e teste"),
    # ---------------------------------------------------------------- 4.1.2 / 4.1.3 (Métodos)
    ("é a massa de ustulado e ",
     "é o teor de zinco contido no ZnO, correspondente ao teor de 76,1% m/m (Bortot Coelho, 2017)",
     "= 0,611 g/g é o teor de zinco do sólido que reproduz as conversões finais dos 16 ensaios de Bortot Coelho "
     "(2017), igual ao zinco contido na fase ZnO (76,1% m/m de ZnO multiplicado pela fração mássica de zinco no ZnO, "
     "65,38/81,38)"),
    ("o paralelo cooperativo e o serial diferem entre si", "é importante dizermos que", "é importante destacar que"),
    ("o paralelo cooperativo e o serial diferem entre si", "impôr", "impor"),
    # ---------------------------------------------------------------- 4.2 white-box (Métodos)
    ("A distinção entre as bases numérica e mássica",
     "Uma densidade em base mássica, portanto, atribui às classes grossas um peso desproporcional, e a conversão para "
     "base numérica é fundamental para corrigir essa ponderação.",
     "Como o balanço populacional conserva o número de partículas, e não a massa, a densidade em base mássica precisa "
     "ser convertida para base numérica antes de servir como condição inicial."),
    ("Dessa forma, essa propriedade permite resolver o balanço", "da EDP à uma EDO", "da EDP a uma EDO"),
    ("em que t′ é a variável de integração",
     "em direção à menores de D até valores", "em direção a diâmetros menores, até se dissolver completamente quando"),
    ("em que t′ é a variável de integração", ", onde há dissolução completa.", "."),
    ("Na Tabela 4.2.2.1 compilam-se os parâmetros", None,
     " A constante cinética foi estimada por Balarini (2009) a 30 °C e é usada sem correção para os 40 °C dos "
     "ensaios. Pela energia de ativação de 13,45 kJ/mol, o valor a 40 °C seria cerca de 19% maior, o que tornaria a "
     "dissolução prevista ainda mais rápida; a correção, portanto, não reduziria os desvios do white-box discutidos "
     "na Seção 5.1."),
    # ---------------------------------------------------------------- 4.4 paralelo (Métodos)
    ("Na arquitetura híbrida paralela cooperativa citada",
     "a correção da modelagem híbrida ajuda no ajuste dos dados reduz", "a correção da modelagem híbrida reduz"),
    ("De acordo com Sansana et al. (2024), a arquitetura cooperativa", "concentrado do ustulado", "concentrado ustulado"),
    ("o resíduo dispõe", None, ""),  # marcador: o parágrafo seguinte da lista é o da média a priori
    ("com média a priori igual a média resíduos do treino", "igual a média resíduos", "igual à média dos resíduos"),
    ("O Processo Gaussiano modela o resíduo", "com média zero, inicialmente",
     "com média zero na escala padronizada, o que equivale à média dos resíduos de treino na escala original"),
    # ---------------------------------------------------------------- 4.5 serial (Métodos)
    ("Durante as simulações, os valores intermediários", "por interpolação ,",
     "por interpolação cúbica monotônica (PCHIP),"),
    ("Os valores de ν(t) do problema inverso", ".A base", ". A base"),
    ("As camadas ocultas são três blocos residuais", "não linear..", "não linear."),
    ("A positividade da taxa é a única restrição física", None,
     " No problema inverso, ao contrário, a forma da taxa torna os alvos decrescentes, mas como regularização da curva "
     "ajustada a cada ensaio, e não como restrição da rede."),
    ("A segunda operação é necessária", "fazendo que  a retração acumulada seja mantida constante..",
     "fazendo com que a retração acumulada seja mantida constante."),
    # ---------------------------------------------------------------- 5.1 white-box
    ("O white-box também foi confrontado com uma análise",
     "também foi confrontado com uma análise de sensibilidade, a qual variou-se a as conversões iniciais e finais da "
     "reação em função de η para cada concentração de ácido empregada.",
     "também foi submetido a uma análise de sensibilidade, na qual se calcularam as conversões em 0,5 min e em 15 min "
     "em função de η, para cada concentração de ácido do planejamento."),
    ("como o deslocamento do equilíbrio da reação e consumo do ácido", "podendo ser atribuída a aproximação",
     "podendo ser atribuída à aproximação"),
    ("como o deslocamento do equilíbrio da reação e consumo do ácido", None,
     " Essa aproximação explica também por que o desvio cresce com a concentração: a constante cinética foi estimada "
     "com 6 g/L de ácido (cerca de 0,06 mol/L), e, com a ordem aparente de 0,7, a lei de primeira ordem superestima a "
     "taxa por um fator que aumenta com a concentração, de cerca de 1,2 com 0,1 mol/L a cerca de 2,6 com 1,5 mol/L."),
    # ---------------------------------------------------------------- 5.2 black-box
    ("Com intuito de complementar esta seção", "porque recebeu esse ponto foi incluído",
     "porque esse ponto foi incluído"),
    ("Neste sentido, o ensaio E2 também apresenta", "de acordo com a tese de que", "de acordo com a hipótese de que"),
    # ---------------------------------------------------------------- 5.3 paralelo
    ("Em relação ao desempenho qualitativo do modelo híbrido paralelo", "observa-se que o regressor prevê",
     "observa-se que o modelo híbrido prevê"),
    ("Para os ensaios novos de E1 a E4", "antecipando o patamar de conversão de forma precisa",
     "atingindo o patamar de conversão antes do observado"),
    ("Em relação a análise de sensibilidade em t = 0,5 min",
     "o que explica a variação não linear de conversões entre os pontos experimentais na medida em que se varia o η",
     "mas isso não altera a forma da média prevista. A variação não linear das conversões entre os pontos "
     "experimentais, à medida que se varia o η, decorre de a correção voltar à média a priori longe dos dados, "
     "transição que ocorre em pouco espaço porque a escala de comprimento obtida para η é curta (Apêndice D)"),
    ("Nesse sentido, é possível afirmar que o modelo híbrido paralelo", "concentrado do ustulado",
     "concentrado ustulado"),
    # ---------------------------------------------------------------- 5.4 serial
    ("O comportamento observado nos gráficos de resultados da modelagem híbrida serial",
     "Por ser responsável por prever", "Como a rede apenas prevê"),
    ("O comportamento observado nos gráficos de resultados da modelagem híbrida serial",
     ", a previsão final da conversão de zinco fica responsável pela modelagem física",
     ", a conversão de zinco é calculada pela modelagem física"),
    ("Utilizando-se da mesma lógica, a previsão dos pontos intermediários",
     "pois a velocidade prevista para estes pontos é praticamente nula",
     "pois a velocidade prevista já é baixa a partir de 1 min e praticamente nula a partir de 2 min"),
    ("Por sua vez, o desempenho observado nos 4 novos ensaios", "nos 16 experimentos anteriores",
     "nos três ensaios de teste cego"),
    ("Conforme citado anteriormente, no ensaio E1",
     "houve um grande distanciamento do esperado e o desempenho avaliado, indicando que a modelagem híbrida serial "
     "performou pior que o modelo fenomenológico nesta condição",
     "as medições se afastaram do esperado, e a modelagem híbrida serial teve desempenho pior que o do modelo "
     "fenomenológico nessa condição"),
    ("O quarto ensaio teve seus pontos acima", "estequimétrico", "estequiométrico"),
    ("O quarto ensaio teve seus pontos acima", "ínicio", "início"),
    ("O quarto ensaio teve seus pontos acima", "a taxa de velocidade da lixiviação", "a velocidade da lixiviação"),
    ("No quesito da cinética da etapa inicial", "a curva é assíntota, tendendo a conversão de 100%",
     "a curva é assintótica, tendendo à conversão de 100%"),
    # ---------------------------------------------------------------- Apêndice A
    ("Este apêndice detalha as etapas de desenvolvimento do modelo híbrido serial",
     "a seleção da configuração, a seleção da configuração", "a seleção da configuração"),
    ("Em 12 dos 16 ensaios, algum parâmetro ficou no limite superior",
     "Esses parâmetros descrevem a etapa lenta, na qual há apenas uma medição (15 min), o que sugere que os dados "
     "determinam mal essa etapa e que os limites passam a atuar como uma regularização adicional.",
     "Nesses ensaios, os dois termos exponenciais não seguem os papéis da Tabela A.2: nos Ensaios 2, 6 e 7, b₁ é bem "
     "menor que b₂; nos Ensaios 8 a 10, os dois ficam em 4 min⁻¹ ou acima; e nos Ensaios 12 a 16, b₁ e b₂ são "
     "praticamente iguais. Assim, os limites atingidos por a₂ e b₂ correspondem à etapa inicial, anterior à primeira "
     "medição (0,5 min), e o de c, ao final do ensaio, em que há uma única medição (15 min). São justamente esses "
     "dois trechos que os dados determinam mal, e neles os limites passam a atuar como uma regularização adicional."),
    # ---------------------------------------------------------------- Apêndice C
    ("A densidade pode ser isolada e os fatores constantes", "incorporados à uma constante",
     "incorporados a uma constante"),
    ("os limites de integração também se alteram", "mas", "max"),
    ("O denominador da razão, ao ser submetido", "mas", "max"),
    # ---------------------------------------------------------------- Apêndice D
    ("Devido ao fato do modelo de Machine Learning",
     "Devido ao fato do modelo de Machine Learning não conhecer a estequiometria e nem condições iniciais, e a soma de",
     "Como o modelo de aprendizado de máquina não conhece a estequiometria nem a condição inicial, a soma de"),
    ("Para contornar este problema, utilizou-se o acoplador", "pode ferir as leis da física", "pode violar as leis físicas"),
    ("As restrições são efetivadas sobre a saída bruta",
     "As restrições são efetivadas sobre a saída bruta do modelo e é conferida antes da projeção.",
     "As restrições são aplicadas sobre a saída bruta do modelo, que é registrada antes da projeção."),
]
TROCAS = [t for t in TROCAS if t[0] != "o resíduo dispõe"]


def paragrafos(doc):
    """Todos os parágrafos do corpo (inclusive os de controles de conteúdo), em ordem, e o trecho de Métodos."""
    ps = [p for p in doc.element.body.iter(W_P) if p.getparent().tag != qn("w:tc")]
    tit = [texto(p).strip() for p in ps]
    i0 = tit.index("MATERIAIS E MÉTODOS")
    i1 = tit.index("RESULTADOS E DISCUSSÃO")
    return ps, range(i0, i1)


def gerar(marcado: bool):
    doc = Document(BASE)
    log: list[str] = []
    ed = Editor(marcado, log)
    ps, metodos = paragrafos(doc)
    falhas = []
    for inicio, antigo, novo in TROCAS:
        achados = [i for i, p in enumerate(ps) if inicio in texto(p)]
        if len(achados) != 1:
            falhas.append(f"[{len(achados)} parágrafos] {inicio}")
            continue
        i = achados[0]
        ed.vermelho = i not in metodos
        alvo = ps[i]
        filhos = [c for c in alvo if c.tag != qn("w:pPr")]
        if len(filhos) == 1 and filhos[0].tag == qn("w:sdt"):   # parágrafo inteiro dentro de um controle de conteúdo
            alvo = filhos[0].find(qn("w:sdtContent"))
        try:
            if antigo is None:
                ed.acrescentar(alvo, None, novo)
            else:
                ed.trocar(alvo, antigo, novo)
        except AssertionError as e:
            falhas.append(f"{inicio[:45]}… «{(antigo or '')[:40]}»: {str(e)[:120]}")
    return doc, log, falhas


def main() -> None:
    doc, log, falhas = gerar(marcado=True)
    doc.save(MARCADO)
    print("gravado:", MARCADO.name)
    doc, _, _ = gerar(marcado=False)
    doc.save(LIMPO)
    print("gravado:", LIMPO.name)
    print(f"{len(TROCAS) - len(falhas)} de {len(TROCAS)} alterações aplicadas")
    print("\n".join(log))
    if falhas:
        print("\nFALHAS:")
        print("\n".join(falhas))


if __name__ == "__main__":
    main()
