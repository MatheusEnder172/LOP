# Revisão final: achados na versão GRUPO 14

Base: `RELATÓRIO FINAL LOP_GRUPO 14.docx` (28/11/2026, 10:56). A numeração ficou de fora, como combinado. As remissões que apontam para o lugar errado estão listadas no fim, para a passada de numeração.

Cada item traz um trecho entre aspas para achar no Word com Ctrl+F. As páginas citadas são as do PDF exportado (número impresso no rodapé).

Legenda: **[G]** grave ou depende de decisão do grupo · **[F]** física/conceito · **[C]** coerência entre partes · **[T]** texto · **[D]** diagramação

> **Decisão de 29/11 (registrada pelo usuário):** o Apêndice A **não leva** o ponto t = 10⁻⁶ min, porque a busca, a validação cruzada e a reconstrução não foram feitas com ele. As mudanças do Apêndice A para t = 10⁻⁶ na v43, v44 e v45 (A.8/A.9, Tabelas A.4, A.7, A.12 e A.13, valores da validação cruzada e Figuras A.3, A.8 e A.12) **não valem** para a versão final. O Apêndice A deve ficar em t > 0 e dizer isso explicitamente, para não contradizer a Seção 4.1.4.

> **Versão atual: v45 (29/11, madrugada): `RELATÓRIO FINAL LOP_v45.docx`** (alterações controladas contra a GRUPO 14, autor "Revisão v45") e `RELATÓRIO FINAL LOP_v45_limpo.docx`, gerados por `ferramentas/tudo_v45.py`. É a v44 com o **Apêndice A refeito com o instante inicial** (t = 10⁻⁶ min, Seção 4.1.4):
> - **A.2:** texto e Tabela A.4 da reconstrução com oito instantes. O RMSE por ensaio vai de 0,0044 a 0,0240 e o R² de 0,9853 a 0,9998. O RMSE global é 0,0128 (128 pontos) e 0,0133 (104 pontos de treino). O parágrafo do R² foi reescrito.
> - **A.3:** Tabela A.7 com os instantes avaliados (104, 24 e 128).
> - **A.7 e Métodos 4.5:** o critério da validação cruzada passa a usar 104 pontos (Equação 4.XX.22 com 1/104 e o parágrafo seguinte). A escolhida fica com 0,0305 ± 0,0046 e a do primeiro estágio com 0,0340 ± 0,0049. Esses valores são os do protocolo original multiplicados por √(91/104), porque a conversão no instante inicial é nula em todas as configurações; a ordem e a escolha não mudam, e o texto diz isso.
> - **Figuras:** A.3 (ponto medido em t = 0), A.8 (8 instantes e 104 pontos) e A.12 (os dois painéis), em `figuras_metodologia/figuras_apendice_a_v45.py`.
> - **Fonte "Gungsuh":** saiu dos trechos do serial; o grupo tinha deixado essa fonte coreana, de largura fixa, em 56 trechos. Nas outras partes ela continua, principalmente no "10⁻⁶" dos cabeçalhos das Tabelas B.1, B.7 e B.9 e nas páginas 24, 27, 32 e 49 (Revisão e 4.1.4). Fica para os colegas.
> - A edição das duas equações (1/91 → 1/104 e "ti>0" → "ti") não aparece como alteração controlada, porque o Word não marca bem mudanças dentro de equações. Está registrada aqui.

> **Documento único (28/11, noite): `RELATÓRIO FINAL LOP_v44.docx`**, comparado com a GRUPO 14 em alterações controladas (autor "Revisão v44"), e `RELATÓRIO FINAL LOP_v44_limpo.docx`, gerados por `ferramentas/tudo_v44.py`.
> - Juntam tudo o que foi feito: a v43 (serial completo, menos a numeração) e as 48 correções de física e frases da v42 nas partes dos colegas, como sugestão para eles aceitarem ou recusarem.
> - O que está apontado abaixo e não foi corrigido continua sem correção também na v44: lacunas, *black-box* e paralelo, coerência das outras partes, referências dos colegas, diagramação das outras partes e numeração.
> - As alterações do grupo que já estavam na GRUPO 14 ficaram como estavam, exceto a exclusão do Guilherme no parágrafo "Com δ1…" (ver abaixo).

