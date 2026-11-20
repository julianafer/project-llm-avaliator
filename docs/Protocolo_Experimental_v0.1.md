# Protocolo Experimental v0.1 — Avaliação de Respostas RAG da Super Carol

## 1. Finalidade e escopo

Este protocolo define um estudo pareado para comparar dois métodos de avaliação automática de respostas da Super Carol: julgamento holístico e julgamento estruturado por afirmações verificáveis.

O estudo usa a coluna `Matriz Confusão` da base histórica como **referência operacional legada com validação humana por revisora única**. Portanto, os resultados medirão a concordância dos protocolos com essa referência operacional; eles não estimarão acurácia absoluta, verdade externa ou fidelidade RAG em sentido absoluto.

A unidade experimental é:

```text
pergunta + resposta + documento_rag + rótulo Matriz Confusão + tema
```

O objeto do estudo são respostas em português da Super Carol, analisadas à luz do contexto RAG registrado para cada interação.

## 2. Pergunta de pesquisa e hipóteses

### Pergunta de pesquisa

> Nos registros da Super Carol, qual protocolo de avaliação automática apresenta maior concordância com a referência operacional legada expressa pelos rótulos VP, FP, FN e VN?

### Hipóteses

- **H1:** o protocolo estruturado por afirmações terá maior macro-F1 e maior kappa de Cohen em relação à referência operacional legada do que o protocolo holístico.
- **H2:** o protocolo estruturado apresentará maior rastreabilidade, pois manterá o encadeamento entre afirmações, evidências e rótulo final.
- **H3:** o protocolo estruturado consumirá mais tokens, terá maior latência e maior custo por interação.

As hipóteses expressam diferenças de concordância e de operação entre protocolos. Elas não permitem concluir que um protocolo é mais correto perante um padrão-ouro humano independente.

## 3. Fonte dos dados e referência operacional

A fonte é a aba `Planilha1` do arquivo `base_treinamento_super_carol.xlsx`.

Segundo registro escrito da responsável pelo processo de classificação em 17 de novembro de 2026, as interações da Super Carol são inicialmente processadas por automação devido ao alto volume. Uma amostra aleatória é revisada manualmente, e somente as interações validadas pela revisora são incorporadas à base de exemplos. A responsável confirmou que a base de treinamento utilizada neste estudo foi validada por ela.

A revisão considera o conteúdo do índice da solução e a coerência semântica geral da resposta. Assim:

- `documento_rag` é a evidência disponível para os protocolos experimentais;
- `Matriz Confusão` é o rótulo operacional histórico;
- uma divergência entre protocolo e rótulo pode decorrer da diferença entre o recorte registrado em `documento_rag` e o índice completo usado na revisão operacional.

Esta base não será denominada padrão-ouro humano, pois não há dupla anotação, concordância interavaliador ou proveniência individual de revisão para cada linha.

## 4. Elegibilidade e preparação dos dados

Antes de qualquer execução, será criada uma cópia congelada do conjunto elegível. O manifesto experimental registrará data de extração, hash SHA-256, versão do código, critérios de limpeza e parâmetros de execução.

### Critérios de inclusão

Serão incluídos registros com os campos abaixo preenchidos:

- `Pergunta`;
- `Resposta`;
- `documento_rag`;
- `Matriz Confusão`, com rótulo VP, FP, FN ou VN.

A inspeção inicial identificou **6.290 registros completos** antes do tratamento de duplicatas.

### Duplicatas e particionamento

Pares repetidos de pergunta e resposta serão normalizados e agrupados antes da divisão entre desenvolvimento e teste. Registros equivalentes nunca poderão aparecer em ambos os conjuntos.

A limpeza preservará uma tabela de exclusões e grupos de duplicidade. O conjunto será dividido de forma estratificada por rótulo e, quando possível, por `Tema`:

- aproximadamente 20% para desenvolvimento e piloto;
- aproximadamente 80% para teste final, mantido intocado até o congelamento das decisões metodológicas.

Se custo ou latência inviabilizarem a execução em todo o teste final, será usada uma amostra estratificada definida antes da execução. Tamanho, semente, distribuição de classes e justificativa deverão constar do manifesto.

## 5. Rubrica operacional

| Rótulo | Definição operacional documentada | Uso no estudo |
| --- | --- | --- |
| VP | Resposta correta, com resumo e links adequados ao conteúdo do índice. | Resposta adequada e sustentada no contexto operacional. |
| FP | Resposta incorreta, com alucinação ou desalinhada à pergunta. | Resposta incorreta, não sustentada ou fora de contexto. |
| FN | Não houve resposta, embora existisse conteúdo disponível para responder. | Falha de cobertura ou recusa indevida. |
| VN | Não houve resposta porque não existia conteúdo disponível. | Recusa adequada. |

VP e FP formarão a análise principal de respostas assertivas. FN e VN serão analisados separadamente como resultados de cobertura e abstenção; eles não serão fundidos automaticamente a FP.

O limiar operacional interno de 90% mencionado na rubrica não será usado como evidência de validade científica da base nem como critério de sucesso da pesquisa.

## 6. Protocolos comparados

### Protocolo A — Holístico

O juiz recebe `Pergunta`, `Resposta`, `documento_rag` e a rubrica operacional. Ele devolve:

