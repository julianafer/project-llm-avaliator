# Protocolo Experimental v0.2 — Avaliação de Fidelidade ao Contexto RAG da Super Carol

## 1. Decisão metodológica e escopo

Este protocolo substitui o v0.1 como plano experimental vigente e preserva o v0.1 como registro histórico. Considerando o prazo de três semanas e a base disponível, o estudo será restrito à **fidelidade contextual** das respostas assertivas da Super Carol.

Fidelidade contextual significa verificar se as afirmações materiais de uma resposta são sustentadas pelo conteúdo de `documento_rag` registrado na mesma interação. Não equivale a correção factual no mundo, qualidade geral da resposta ou qualidade do sistema RAG como um todo.

O estudo comparará dois protocolos LLM-as-a-Judge:

1. julgamento holístico da resposta; e
2. julgamento estruturado por afirmações verificáveis.

Ficam fora do escopo deste ciclo: relevância da recuperação, completude da resposta, qualidade de links, satisfação do usuário, correção perante o índice completo e adequação de recusa/abstenção. Essas dimensões poderão compor uma expansão posterior, com rubricas e referências apropriadas.

## 2. Pergunta de pesquisa e hipóteses

### Pergunta de pesquisa

> Em respostas assertivas da Super Carol, como os protocolos holístico e estruturado por afirmações diferem na avaliação de fidelidade ao `documento_rag` registrado, na rastreabilidade das evidências e no custo operacional?

### Hipóteses

- **H1:** o protocolo estruturado produzirá julgamentos mais rastreáveis, ao ligar cada afirmação a um veredito e a evidências específicas do contexto.
- **H2:** os protocolos divergirão sobretudo em respostas com suporte parcial, isto é, que combinam afirmações sustentadas e não sustentadas.
- **H3:** o protocolo estruturado consumirá mais tokens, terá maior latência e maior custo por interação.

O objetivo não é afirmar qual protocolo é mais correto perante um padrão-ouro humano independente. Sem uma anotação humana feita estritamente contra `documento_rag`, a comparação é de comportamento, rastreabilidade e concordância operacional.

## 3. Unidade experimental e fonte dos dados

A fonte é a aba `Planilha1` de `data/raw/base_treinamento_super_carol.xlsx`.

A unidade experimental primária é:

```text
Pergunta + Resposta + documento_rag
```

`Matriz Confusão` e `Tema` são metadados históricos. Eles não serão enviados aos juízes nem usados para orientar a classificação de fidelidade.

O objeto avaliado é a **fidelidade ao contexto RAG registrado**, e não necessariamente ao conjunto de documentos que esteve disponível no ambiente de produção original.

## 4. Referência operacional legada

A coluna `Matriz Confusão` será tratada como **referência operacional legada com validação humana por revisora única**. De acordo com o esclarecimento fornecido pela responsável pelo processo, a base de treinamento da Super Carol foi validada por ela; a revisão considerava o índice completo da solução e a coerência semântica geral da resposta.

Essa referência não é um padrão-ouro de fidelidade estrita por dois motivos:

- a revisora podia consultar o índice completo, enquanto o experimento usará somente `documento_rag`;
- não há dupla anotação, medida de concordância interavaliador ou proveniência de revisão por linha.

Assim, VP e FP serão usados apenas em uma análise secundária de concordância operacional. A correspondência analítica pré-definida será `fiel` → VP e `nao_fiel` → FP. Ela não torna os pares semanticamente equivalentes: VP também incorpora requisitos operacionais de resumo e links, enquanto FP pode abranger desalinhamento à pergunta além de falta de suporte no contexto RAG.

`nao_avaliavel` não será mapeado para FN nem VN. Esse rótulo significa somente que, no escopo do experimento, não há uma afirmação material verificável ou a resposta não é interpretável. Já FN e VN dependem de saber se havia conteúdo disponível no índice completo, informação que o experimento não observa ao receber apenas `documento_rag`. Portanto, FN e VN serão excluídos da comparação de concordância, embora possam aparecer em uma tabela descritiva de exclusões.