> **Mudança de escopo (28/11, noite):** nossa parte passa a ser só o **híbrido serial** (Métodos 4.5, Resultados 5.4, Apêndice A e B.5/B.6). Nas outras partes, os problemas ficam apenas apontados nesta lista.
> - A versão para enviar é a **v43**: `RELATÓRIO FINAL LOP_v43.docx`, com alterações controladas (autor "Revisão v43"), e `RELATÓRIO FINAL LOP_v43_limpo.docx`, gerada da GRUPO 14 por `ferramentas/serial_v43.py`.
> - A v43 leva só as correções da v42 que caem no serial (16) e acerta as métricas do serial na convenção da Seção 4.1.4, com o instante inicial em t = 10⁻⁶ min:
>   - A.8 e A.9 (texto e Tabelas A.12 e A.13) voltam a ser os da v41;
>   - os números citados no texto foram atualizados (0,020 contra 0,015; 24 pontos);
>   - o painel (b) da Figura A.12 foi regerado (`figuras_metodologia/figura_a12_v43.py`);
>   - as legendas da B.10 (serial) e da B.12 dizem agora quantos pontos foram usados.
> - **Coerência interna do serial (também na v43):**
>   - as Tabelas A.12/A.13 e o texto da A.9 passam a usar "Configuração de referência (v1)" e "Modelo final", em vez de "MLP…", como nas Figuras A.11 e A.12;
>   - o teto da reconstrução (A.2) agora também aparece com o instante inicial: 0,0133 nos 104 pontos de treino, logo abaixo dos 0,0136 do modelo final;
>   - a A.7 diz que o critério da validação cruzada usa só t > 0, e por quê;
>   - a A.1 descreve as penalizações pelo tamanho real (nenhuma passa de 40% do termo de ajuste);
>   - em 4.5, "a qualidade da reconstrução é apresentada na Seção 5.XX" passa a "no Apêndice A (Seção A.2)";
>   - ainda em 4.5, o trecho de 0,25 a 2 min deixa de ser "onde ocorre a maior parte da conversão" (no Ensaio 9, X já é 0,68 em 0,25 min).
> - **Diagramação e referências do serial (também na v43):**
>   - saíram as quatro equações soltas no fim do parágrafo "Com δ1 = ν(t1)t1…", que geravam as letras soltas e o "A0Os". Eram o resto de uma frase que o Guilherme apagou com alteração controlada, então a remoção equivale a aceitar essa exclusão;
>   - os seis somatórios do serial ganharam o corpo que faltava, e os índices vazios deixaram de aparecer, o que tirou as caixinhas pontilhadas do serial;
>   - entraram na lista Bachlechner et al. (2021) e Hansen e Salamon (1990);
>   - os números das Eq. 4.XX.7 e 4.XX.8 ainda quebram de linha e devem se acertar com a numeração final.
> - **Correção da lista:** Bortot Coelho (2017) **está** nas Referências. A primeira extração não lia os parágrafos dentro de controles de conteúdo do Word. Refeita a conferência, faltam só Bachlechner (2021) e Hansen e Salamon (1990), já incluídas na v43, e, nas partes dos colegas, Dobbelaere et al. (2021), Schweidtmann et al. (2021 e 2023) e o Guia de IA da UFMG (2026).
> - Caixinhas que ficam para os colegas: Eq. 3.1.1.1 e τ ∝ R₀ (Revisão), Tabela 3.1.3.1, "η" na Tabela 4.1.1, vetor de entradas do paralelo (4.4) e média do comitê do paralelo (Apêndice D).
> - Conferido e certo no serial: a malha de 600 valores de δ (é o padrão do código, `pbm_batch.py`) e o símbolo ν usado em toda a parte. A malha de 500 valores aparece só no *white-box* (4.2): fica para o colega conferir.
> - A **v42** fica só como sugestão de redação para as partes dos colegas.
> - Decisões de 28/11: vale o *black-box* do colega (Apêndice B.3/B.4), e todas as tabelas seguem a convenção com t = 10⁻⁶ (Seção 4.1.4).
>
> **Para os colegas: métricas e *black-box*** (itens 4, 5 e 8, detalhados)
> - ***Black-box*:**
>   - A Tabela B.27 e a tabela da Seção 5.5 ainda usam o comitê antigo (Subetapa 3.2.7). Recalculá-las com o modelo do B.3/B.4.
>   - A descrição dos Métodos 4.3 é a do comitê antigo: 91 pontos sem t = 0, "ln t ou ln(t + 1)", 900 épocas, 32 combinações. Conferir se ainda descreve a rede retreinada, que prevê 0,006 a 0,009 em t = 10⁻⁶.
>   - Em 4.3, "R², RMSE e MAE" deveria ser "R², RMSE e erro máximo" (Seção 4.1.4).
>   - Legendas: a B.8 diz "sete pontos por ensaio", mas são oito com o instante inicial; a B.10 (*black-box*) diz "seis", mas são sete.
> - ***White-box*:** a legenda da B.4 diz "seis pontos", mas são sete.
> - **Paralelo:**
>   - As Tabelas B.23 a B.26 usam só t > 0 e têm a coluna MAE. Para seguir a 4.1.4, falta a coluna de 10⁻⁶ min e as métricas com esse ponto, sem o MAE. É por isso que o paralelo tem R² de −65 no E4 e os outros modelos não.
>   - Na B.25, os valores medidos do E4 (0,415 e 0,447) diferem dos das outras tabelas (0,416 e 0,448).
> - **Tabela B.27:**
>   - usa só t > 0 e o *black-box* antigo;
>   - fala em "cinco modelagens" (sobra do PINN; conferir também a Figura B.17);
>   - cita na legenda uma coluna de MAE que não existe.
> - **Seção 4.1.4:** "e pelo erro máximo… além do erro máximo" está repetido.

