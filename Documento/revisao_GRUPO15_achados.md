# Revisão final — RELATÓRIO FINAL LOP_GRUPO 15 (29/11/2026)

Conferido a partir do .docx exportado (143 páginas no Word). Os números de página do sumário
não puderam ser conferidos: o sumário é do Google Docs e a paginação do Word é diferente.

## O que está certo (conferido de forma automática)

- Figuras e tabelas: numeração sequencial em todas as seções e apêndices, sem buracos; todas
  são citadas no texto; nenhuma das 318 remissões (Figura/Tabela/Seção/Equação/Apêndice)
  aponta para algo que não existe; nenhum campo com "Erro! A origem da referência...".
- Equações: 3.1.1.1 a 4.5.7.1, A.1 a A.7, C.1 a C.15 e D.1 a D.4; as remissões a equações batem.
- Referências: 54 itens, todos citados no texto, e toda citação do texto tem referência.
- Sem texto em vermelho e sem alterações controladas.
- Números do serial batem entre si: Tabela 5.5.1 e B.12 = B.10/A.12/A.13 com o fator √(7/8)
  do ponto t = 10⁻⁶; contagens da Tabela A.5 (12 ensaios, b₂ 7, a₂ 7, c 5), médias da
  Tabela A.9, perdas da Tabela A.10, 928 × 49 = 45.472, médias de RMSE E2–E4 da Seção 5.5.
- Apêndice A coerente internamente com t > 0 (A.2, A.4, A.7, A.12, A.13), como decidido.

## Parte do serial (nossa) — corrigir no Google Docs

1. **4.5.1, palavras apagadas**: "obtidos por interpolação , que preserva" → "obtidos por
   interpolação cúbica monotônica (PCHIP), que preserva" (estava assim na v46).
2. **4.5.1, "500 valores de δ"**: na v46 e no código do serial (`src/physics/pbm_batch.py`,
   `n_delta_points=600`) são **600**. O colega parece ter igualado ao texto do white-box (4.2.2,
   que também diz 500; vale ele conferir).
3. **Tabela B.10, legenda**: diz "(sete pontos por ensaio)", mas os valores são com oito
   (Ensaio 7: 0,020 = 0,0217 × √(7/8)). Trocar por "(oito pontos por ensaio, incluindo
   t = 10⁻⁶ min)", igual à B.14. Na B.12, por coerência com a B.16: "(sete pontos por ensaio,
   incluindo t = 10⁻⁶ min)".
4. **Apêndice A.8, deixar a inconsistência declarada** (sem isso, o leitor vê R² do white-box no
   teste cego de −0,675 na A.12 e 0,945 na Tabela 5.5.1). Trocar "calculados conforme a
   Seção 4.1.4 (...). As métricas foram calculadas (...) apenas nos instantes com t > 0." por:
   > "(...) calculados pelas Equações (3.2.6.1) a (3.2.6.3) (Chicco; Warrens; Jurman, 2021), sobre a
   > conversão de zinco, apenas nos instantes com t > 0. Diferentemente da Seção 4.1.4 e do
   > Capítulo 5, o instante inicial (t = 10⁻⁶ min) não entra nestas métricas, porque a reconstrução
   > do problema inverso, a validação cruzada e a busca de hiperparâmetros foram feitas sem ele.
   > Por isso, os valores deste apêndice diferem dos das Tabelas 5.5.1 e B.10, sobretudo no R²,
   > que fica menor sem o ponto inicial de conversão nula."
5. **A.2, parágrafo depois da Tabela A.5**: "Esses parâmetros descrevem a etapa lenta" contradiz a
   própria tabela (Ensaio 7: b₁ = 0,25 e b₂ = 4,00, ou seja, o termo de a₂/b₂ é o rápido). A v46
   tinha a versão corrigida, que não depende do t = 10⁻⁶:
   > "Nesses ensaios, os dois termos exponenciais não seguem os papéis da Tabela A.2: nos Ensaios
   > 2, 6 e 7, b₁ é bem menor que b₂; nos Ensaios 8 a 10, os dois ficam em 4 min⁻¹ ou acima; e nos
   > Ensaios 12 a 16, b₁ e b₂ são praticamente iguais. Assim, os limites atingidos por a₂ e b₂
   > correspondem à etapa inicial, anterior à primeira medição (0,5 min), e o de c, ao final do
   > ensaio, em que há uma única medição (15 min). São justamente esses dois trechos que os dados
   > determinam mal, e neles os limites passam a atuar como uma regularização adicional."