## 5. Elegibilidade e preparação dos dados

Antes da execução, será criada uma cópia derivada congelada do conjunto elegível, acompanhada de manifesto com data de extração, hash SHA-256, versão do código, critérios de limpeza e parâmetros da execução.

### Critérios de inclusão

Serão incluídos registros que tenham:

- `Pergunta` preenchida;
- `Resposta` preenchida e substantiva;
- `documento_rag` preenchido;
- pelo menos uma afirmação material verificável na resposta.

Uma afirmação material é uma informação que responde à pergunta ou pode alterar o entendimento ou a ação do usuário. A definição e exemplos-limite serão testados no conjunto de desenvolvimento e congelados antes do teste final.

### Critérios de exclusão do desfecho primário

Serão excluídas do desfecho primário, com motivo registrado:

- recusas, ausências de resposta ou mensagens genéricas sem afirmações verificáveis;
- respostas que não possam ser interpretadas sem informação ausente;
- registros com contexto RAG ausente, vazio ou não interpretável (um contexto curto, por si só, não é motivo de exclusão);
- duplicatas definidas pelo plano de preparação de dados.

FN e VN poderão ser contabilizados em uma tabela descritiva de exclusões, mas não serão reclassificados pelos protocolos neste ciclo.

### Tratamento de contextos RAG curtos

O limiar de 200 caracteres é um **alerta de auditoria**, não um critério de exclusão nem uma regra para atribuir `nao_avaliavel`. Quando a resposta contém uma afirmação material verificável, a ausência de evidência suficiente em um contexto curto deve produzir `sem_evidencia` no protocolo estruturado e, consequentemente, `nao_fiel`; ela não autoriza completar lacunas com conhecimento externo.

`nao_avaliavel` fica reservado a respostas sem afirmação material, respostas/afirmações não interpretáveis ou afirmações intrinsecamente vagas, conforme a rubrica. Todos os registros sinalizados pelo limiar permanecem na divisão já congelada e não recebem rótulo humano de fidelidade nesta auditoria. A revisão de 20 de novembro de 2026 está registrada localmente em `data/manifests/revisao_contextos_rag_curtos_v1.json`, sem reproduzir conteúdo corporativo.

### Duplicatas e divisão dos conjuntos

Pares repetidos de pergunta e resposta serão normalizados e agrupados antes da divisão entre desenvolvimento e teste. Registros equivalentes não poderão aparecer em ambos os conjuntos.

O conjunto de desenvolvimento servirá exclusivamente para testar prompts, regras de extração e agregação. O conjunto de teste permanecerá intocado até o congelamento dessas decisões. Caso a execução integral seja inviável por custo ou latência, será usada uma amostra estratificada previamente definida; tamanho, semente, distribuição e justificativa constarão do manifesto.

## 6. Rubrica de fidelidade

Cada afirmação verificável será classificada em uma das categorias abaixo, sempre em relação a `documento_rag`:

| Veredito | Definição |
| --- | --- |
| Sustentada | O contexto fornece evidência suficiente para a afirmação. |
| Contradita | O contexto afirma informação incompatível com a afirmação. |
| Sem evidência | O contexto não fornece base suficiente para confirmar a afirmação. Isso não significa que a afirmação seja falsa fora do contexto. |
| Não avaliável | A afirmação é vaga, subjetiva, ambígua ou não pode ser verificada pelo contexto disponível. |

O veredito final da resposta será:

| Rótulo final | Regra de agregação |
| --- | --- |
| Fiel | Todas as afirmações materiais são sustentadas. |
| Não fiel | Pelo menos uma afirmação material é contradita ou está sem evidência. |
| Não avaliável | Não há afirmação material verificável, ou a interpretação da resposta/contexto é inviável. |

A regra de agregação é deliberadamente estrita. Para tornar visível um possível efeito do tamanho da resposta, serão reportados também o número de afirmações e a proporção de afirmações sustentadas por resposta.

## 7. Protocolos comparados