> **Andamento (28/11):** a seção 2 (física e conceito) e a seção 5 (frases) foram corrigidas na **v42**, gerada a partir da GRUPO 14 por `ferramentas/fisica_frases_v42.py`.
> - Saídas: `RELATÓRIO FINAL LOP_v42.docx` (alterações controladas, autor "Revisão v42") e `RELATÓRIO FINAL LOP_v42_limpo.docx`. O texto novo fora de Métodos está em vermelho.
> - Ficaram de fora a capa ("requisito parcial", que depende da disciplina) e a Equação 3.1.1.1 (a seta ⇌ continua; com "praticamente completa" no texto ela é aceitável).
> - Das frases da seção 5, ficaram as que dependem de numeração ("Tabela B.X", "(C14)").
> - O **item 14 foi retirado** depois de conferir o código. O w = 0,611 g/g foi calibrado para reproduzir as conversões finais dos 16 ensaios de Bortot Coelho (2017), e nesses ensaios os de η = 0,5 param em 0,50. Ou seja, na base usada, o teto empírico é η e não 1,06·η. A frase sobre E1 e E4 na Seção 5.1 continua como estava.
> - Também foi corrigido "Dmas" → "Dmax" no Apêndice C.4 (duas vezes).
> - Seções 1, 3, 4 e 6 ainda pendentes.

---

## 1. Lacunas e decisões do grupo

1. **[G] Conclusões não escritas.** O capítulo repete, palavra por palavra, o Objetivo Geral e os Objetivos Específicos.
2. **[G] Resumo e palavras-chave vazios** ("Aa", "Palavras-chave: Aa,").
3. **[G] Seção 5.5 (Comparação) é rascunho.** Tem a frase "é possível visualizar" sem continuação e a lista "O que vamos abordar: -Comparar blackbox puro…". A tabela da seção está com a legenda "Tabela 4.XX.8 – Parâmetros do treinamento da rede neural na configuração final", copiada dos Métodos do serial.
4. **[G] Há dois *black-box* diferentes no documento.**
   - As Tabelas B.7 e B.8 (Apêndice B.3) e a Tabela B.27 (B.14) não batem para o mesmo ensaio. Ensaio 8: B.7 prevê 0,797; 0,825; 0,847… e a B.27 dá RMSE 0,023. Com os valores da B.7, o RMSE seria 0,014. Ensaio 6: 0,007 (B.8) contra 0,003 (B.27).
   - A B.27 e a comparação usam `outputs/resultados_por_modelagem/comparacao_final/pontos_16_ensaios.csv` (coluna `puro`: 0,788; 0,820; 0,841…).
   - O B.3/B.4 vem de outra rodada do *black-box*. O grupo precisa escolher uma versão e gerar tudo a partir dela.
