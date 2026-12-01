# Ferramentas do relatório (Documento/ferramentas)

Scripts que escrevem e reorganizam o relatório em .docx (equações nativas, tabelas ABNT, figuras, texto em vermelho fora de Métodos).

- `docx_utils.py`: `SectionWriter`, `latex_to_omml`, `pintar`, `add_references`.
- `escrever_hibrido_serial.py`: texto longo da seção do híbrido serial (25/10). Alimenta o Apêndice E (E.2 a E.4).
- `escrever_resultados_hibrido.py`: Resultados do híbrido serial (25/10, em vermelho, ainda longos).
- `reestruturar_problema_inverso_v6.py`: gerou a v6 a partir da v5.
- `reorganizar_apendices_hibrido_serial.py`: gera a v7 (Metodologia enxuta e Apêndices B a E) a partir de `RELATÓRIO PARCIAL-fab.docx`, sem alterá-lo.
- `adicionar_resultados_apendices_v8.py`: gera a v8 a partir da v7 (sem alterá-la): remove o parágrafo repetido da abertura do híbrido serial e acrescenta, em vermelho, os resultados das análises concluídas nos Apêndices B (B.5), D (D.3) e E (E.5 a E.7), lendo os números dos CSVs de `Código/outputs/`.
- `adicionar_testes_achados_v9.py`: gera a v9 a partir da v8 (sem alterá-la): um parágrafo em Métodos (cor normal) sobre a positividade da taxa e, em vermelho no Apêndice E, as seções E.8 (perdas físicas D1 e D2), E.9 (ajuste fino ponta a ponta), E.10 (síntese e decisão: v2 mantida) e E.11 (previsão a priori dos 4 ensaios novos), lendo os números dos CSVs de `Código/outputs/`.
- `adicionar_resultados_v10.py`: gera a v10 a partir da v9 (sem alterá-la): escreve, em vermelho, a subseção de Resultados do modelo híbrido serial (antes de CONCLUSÕES), com os números lidos dos CSVs. As figuras e tabelas de apoio vêm de `Código/etapas/etapa_4_4_resultados_hibrido_serial/analisar_resultados.py`.
- `fisica_frases_v42.py`: gera a v42 a partir da `RELATÓRIO FINAL LOP_GRUPO 14.docx` (sem alterá-la), com as correções de física/conceito e de frases da revisão final (`Documento/revisao_GRUPO14_achados.md`, seções 2 e 5), em alterações controladas (autor "Revisão v42") e numa versão limpa; texto novo fora de Métodos em vermelho.
- `serial_v43.py`: gera a v43 a partir da GRUPO 14 mexendo só no híbrido serial (pedido de 28/11): as correções da v42 que caem no serial e as métricas do Apêndice A na convenção da Seção 4.1.4 (A.8/A.9 e Tabelas A.12/A.13 da v41, Figura A.12 de `figuras_metodologia/figura_a12_v43.py`, legendas B.10/B.12) e a coerência interna do serial (nomes nas Tabelas A.12/A.13, teto da reconstrução com o instante inicial, critério da validação cruzada, penalizações, duas frases de 4.5).
- `tudo_v44.py`: gera a v44 (documento único, comparado com a GRUPO 14): a v43 mais as correções de física e frases da v42 nas partes dos colegas (`serial_v43.gerar(todas=True)`).
- `tudo_v45.py`: gera a v45 = v44 + Apêndice A refeito com o instante inicial (textos, Tabelas A.4/A.7, critério da validação cruzada com 104 pontos, Figuras A.3/A.8/A.12 de `figuras_metodologia/figuras_apendice_a_v45.py`) e sem a fonte Gungsuh nos trechos do serial. Usa `serial_v43.gerar(todas=True)`; rodar `serial_v43.py` de novo também leva essas mudanças à v43.
- `tudo_v46.py`: gera a v46 a partir da v45 (marcada e limpa), acrescentando as linhas do serial no Apêndice E (`serial_v43.apendice_e`). Parte da v45 porque a `RELATÓRIO FINAL LOP_v41_limpo.docx`, de que `serial_v43.py`/`tudo_v45.py` dependem para o Apêndice A.8/A.9, foi apagada em 29/11; esses dois scripts não rodam mais sem ela.
- `analisar_contribuicao_penalidades.py`: contribuição de cada termo de penalização do problema inverso (saída em `Código/outputs/etapa_2_1/tabela_contribuicao_penalidades.csv`).

Os arquivos .docx não são versionados. Ver `PLANO_RETOMADA_PROXIMO_CHAT.md` na raiz do projeto.