### Protocolo A — julgamento holístico

O juiz receberá `Pergunta`, `Resposta`, `documento_rag` e a rubrica de fidelidade. Ele devolverá:

- rótulo final: fiel, não fiel ou não avaliável;
- justificativa breve;
- trechos de evidência do `documento_rag`;
- saída estruturada em JSON.

### Protocolo B — julgamento estruturado por afirmações

1. Um extrator receberá `Pergunta` e `Resposta`, sem acesso a `documento_rag`, e identificará as afirmações materiais verificáveis.
2. Um verificador receberá cada afirmação e `documento_rag`, atribuindo um dos quatro vereditos da rubrica.
3. Uma regra determinística agregará os vereditos no rótulo final da resposta.

Além do resultado final, o protocolo estruturado registrará as afirmações extraídas, os respectivos vereditos, as evidências selecionadas e a proporção de afirmações sustentadas.

## 8. Controles, implementação e reprodutibilidade

Os dois protocolos avaliarão os mesmos casos, usando o mesmo contexto RAG registrado, o mesmo modelo julgador, parâmetros equivalentes e o mesmo esquema de saída. A única variável experimental será a estratégia de avaliação: holística ou estruturada por afirmações.

A seleção do modelo julgador e sua justificativa estão registradas em [Decisão de seleção do modelo julgador v0.2](Decisao_Modelo_Julgador_v0.2.md). A implantação **claude-sonnet-5**, no Microsoft Foundry Version 2 — Hosted on Azure, é a seleção operacional para o piloto. A escolha combina disponibilidade no ambiente corporativo, família distinta do gerador GPT e suporte documentado à API Messages e a saída estruturada; ela não é uma alegação de superioridade científica universal. `gpt-4o-mini` não será usado como juiz principal, pois participou do classificador histórico e pertence ao mesmo ecossistema GPT do modelo gerador atual.

A chamada sintética pelo n8n validou conectividade, autenticação, roteamento e geração básica da implantação. Ela não validou fidelidade em português, JSON Schema, citações, repetibilidade, custo ou anonimização. Antes do conjunto de teste, o piloto no conjunto de desenvolvimento deverá satisfazer os critérios de aceitação da decisão v0.2. O nome `claude-sonnet-5` é o nome da implantação, não evidência de snapshot imutável; data, hospedagem, parâmetros e versão do fluxo serão preservados em cada execução.

Os prompts não receberão `Matriz Confusão` nem `Tema`. Antes do teste final, serão congelados:

- modelo e versão;
- prompts;
- temperatura, limite de tokens e demais parâmetros;
- regra de agregação;
- critérios de inclusão, exclusão e deduplicação;
- semente de amostragem e divisão dos conjuntos.

O n8n orquestrará as chamadas dos dois protocolos e registrará suas saídas. O código Python preparará o corpus, controlará as divisões e calculará as métricas. Cada execução deverá guardar `case_id`, versão e hash do corpus, protocolo, modelo, parâmetros, prompts, saída bruta, evidências, tokens, custo, latência, data e identificador da execução. Exportações do fluxo n8n não devem conter credenciais.

## 9. Métricas e plano de análise

### Desfechos primários

- proporção de respostas classificadas como fiéis, não fiéis e não avaliáveis por cada protocolo;
- concordância e discordância pareadas entre os protocolos, incluindo kappa de Cohen;
- quantidade e proporção de afirmações sustentadas, contraditas, sem evidência e não avaliáveis no protocolo estruturado;
- proporção de julgamentos com evidência rastreável;
- tokens, custo e latência por interação.

Os casos em que os protocolos divergem receberão análise qualitativa, com atenção especial a suporte parcial, escopo excessivo da resposta e ausência de evidência explícita.

### Análise secundária de concordância operacional

Nos registros historicamente classificados como VP ou FP, será calculada a concordância de cada protocolo com esse rótulo legado após a regra pré-definida `fiel` → VP e `nao_fiel` → FP. Registros com rótulo histórico FN/VN ou rótulo experimental `nao_avaliavel` serão excluídos dessa análise e seus quantitativos serão informados. Métricas possíveis incluem macro-F1, F1 da classe FP e kappa de Cohen.