5. **[G] As métricas foram calculadas com conjuntos de pontos diferentes, então o mesmo modelo no mesmo ensaio aparece com números diferentes.**
   - Seção 4.1.4: o instante inicial "entra nas métricas como t = 10⁻⁶ min". O Apêndice A (A.8) usa "apenas os instantes com t > 0" e MAE no lugar do erro máximo.
   - White-box, Ensaio 1: RMSE 0,032 e R² 0,960 na B.2 (8 pontos, com t = 0), contra 0,034 e −0,409 na B.27 (7 pontos).
   - Serial, Ensaio 8: 0,023 na B.10 contra 0,0249 na A.13.
   - As legendas não dizem o que foi feito. A B.8 e a B.10 (serial) dizem "sete pontos", mas as contas usam 8. A B.12 diz "seis pontos", mas usa 7. Já o paralelo (B.24 e B.26) usa só t > 0, e por isso tem R² negativos (−65 no E4), enquanto os outros modelos têm R² de 0,7 a 0,99 nos mesmos ensaios.
   - **Sugestão:** adotar uma única convenção, recalcular e dizer qual é em 4.1.4. Prefiro só t > 0, porque o ponto X(0) = 0 é trivial e infla o R². É por isso que o *white-box* tem R² = 0,855 no Ensaio 8 (B.2) e R² = −0,675 no teste cego (A.12).
6. **[G] Seção 5.3 (paralelo) com as figuras do serial.** As duas figuras de sensibilidade dessa seção têm a legenda "…prevista pelo modelo **híbrido serial**…". Ou a figura está errada (faltam as do paralelo), ou a legenda está.
7. **[G] A troca de rótulos E2/E3 voltou a ser citada.** Em 15/11 o grupo decidiu não mencioná-la, mas ela aparece em:
   - 4.1.2: "revelou que as concentrações atribuídas aos Ensaios E2 e E3 só são compatíveis com a massa de sólido do outro ensaio…";
   - legenda da Figura 5.3.2: "com os rótulos de E2 e E3 trocados em relação à planilha do laboratório".

   Confirmar com o grupo se a decisão mudou.
8. **[G] Sobra do PINN no Apêndice B.14.** A Figura B.17 e a Tabela B.27 falam em "cinco modelagens", mas restaram quatro. Conferir também se a Figura B.17 ainda desenha a curva do PINN. A legenda da B.27 cita "erro absoluto médio (MAE)", mas a tabela não tem essa coluna.
9. **[G] Tabelas sem conteúdo visível no texto corrido.** Várias tabelas do Apêndice B (B.9 a B.12 e B.23 a B.27), a A.12, a A.13 e a 4.XX.8 estão dentro de "controles de conteúdo" do Word. Elas aparecem no PDF, mas somem em algumas conversões (Google Docs, por exemplo). Conferir depois da conversão final.

## 2. Física e conceito

