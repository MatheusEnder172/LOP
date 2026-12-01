# Apêndice E: proposta das linhas do híbrido serial

> **Inserida na v46 (29/11)**, com os textos encurtados abaixo, para caber na coluna estreita da tabela. Os itens entre colchetes ficaram abertos no Word para preencher depois.

Base: Tabelas E.1 e E.2 da GRUPO 14 e o *Guia de Inteligência Artificial* da UFMG.

O que o Guia pede no apêndice:
- a motivação de cada uso;
- o que a IA fez e o que os autores fizeram;
- as ferramentas, com versão e período;
- os prompts, ou onde estão registrados;
- os cuidados com figuras feitas com IA e com referências sugeridas por ela.

O Guia também diz que não é permitido terceirizar à IA a redação de textos. Por isso a linha "Texto" descreve com cuidado o que a IA fez e o que os autores fizeram. Os itens marcados com **[confirmar]** dependem de você.

## Tabela E.1: acrescentar

| Ferramenta | Desenvolvedor | Período de uso | Membros |
| :-- | :-- | :-- | :-- |
| Antigravity [confirmar o modelo usado, por exemplo Gemini …] | Google | set. 2026 | Matheus Henrique Borba Póvoas |

Na linha do Claude Code, o Guia recomenda informar a versão: "Claude Code (modelo Claude Opus 5.5)". **[confirmar** se os colegas usaram o mesmo modelo; senão, a versão vai só nas linhas do serial da E.2.**]**

## Tabela E.2: substituir a linha "Híbrido serial" por estas quatro

| Etapa | Ferramenta | Motivação | O que a IA fez | O que os autores fizeram |
| :-- | :-- | :-- | :-- | :-- |
| Híbrido serial: base teórica | Antigravity | Organizar a fundamentação do modelo e planejar as etapas. | Resumiu a dissertação de Bortot Coelho (2017), redigiu notas sobre o problema inverso e propôs um plano de etapas. | Leitura das fontes originais e conferência das equações; definição do escopo e das etapas. |
| Híbrido serial: código | Claude Code (Claude Opus 5.5) | Implementar o problema inverso, a rede neural e o acoplamento ao balanço populacional. | Gerou o código do problema inverso, da rede neural, da validação cruzada, da busca de hiperparâmetros, do comitê e do acoplamento; executou os testes e registrou cada etapa no diário do projeto. | Definição da grandeza prevista, da forma da taxa, das penalizações, da partição e do critério de escolha; decisões sobre a monotonia da taxa e o modelo final; verificação do código e dos resultados. |
| Híbrido serial: figuras e tabelas | Claude Code | Gerar figuras e tabelas com os números lidos das saídas do código. | Gerou os scripts dos gráficos, dos esquemas da metodologia e das tabelas dos Apêndices A e B. | Definição do conteúdo, do padrão e da notação de cada figura; conferência dos números. |
| Híbrido serial: texto e revisão | Claude Code | Apoiar a redação das seções do serial e revisar a consistência do documento. | Redigiu versões preliminares das Seções 4.5 e 5.4 e do Apêndice A, a partir das decisões e dos resultados dos autores; na revisão final, apontou erros e inconsistências. | Definição do conteúdo; revisão, cortes e reescrita do texto; [a confirmar: conferência das referências nas fontes originais]; aceitação ou recusa de cada alteração sugerida. |

## Sugestão para o grupo (texto logo abaixo da Tabela E.2)

O Guia pede os prompts. Como eles não cabem na tabela, vale uma frase como:

> Os comandos (*prompts*) e o registro de cada sessão de trabalho estão no diário do projeto (`DEVLOG.md`) e nos arquivos de instrução do repositório do código, disponíveis mediante solicitação.

**[confirmar]** se o grupo quer citar o repositório.

## Pontos que notei nas outras linhas (para os colegas)

- **"Ensaios novos" – "Gerou a planilha de cálculo das conversões":** o cálculo foi feito por um script em Python (`analisar_medicoes_novos.py`), não por uma planilha. O script também:
  - calibrou o teor de zinco w = 0,611 g/g nos 16 ensaios originais;
  - adotou um fator de diluição anterior de 1000, uma hipótese que vale declarar ou confirmar com o laboratório.
- **A mesma linha cita a "correção dos rótulos E2/E3",** o que contradiz a decisão de 15/11 de não mencionar a troca.
- **"Texto"** ainda está com "[ ]", e a Tabela E.1 ainda tem "[outras ferramentas]".