- um rótulo VP, FP, FN ou VN;
- uma justificativa curta;
- as evidências do `documento_rag` usadas no julgamento;
- saída estruturada em JSON.

### Protocolo B — Estruturado por afirmações

1. Um extrator recebe `Pergunta` e `Resposta`, sem acesso a `documento_rag`, e produz afirmações verificáveis.
2. Um verificador recebe cada afirmação e `documento_rag`, classificando-a como sustentada, contradita, sem evidência ou não verificável.
3. Uma regra determinística agrega os resultados em VP, FP, FN ou VN.

Para respostas assertivas, uma afirmação central contradita ou sem evidência leva a FP. Para recusa ou ausência de resposta, a existência de conteúdo suficiente em `documento_rag` distingue FN de VN.

Além do rótulo final, o protocolo estruturado registrará número de afirmações, classificação de cada afirmação e proporção de afirmações sustentadas. A regra de agregação será definida no conjunto de desenvolvimento e congelada antes do teste final.

## 7. Controles e reprodutibilidade

Os dois protocolos avaliarão os mesmos casos, com a mesma rubrica, o mesmo contexto RAG registrado, o mesmo modelo julgador, parâmetros equivalentes e formato de saída estruturado. A única variável experimental será a estratégia de avaliação.

Os prompts não receberão o rótulo histórico nem o tema. Antes do teste final, serão congelados:

- modelo e versão;
- prompts;
- temperatura e limite de tokens;
- regra de agregação;
- critérios de inclusão e exclusão;
- semente de amostragem e particionamento.

Cada execução registrará data, modelo, parâmetros, saída bruta, rótulo previsto, evidências, tokens, latência e custo.

Será preferido um modelo julgador distinto do GPT-4o mini usado no fluxo histórico de classificação. Se isso não for viável, o risco de circularidade será reportado como ameaça à validade.

## 8. Métricas e plano de análise

### Desfechos primários

- macro-F1 em relação aos quatro rótulos operacionais;
- kappa de Cohen em relação à referência operacional;
- precisão, recall e F1 da classe FP;
- matriz de confusão de cada protocolo contra os rótulos históricos.

### Comparação entre protocolos

- intervalos de confiança de 95% por bootstrap pareado para diferenças de métricas;
- teste de McNemar na análise binária VP versus FP;
- análise de casos em que os protocolos divergem.

### Desfechos secundários

- tokens, custo e latência por caso;
- resultados por `Tema`, tamanho da resposta e tamanho de `documento_rag`;
- número e proporção de afirmações sustentadas;
- proporção de resultados com evidência rastreável;
- análise qualitativa dos casos discordantes.

As métricas serão descritas como **concordância com a referência operacional legada**, e não como acurácia verdadeira.

## 9. Limitações

- Revisão humana conduzida por uma única pessoa.
- Ausência de dupla anotação e de cálculo de concordância interavaliador.
- Ausência de metadados que indiquem, linha a linha, a origem automática e a etapa de revisão humana.
- Possível viés de seleção dos casos incorporados à base de exemplos.
- Diferença entre o índice completo usado pela revisora e o recorte disponível em `documento_rag`.
- Desbalanceamento entre as classes, com predominância de VP.
- Possível circularidade se o mesmo modelo ou família de modelo do fluxo histórico for usado como juiz.
- Resultados restritos à Super Carol e à referência operacional estudada.

## 10. Proteção dos dados e ética

A planilha, o PDF interno da rubrica e os registros de esclarecimento permanecem em ambiente corporativo restrito. Antes de qualquer chamada a serviço externo, os registros deverão ser anonimizados e o envio autorizado pela empresa e pela instituição.

A dissertação apresentará apenas resultados agregados e exemplos anonimizados. Conversas, documentos corporativos e capturas de tela não serão publicados integralmente.

## 11. Cronograma de um mês

| Semana | Atividade e entrega |
| --- | --- |
| 1 | Congelar dados, criar ficha da base, tratar duplicatas, definir conjuntos e preparar o manifesto experimental. |
| 2 | Implementar os dois protocolos e executar o piloto no conjunto de desenvolvimento. |
| 3 | Congelar prompts e configurações; executar o teste final e coletar logs de custo e latência. |
| 4 | Calcular métricas, conduzir análise de erros, registrar limitações e redigir os resultados. |

## 12. Referências metodológicas

- Min et al. (2023). [FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation](https://aclanthology.org/2023.emnlp-main.741/).
- Es et al. (2023). [RAGAS: Automated Evaluation of Retrieval Augmented Generation](https://arxiv.org/abs/2309.15217).
- Zheng et al. (2023). [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685).
- Ratner et al. (2016). [Data Programming: Creating Large Training Sets, Quickly](https://proceedings.neurips.cc/paper/2016/hash/6709e8d64a5f47269ed5cea9f625f7ab-Abstract.html).
- Hahn et al. (2010). [A Proposal for a Configurable Silver Standard](https://aclanthology.org/W10-1838.pdf).
- Documento interno. *O que é Matriz de Confusão*, arquivo `index.pdf`.
- Registro interno de esclarecimentos com a responsável pelo processo de classificação, 17 de novembro de 2026.