10. **[F] Ferro: o sentido está invertido** (3.1.1). O trecho "sua transferência para a solução ocorre em cenários de maior escassez de ácido" está errado: o Fe₂O₃ se dissolve em pH mais baixo, ou seja, com **mais** ácido. Sugestão: "…ocorre apenas em meio mais ácido (pH mais baixo)".
11. **[F] ks medido a 30 °C e usado a 40 °C** (3.1.3 e Tabela 4.2.2.1). O texto diz que ks = 1,8 × 10⁴ µm/min "foi estimada a 30 °C", mas os ensaios são a 40 °C. Com Ea = 13,45 kJ/mol, ks(40 °C)/ks(30 °C) ≈ 1,19. Justificar em uma frase (por exemplo, "mantido o valor de Bortot Coelho (2017)") ou corrigir. A banca deve perguntar.
12. **[F] Argumento que pode reforçar a Seção 5.1.** O texto atribui o excesso de velocidade do *white-box* à "aproximação da lei cinética à primeira ordem". Dá para quantificar: ks foi calibrado com 6 g/L (≈ 0,06 mol/L). Como a ordem real é 0,7, a lei de 1ª ordem superestima a taxa por um fator de (C_A/0,06)^0,3 ≈ 2,6 a 1,5 mol/L. Isso explica por que o desvio é "ainda mais acentuado com ácidos mais concentrados". A correção de temperatura do item 11 iria no sentido contrário.
13. **[F] Definição de w na Equação 4.1.2.2.** O texto diz que "w é o teor de zinco contido no ZnO, correspondente ao teor de 76,1% m/m". Mas 76,1% é o teor de **ZnO** no ustulado. O código (`analisar_medicoes_novos.py`) usa w = 0,611 g Zn/g de sólido (0,761 × 65,38/81,38). Corrigir o texto para esse valor.
14. **[F] η e X estão em bases diferentes.**
    - A massa dos ensaios novos (e o η) usa o zinco **total** (0,65 g/g), e as massas da Tabela 4.1.2.1 conferem (6,7; 12,1; 6,7; 12,6 g). A conversão, porém, é referida ao zinco do **ZnO** (0,611 g/g). Com isso, o teto real é X ≤ η·0,65/0,611 ≈ 1,06·η, e não η.
    - Isso explica parte do "acima do teto estequiométrico" de E1 e E4 (5.1): o teto passa a 0,80 e 0,43. Os 1,7% de Zn das "demais fases" (Tabela 3.1.4.1), que podem se dissolver sem passar pelo ZnO, também contribuem.
    - Sugestão: citar as duas causas, além do fator de diluição e da concentração do ácido. A Seção 3.1.5 também define nB0 como "quantidade de zinco no sólido", e vale deixar claro que é o zinco total.
15. **[F] "Primeira ionização praticamente irreversível (Ka1 = 10³)"** (3.1.1). O termo correto é "praticamente **completa**". Além disso, a Equação 3.1.1.1 está desenhada com ⇌, o que contradiz a frase.
16. **[F] "zinco elementar contido na fase ZnO"** (3.1.1). Zinco elementar é o metal. O correto é "zinco contido na fase ZnO".
17. **[F] Limite estequiométrico** (3.1.1): "Esse comportamento fundamenta o limite estequiométrico…". O limite X ≤ η vem do balanço de ácido. A termodinâmica só justifica que a dissolução para quando o ácido acaba (pH ≈ 5,5).
18. **[F] "ZnO… dissolução quase instantânea", "conforme discutido na Seção 3.1.1"** (3.1.4). A 3.1.1 trata de termodinâmica: ser favorável não é o mesmo que ser rápido. Remeter à cinética (3.1.3).
19. **[F] Agitação** (3.1.3): "a partir de uma rotação crítica, a espessura da camada limite deixa de variar". O mais preciso é: a resistência do filme torna-se desprezível frente às outras etapas e o aumento da rotação deixa de alterar a taxa.
20. **[F] ReLU** (3.2): "é não diferenciável na origem, o que pode causar transtornos ao zerar o gradiente". O problema da ReLU que "morre" vem do gradiente nulo para **toda** entrada negativa, não da origem. E "evita o problema do gradiente" deveria ser "atenua o desaparecimento do gradiente".
21. **[F] Núcleo do GP** (3.2): "funções logarítmicas, exponenciais, quadráticas". O núcleo define suavidade, escala e periodicidade, não a família algébrica da função. Também em 3.2: "Em cada ponto experimental, a previsão é distribuição normal". O correto é "em qualquer ponto x".
22. **[F] GP na Seção 5.3:** "a incerteza… cresce à medida que se afasta deles, o que explica a variação não linear de conversões entre os pontos". A variância maior não muda a forma da **média**. A oscilação entre os pontos vem da média voltando à média a priori e da escala de comprimento curta em η (0,49, Apêndice D).
23. **[F] Média a priori do GP** (4.4): "com média a priori igual a média resíduos do treino" contra "ΔXreal(x) ~ GP(0,k(x,x)) com média zero". Ambos estão certos se for dito que a média é zero **na escala padronizada**, o que equivale à média dos resíduos na escala original. "k(x,x)" deveria ser "k(x,x′)".
24. **[F] Interpretação da Tabela A.5** (A.1): "Esses parâmetros descrevem a etapa lenta…". Em vários ensaios os dois termos trocam de papel ou se confundem.
    - Ensaios 2, 6 e 7: b₁ ≈ 0,2–0,3 < b₂ = 4. Ensaios 8 a 10: b₁ ≈ b₂ ≈ 4–6. Ensaios 13 a 16: b₁ ≈ b₂ ≈ 2.
    - Os limites atingidos por a₂ e b₂ correspondem à etapa **rápida**, antes de 0,5 min, onde não há medida. A única medida na etapa lenta (15 min) fica com c.
    - Sugestão: dizer que o que os dados determinam mal é o trecho anterior à primeira medição e o final do ensaio, e que os rótulos "rápida/lenta" da Tabela A.2 valem só como forma, não por ensaio.