6. **5.4, comentário do Rodrigo**: tirar "e, para as regiões fora da faixa de treino, não houve
   nenhuma discrepância com o que é relatado na literatura" (não há citação). Se quiser manter a
   ideia: "e, fora da faixa de treino, a curva continua respeitando o limite estequiométrico."
7. **5.4, remissão errada**: "Esses valores podem ser observados e comparados na Tabela B.10" →
   **B.9** (a B.10 tem métricas; as conversões de 2 a 15 min estão na B.9).
8. **5.4, redação** (a v46 tinha versões melhores de algumas):
   - "Por ser responsável por prever ν(t), a previsão final da conversão de zinco fica responsável
     pela modelagem física" → "Como a rede apenas prevê ν(t), a conversão de zinco é calculada
     pela modelagem física".
   - "no ensaio E1 houve um grande distanciamento do esperado e o desempenho avaliado, indicando
     que (...) performou pior" → "no ensaio E1 as medições se afastaram do esperado, e a
     modelagem híbrida serial teve desempenho pior que o do modelo fenomenológico nessa condição".
   - "estequimétrico" → "estequiométrico"; "ínicio" → "início" (também na 5.5);
     "taxa de velocidade da lixiviação" → "velocidade da lixiviação".
   - "termina de forma assíntota" → "termina de forma assintótica"; "a curva é assíntota,
     tendendo a conversão de 100%" → "a curva é assintótica, tendendo à conversão de 100%".
   - "o quanto menor é C_A0, menor serão" → "quanto menor é C_A0, menores são".
9. **4.5.4 e 4.5.7**: ponto duplo em "correção não linear.." e "mantida constante.."; "fazendo
   que  a retração" → "fazendo com que a retração".
10. **Apêndice A, abertura**: "e a seleção da configuração, a seleção da configuração e o
    desempenho" → "e a seleção da configuração e o desempenho".
11. **A.1**: "os da Equação (4.5.2.3) e (4.5.2.4)" → "os das Equações (4.5.2.3) e (4.5.2.4)".
12. **A.2**: "Esse valor é o erro mínimo que o modelo híbrido pode ter" → "Esse valor corresponde,
    aproximadamente, ao menor erro que o modelo híbrido pode ter" (o treino do serial deu 0,0145,
    contra 0,0142 da reconstrução: é aproximado, não um limite rigoroso).
13. Opcional: Figuras 5.4.3 (15 min) e 5.4.4 (0,5 min) estão na ordem inversa das Seções 5.1 a
    5.3 (0,5 min antes de 15 min). Legenda da Figura 4.5.4.1: "ln (t)" → "ln(t)".

## Partes dos colegas — só apontar

**Mais importantes (conteúdo)**
- **Apêndice E, Tabela E.2 (Ensaios novos)**: "correção dos rótulos E2/E3" contraria a decisão
  do grupo de 15/11 de não mencionar a troca. Tirar esse trecho.
- **Conclusão**: "os modelos híbridos apresentaram RMSE inferior que o do white-box no teste cego,
  nos 16 ensaios e nos ensaios novos, desconsiderando-se o ensaio E1" é falso para o E4
  (white-box 0,033; serial 0,038; paralelo 0,077). Sugestão: "(...) no teste cego, nos 16 ensaios,
  nos ensaios E2 e E3 e na média de E2 a E4".
- **Conclusão**: "O RMSE de 0,154 no ensaio E1, frente a 0,010 nos ensaios de treino" → o 0,010
  é dos 16 ensaios (Tabela 5.5.1), não do treino.