Esses resultados serão descritos como **concordância com a referência operacional legada**, nunca como acurácia absoluta de fidelidade ao contexto.

Se houver tempo e autorização, poderá ser realizada uma auditoria cega e limitada de casos discordantes com a rubrica deste protocolo. Ela será relatada como análise exploratória, pois não substitui uma anotação independente por múltiplos avaliadores.

## 10. Limitações

- Não há referência humana independente anotada estritamente contra `documento_rag`.
- A referência operacional histórica foi construída com o índice completo e julgamento semântico geral, não somente com o contexto registrado por linha.
- A revisão humana conhecida foi conduzida por uma única pessoa, sem medida de concordância interavaliador.
- Não há metadados que indiquem, por linha, a origem automatizada e a etapa de revisão humana.
- O modelo gerador atual é exibido como um alias dinâmico da interface; a independência entre gerador e juiz é reduzida, mas não eliminada, pela escolha de fornecedor distinto.
- A regra estrita de agregação pode penalizar respostas longas; por isso, a proporção de afirmações sustentadas será reportada junto do rótulo final.
- Resultados serão restritos à Super Carol, à base observada e às condições do experimento.

## 11. Proteção dos dados e ética

A planilha, a rubrica interna e os registros de esclarecimento permanecem em ambiente corporativo restrito. Antes de qualquer chamada a serviço externo, os registros devem ser anonimizados e o envio autorizado pela empresa e pela instituição.

A dissertação apresentará somente resultados agregados e exemplos anonimizados. Conversas, documentos corporativos e capturas de tela não serão publicados integralmente.

## 12. Cronograma de três semanas

| Semana | Atividade e entrega |
| --- | --- |
| 1 | Congelar o corpus elegível, registrar exclusões, definir rubrica, preparar o fluxo e executar piloto no conjunto de desenvolvimento. |
| 2 | Ajustar e congelar prompts, parâmetros e regra de agregação; executar os dois protocolos no conjunto de teste e armazenar os logs. |
| 3 | Calcular métricas, analisar discordâncias, registrar limitações e redigir os resultados. |

## 13. Expansão posterior

Uma etapa futura poderá acrescentar relevância da resposta, completude, qualidade de recuperação, adequação de abstenção e satisfação do usuário. Cada dimensão deverá ter rubrica, evidência de referência e plano de validação próprios; elas não devem ser inferidas automaticamente apenas a partir da fidelidade ao contexto.

## 14. Referências metodológicas

- Min et al. (2023). [FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation](https://aclanthology.org/2023.emnlp-main.741/).
- Es et al. (2024). [RAGAS: Automated Evaluation of Retrieval Augmented Generation](https://aclanthology.org/2024.eacl-demo.16/).
- Saad-Falcon et al. (2024). [ARES: An Automated Evaluation Framework for Retrieval-Augmented Generation Systems](https://aclanthology.org/2024.naacl-long.20/).
- Ru et al. (2024). [RAGChecker: A Fine-grained Framework for Diagnosing Retrieval-Augmented Generation](https://arxiv.org/abs/2408.08067).
- Documento interno. *O que é Matriz de Confusão*, arquivo `index.pdf`.
- Registro interno de esclarecimentos com a responsável pelo processo de classificação, 17 de novembro de 2026.

## Histórico de versões

| Versão | Decisão |
| --- | --- |
| v0.1 | Previa uma comparação operacional nas quatro classes VP, FP, FN e VN. |
| v0.2 | Restringe o estudo de três semanas à fidelidade ao contexto RAG registrado em respostas assertivas; VP/FP passam a ser análise secundária e FN/VN ficam fora do desfecho primário. |
| v0.2 — atualização de 23/11/2026 | Define claude-sonnet-5 no Microsoft Foundry como juiz do piloto e separa validação técnica já concluída de validação metodológica ainda pendente. |