25. **[F] Forma bi-exponencial e "não se impõe que a taxa decresça"** (4.5). A parametrização torna ν decrescente em todos os alvos, e a rede aprende esses alvos. Não há contradição, mas a banca pode perguntar. Uma frase resolve: no problema inverso, a forma decrescente é regularização, não restrição da rede.
26. **[F] Seção 5.4:** "a velocidade prevista para estes pontos [t = 1 e 2 min] é praticamente nula". A 2 min vale (Ensaio 9: ν = 0,028 µm/min). A 1 min ainda não (ν = 1,6 µm/min). Isso também conflita com 4.5.4, onde o trecho de 0,25 a 2 min é descrito como aquele "em que ocorre a maior parte da conversão".
27. **[F] Base mássica** (4.2.1): "Uma densidade em base mássica, portanto, atribui às classes grossas um peso desproporcional". As bases são apenas diferentes, nenhuma está errada. O balanço conta partículas, por isso precisa da base numérica.

## 3. Coerência entre partes

28. **[C] "entre as três arquiteturas híbridas"** (4.1). Existem duas, e a Tabela 4.1.1 tem duas linhas.
29. **[C] "sete instantes (0; 0,5; 1; 2; 3; 4; 5 e 15 min)"** (4.1.1). São oito valores (16 × 8 = 128). A mesma frase tem "Os modelos como variáveis de entrada", sem verbo.
30. **[C] Validação cruzada do paralelo** (4.4). O texto diz "oito dobras de dois ensaios, repetida dez vezes com partições sorteadas, como nos demais modelos" e, logo depois, "com as mesmas quatro dobras dos demais modelos". 13 ensaios não formam 8 dobras de 2, e os outros modelos usam 4 dobras fixas. O ganho com XPBM (0,022 → 0,021) é pequeno: vale dizer se é significativo.
31. **[C] Linha de base.** Em 4.1.4: "é adotada uma linha de base: a modelagem *white-box*". Em 4.3: o *black-box* "serve de linha de base para as abordagens híbridas".
32. **[C] Métricas do *black-box*** (4.3): "quantificadas por meio do R², RMSE e MAE". A Seção 4.1.4 fala em R², RMSE e erro máximo. No mesmo parágrafo, o teste cego é chamado de "etapa de validação", o que contradiz as definições da Revisão.
33. **[C] Ponto t = 0 no *black-box*** (4.3). O texto diz "Nd = 91 pontos" (13 × 7, sem t = 0) e, ao mesmo tempo, que t = 10⁻⁶ foi usado "para representar o ponto t = 0". O paralelo usa 104 pontos (13 × 8). Dizer se o t = 0 entrou no treino.
34. **[C] Entrada temporal do *black-box***: "como ln t ou ln(t + 1)". Qual das duas foi usada? Em 4.3.2 aparece só ln(t). Lembrete: escrever sempre ln(t), com parênteses.
35. **[C] Níveis de CA0 na sensibilidade** (4.1.4): "(0,1, 0,5, 1,5 e 2) mol/L, respectivamente". O planejamento é 0,1; 0,5; 1,0; 1,5 mol/L, e as legendas falam em "quatro níveis de CA0 do planejamento". O "respectivamente" também está sobrando.
36. **[C] Introdução x Objetivos e Métodos.** A Introdução diz que os 4 ensaios foram feitos "em condições intermediárias". Os Objetivos e o 4.1.2 dizem "três intermediárias e uma externa" (E4, η = 0,40).
37. **[C] Malha de δ:** "500 valores de δ" no *white-box* (4.2) e "600 valores de δ" no serial (4.5). Conferir no código.
38. **[C] Nome "MLP final" nas Tabelas A.12 e A.13.** Ali ele designa o híbrido serial, mas o *black-box* também é uma MLP. Sugestão: "Híbrido serial (comitê de dez redes)".
39. **[C] Seção 5.4:** "condiz com o obtido nos 16 experimentos anteriores". Os 16 incluem os ensaios de treino; o correto é "nos três de teste cego".
40. **[C] Símbolos:**
    - v(t), latino (3.1.4.8, 3.1.5.1, 4.2), contra ν(t), grego (4.1, 4.5);
    - ψ̄(D,t), ψ, ψ₀(D), f₀(D) e f_N(D) para densidades;
    - X_ZnO contra X_Zn;
    - em 3.2.4, "Xi = predito, Yi = real" colide com X = conversão;
    - o ν do núcleo de Matérn colide com ν(t).