- **5.5**: "conforme observado na Figura 5.5.1 (...) No ensaio E2" e "Pela Figura 5.5.1 (...) nos
  ensaios E2 e E3": a Figura 5.5.1 só mostra os Ensaios 7, 8 e 14. Remeter às Figuras 5.x.2 dos
  ensaios novos ou reescrever com os ensaios cegos.
- **5.5**: "o melhor desempenho do white-box no ensaio E4": na Tabela 5.5.1 o black-box tem as
  melhores métricas no E4 (RMSE 0,025; R² 0,974). Qualificar: "entre os modelos que respeitam o
  limite estequiométrico".
- **5.5**: "No conjunto de treinamento e de teste cego" → "Nos 16 ensaios e no teste cego";
  "0,04 nos cegos" → "0,040".
- **4.1.2**: w é descrito como "teor de zinco contido no ZnO, correspondente ao teor de 76,1% m/m";
  pelo comentário do Rodrigo, 76% é o teor de **ZnO** no concentrado e o Zn contido no ZnO é
  61,1%. Conferir qual valor entrou na conta e ajustar a frase.
- **4.4.3 c)** "média a priori igual à média dos resíduos do treino" e, logo depois,
  "GP(0, k) com média zero": deixar claro que a média é zero na escala padronizada.

**Comentários ainda abertos no documento (14)** — resolver antes de exportar:
Rodrigo #4 (teor de Zn/η), #6 "numerar as equações" (Guilherme; parece feito), #8 quebra de
página, #9/#10 parte enxugada; Daniel #0/#1 resumo; Daniel #5 formatação de w_ji que não
renderiza no PDF; e os seus: #2 "Lembrar de atualizar" (sumário), #3 introdução "cara de IA",
#13 numeração do Apêndice B (feita), #11/#12 Tabelas A.12/A.13 "desatualizadas" (ficam como
estão, com a frase do item 4 acima), #7 (item 6 acima).

**Forma**
- Sumário: atualizar no Google Docs logo antes de gerar o PDF.
- 4.1.4: "(Chicco; Warrens; Jurman, 2021)" solto depois do ponto final; "respectivamente ." com
  ponto solto na linha seguinte.
- 4.3.1: "ln t" → "ln(t)".
- 4.4: "o quanto a correção da modelagem híbrida ajuda no ajuste dos dados reduz o erro" (frase
  quebrada); 4.4.2: "como nos demais modelos" repetido; "Na figura 4.4.2.1" → "Figura".
- 4.1.3: "impôr" → "impor"; "é importante dizermos" → "é importante destacar".
- Minúsculas: "seção 3.2.6" (2×), "seção 3.2.3", "(seção 4.5)".
- Apêndice C: "(C14)" → "(C.14)".
- Apêndice D: "informação que já está contida em X_PBM" sem ponto final; "Devido ao fato do
  modelo (...) e a soma (...) pode ferir as leis da física" (frase quebrada); "acoplador físico
  ℛ [ ]" com colchetes vazios.
- Legendas: Seção 3 usa "Figura 3.1.1.1: ..." e o resto usa "–"; Figuras 3.2.2.1, 4.1.1.1 e
  4.4.2.1 usam "-". Padronizar com travessão.
- Objetivos: o item f) termina com ";" (último item → ".").
- Introdução: "duas arquiteturas híbridas e uma puramente orientada a dados", mas só as híbridas
  são descritas; "Em segundo lugar, a segunda arquitetura" é redundante.
- Resumo: "Com essa razão" → "Para isso"; "análise de sensibilidade segundo o erro no teste cego"
  está confuso.
- Apêndice B: B.5/B.6 (serial) vêm antes de B.7/B.8 (paralelo), ao contrário do Capítulo 5.
- Referências: GUAN e SCHWEIDTMANN (2021) com prenomes por extenso, diferente das demais;
  "Dec." vs "dez."; WADSWORTH com "p. 133." (conferir intervalo); MATÉRN sem o recuo das demais.