41. **[C] Normalização na validação cruzada** (A.4). As médias usam todos os 13 ensaios, inclusive os de validação de cada dobra. O texto já justifica, mas contradiz a regra geral da Revisão 3.2 ("todos os parâmetros de normalização devem ser obtidos a partir do conjunto de treinamento"). Uma ressalva resolve.
42. **[C] Penalizações do problema inverso** (A.1): "efeito secundário" e "sem se sobrepor ao ajuste", mas a mediana é de 16% e o máximo de 38% do termo de ajuste. Suavizar a frase.

## 4. Referências

43. **[G] Faltam na lista** (corrigido em 28/11: Bortot Coelho (2017) está na lista):
    - Bachlechner et al. (2021);
    - Dobbelaere et al. (2021);
    - Hansen e Salamon (1990);
    - Schweidtmann et al. (2021);
    - Schweidtmann et al. (2023);
    - Guia de IA da UFMG (2026).
44. **[C] Kingma e Ba:** a lista traz 2015, o texto cita 2017 (Revisão e 4.3) e 2015 (4.5 e A.5).
45. **[C] Na lista e nunca citadas:** Bradley (2022), Haykin (2009), Kennedy e O'Hagan (2001), Levenspiel (1972), Mitchell (1997), Neal (1996), Russell e Norvig (2010), Su et al. (1992), Sun et al. (2021), Sutton e Barto (2018), Terven et al. (2025), Thompson e Kramer (1994), Williams e Rasmussen (1996). Cortar, ou citar onde fizer sentido.
46. **[T]** A referência de Prosser (1996) está quebrada em dois parágrafos. Há também o padrão de ponto antes da citação, como em ". (Schweidtmann et al., 2021)".

## 5. Frases quebradas e digitação

- 3.1.1: termina com "…melhor trabalhada na Seção 3.1.4.)", com parêntese sobrando.
- 3.1.5: "…pela razão entre as integrais de D³ψ, que são avaliadas :".
- 3.2.2: "σ representa pela equação 3.2.2.X" (representada); "inicialização de **Globo**" (Glorot); "chegam" (cheguem).
- 3.2.3: "sendo x e x' são"; "atrapalhao"; "a evitar overfitting".
- 3.2.4: "discrepância… e os dados experimentais **de treino**" (o certo é validação/teste).
- 4.1.3: "dizermos", "impôr", "tabela 4.1.3.X".
- 4.2.2: "redução da EDP **à** uma EDO"; "se desloca de forma rígida em direção à menores de D até valores D₀ ≤ δ(t)".
- 4.4: "o quanto a correção da modelagem híbrida ajuda no ajuste dos dados reduz o erro"; "igual a média resíduos".
- 4.5: "obtidos por interpolação , que preserva…" (falta o nome, PCHIP de Fritsch e Carlson); "(4.XX.6).A base"; "não linear.."; "fazendo que a retração… constante..".
- 5.1: "a qual variou-se a as conversões iniciais e finais".
- 5.2: "porque recebeu esse ponto foi incluído em seu treinamento"; "tese" (melhor: hipótese).
- 5.3: "antecipando o patamar de conversão de forma precisa" (contraditório); "o regressor prevê de forma satisfatória o patamar" (o certo é o modelo híbrido).
- 5.4: "a previsão final da conversão de zinco fica responsável pela modelagem física"; "estequimétrico", "ínicio", "taxa de velocidade", "assíntota".
- Apêndice A, introdução: "a seleção da configuração, a seleção da configuração".
- Apêndice D: "Devido ao fato do modelo de Machine Learning não conhecer… e a soma… pode ferir" (frase sem verbo principal); "As restrições são efetivadas… e é conferida".
- Capa: "requisito parcial", no relatório final. Conferir se é a fórmula da disciplina.

## 6. Diagramação visível no PDF

- **Caixinhas pontilhadas (⬚) nas equações**, nos somatórios e em índices vazios, nas páginas 13, 17, 18, 42, 59, 65, 68–70, 111, 114 e 148. Exemplos: Eq. 3.1.1.1, τ ∝ R₀, "𝑡, 𝐶𝐴0, 𝜂⬚" da Tabela 4.1.1, Σ das Eq. 4.XX.7, A.4 e A.6. Elas saem impressas.
- Página 64: letras soltas ("a", "t", "a") no pé da página. Página 65: "A0Os parâmetros…".
- Números das Equações 4.XX.7 e 4.XX.8 quebram em duas linhas ("(4.XX.7" / ")").
- Tabela B.2: duas linhas de "Fonte", uma delas sem fechar o parêntese ("(2026").
- "/" soltos no fim dos Métodos, das Referências e do Apêndice A.

## 7. Remissões erradas (para a passada de numeração)

- Composição do ustulado citada como Seção 3.1.5 e como 3.1.4.
- Balanço populacional citado como 3.1.6 e como 3.1.5.
- Conversão para base numérica citada como 4.2.1 e como 4.2.2.
- Paralelo e serial: Seções 4.4/4.5 (em 4.1) contra 4.5/4.6 (em 4.1.1).
- "cada mol de ZnO… consome um mol de H₂SO₄ (Equação 3.1.5.3)": a estequiometria é a 3.1.4.3.
- "Figura 1b" e "Figura 2a" (3.2, GP).
- "Equação (3.24)", "(3.25), (3.26) e (3.27)" (4.3).
- "Os resultados… podem ser observados na Figura 5.3.1", quando deveria ser a 5.3.2.
- Apêndice C cita o balanço populacional como "Equação (3.1.3.1)", que é Arrhenius.
- Apêndice B cita "Seções 5.1, 5.2 e 5.5" e "Seção 5.6".
- Subtítulo "C.2 Acoplador Físico" dentro do Apêndice D.

---

### O que foi conferido e está certo

- **Contas:** 10,2% de ferrita → 4,3% do Zn total; ρs = 69,2 mol/L; 5.490 parâmetros do *black-box*; 112/960/780 registros; 49 lotes e 45.472 atualizações; ln(95) = 4,55; 12% e 51% da faixa de tempo; médias e desvios da Tabela A.9 (inclusive mτ = 1,758); RMSE global 0,0137/0,0142 da A.2.
- **Números do serial:** 0,0202, R² = 0,888 e CV 0,0326 batem com o CSV.
- **Equações:** 3.1.4.5 a 3.1.4.8, 3.1.5.1 (sinal certo para partículas que encolhem), 3.1.5.3 a 3.1.5.5, 4.2.2.7 a 4.2.2.9, mudança de variável do Apêndice C e EP = σ/√10.
- A afirmação do Apêndice D de que o *white-box* depende só de CA0·t está correta: com τ = CA0·t, a EDO 4.2.2.9 deixa de ter CA0 explícito.
