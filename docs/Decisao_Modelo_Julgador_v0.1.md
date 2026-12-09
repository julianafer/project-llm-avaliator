# Decisão de seleção do modelo julgador v0.1

> **Histórico:** esta decisão foi substituída para fins operacionais pela [Decisão de seleção do modelo julgador v0.2](Decisao_Modelo_Julgador_v0.2.md), após a confirmação de que Gemini não está disponível no catálogo corporativo autorizado e da validação técnica de claude-sonnet-5. O conteúdo abaixo é preservado como registro da análise anterior.

> **Estado:** rascunho metodológico atualizado em 20 de novembro de 2026. **Gemini 2.5 Flash** é o modelo julgador definido para o experimento. A execução permanece condicionada à autorização institucional, à anonimização, ao identificador fixo disponibilizado pela API e ao piloto no conjunto de desenvolvimento. Claimify não seleciona Mistral Large como melhor juiz; apenas fornece evidência para extração de afirmações.

## Estado confirmado do agente avaliado

Uma captura de tela fornecida pela pesquisadora em 20 de novembro de 2026 registra que a Super Carol está configurada com **GPT Chat Latest (Oct 2026)** e foi migrada de GPT-4.1. Esse é o modelo gerador das respostas avaliadas neste estudo.

O nome exibido é um alias da interface do agente, e não um identificador de API nem um snapshot imutável. Portanto, não permite inferir a versão técnica exata usada internamente nem deve ser reutilizado como identificação do juiz experimental. A documentação da OpenAI diferencia modelos usados no ChatGPT de modelos recomendados para API e recomenda fixar snapshots de API para preservar comportamento reprodutível. [Catálogo de modelos da OpenAI](https://developers.openai.com/api/docs/models/all), [guia de geração de texto](https://developers.openai.com/api/docs/guides/text).

## Decisão

`gpt-4o-mini` está **excluído como juiz principal** do experimento.

**Gemini 2.5 Flash** é o modelo julgador definido para o experimento. A configuração usará o identificador fixo/snapshot que estiver disponível no endpoint autorizado; o nome da família não será tratado como versão reproduzível. Claude Sonnet e Mistral Large permanecem apenas como alternativas de contingência se Gemini não puder ser autorizado ou não cumprir os critérios do piloto.

O mesmo modelo e snapshot selecionados após o piloto deverão executar os três papéis: julgamento holístico, extração de afirmações e verificação de afirmações. A separação mecânica de sentenças, se necessária, será determinística e local. Assim, a variável principal continua sendo o protocolo de avaliação, e não a capacidade de modelos diferentes.

## Justificativa para não usar gpt-4o-mini

1. O modelo não é independente do ecossistema que gerou a resposta avaliada: a Super Carol usa um modelo GPT, ainda que o alias atual não revele o snapshot técnico. Isso não prova viés entre modelos GPT distintos, mas reduz a independência desejável do avaliador.
2. `gpt-4o-mini` aparece explicitamente em scripts históricos que classificaram matriz e temas da Super Carol. Usá-lo novamente criaria risco adicional de circularidade ao comparar os resultados com a referência operacional legada.
3. Estudos mostram que LLMs podem favorecer textos reconhecidos como próprios e que métricas generativas podem inflar avaliações de saídas de sua própria família. Os estudos não provam esse efeito para cada par de versões GPT, mas justificam evitar essa aproximação quando há alternativa autorizável. [Panickssery, Bowman e Feng (2024)](https://proceedings.neurips.cc/paper_files/paper/2024/file/7f1f0218e45f5414c79c0679633e47bc-Paper-Conference.pdf), [Liu, Moosavi e Lin (2024)](https://aclanthology.org/2024.findings-acl.753/).
4. A documentação pública atual lista GPT-4o mini como modelo depreciado. A disponibilidade no ambiente Azure corporativo deve ser confirmada separadamente, mas não será motivo para adotá-lo em um experimento novo. [Catálogo de modelos da OpenAI](https://developers.openai.com/api/docs/models/all)

## Resultados publicados para Gemini 2.5 Flash

O relatório técnico **FACTS Leaderboard** avaliou modelos julgadores em uma tarefa próxima desta pesquisa: decidir se uma resposta inteira está fundamentada no pedido e no documento fornecido. Contra rótulos humanos em uma amostra privada de 320 casos, `gemini-2.5-flash` com o prompt v2 obteve Macro-F1 de 65,33, F1 de 84,51 para a classe fundamentada, F1 de 46,15 para a classe não fundamentada, acurácia de 75,94, precisão de 85,71 e revocação de 83,33. No mesmo estudo, `gemini-2.5-pro` obteve Macro-F1 de 64,87 e `claude-3-5-sonnet-20241022`, 53,15. [Cheng et al. (2025)](https://storage.googleapis.com/deepmind-media/FACTS/FACTS_benchmark_suite_paper.pdf)

Essa evidência não demonstra superioridade universal de Gemini: é um relatório técnico de Google Research/DeepMind, usa casos privados em inglês, rótulo binário para a resposta inteira e não avalia extração de afirmações nem RAG corporativo em português. O identificador efetivamente oferecido pela API deverá ser registrado e submetido ao piloto; um nome de família não substitui um snapshot fixo.

Como evidência complementar de geração RAG, GaRAGe encontrou a maior factualidade entre os modelos comparados para Gemini 1.5 Flash, seguido por Nova Pro, Claude 3.5 Sonnet e GPT-4o. Esse resultado avalia o **gerador**, não o juiz, e por isso apenas reforça a inclusão de Gemini na shortlist. [Sorodoc et al. (2025)](https://aclanthology.org/2025.findings-acl.875/)

## Evidência para incluir Claude na shortlist

FaithEval, publicado no ICLR, avalia fidelidade a contextos não respondíveis, inconsistentes e contrafactuais. Claude 3.5 Sonnet obteve desempenho robusto tanto em contextos originais quanto em contextos contrafactuais, inconsistentes e não respondíveis. Isso justifica Claude Sonnet como alternativa proprietária relevante quando a fidelidade exige seguir o contexto mesmo diante de conflito com conhecimento paramétrico. [Ming et al. (2025)](https://proceedings.iclr.cc/paper_files/paper/2025/hash/48404cd9ce03946c6b7177691f3267a1-Abstract-Conference.html)

FaithEval avalia a geração de respostas, não a concordância de Claude como juiz com rótulos humanos; seus resultados são de versões anteriores, em inglês, e não podem ser transferidos automaticamente para uma versão atual do endpoint. Portanto, Claude permanece alternativa para piloto, não escolha confirmada.

## Evidência para incluir Mistral Large na shortlist

O estudo Claimify comparou métodos de extração de afirmações com GPT-4o, Mistral Large e DeepSeek-V3. Com `mistral-large-2411`, Claimify alcançou 95,4% de afirmações implicadas pelo texto-fonte, 74,9% de cobertura elementar e 80,3% de descontextualização adequada. Esses resultados sustentam Mistral Large como candidato plausível para a etapa de extração, que é crítica para o protocolo estruturado. [Metropolitansky e Larson (2025)](https://aclanthology.org/2025.acl-long.348/)

Claimify não ranqueia Mistral Large como melhor modelo julgador em geral, não avalia fidelidade RAG corporativa em português e não compara Claude ou Gemini. Seu uso neste protocolo limita-se a justificar a inclusão de Mistral Large em um piloto de extração; ele não é a base para selecioná-lo como juiz principal.

## Alternativas avaliadas

| Alternativa | Decisão | Motivo |
| --- | --- | --- |
| Gemini 2.5 Flash | Modelo definido, sujeito às condições de execução | O estudo FACTS reporta Macro-F1 de 65,33 contra rótulos humanos em 320 casos; o piloto verificará a transferência para este corpus em português. [Cheng et al. (2025)](https://storage.googleapis.com/deepmind-media/FACTS/FACTS_benchmark_suite_paper.pdf) |
| Claude Sonnet | Alternativa de contingência | Tem evidência relevante de fidelidade a contexto sob conflito, mas não uma validação direta suficiente como juiz de fidelidade RAG em português. [Ming et al. (2025)](https://proceedings.iclr.cc/paper_files/paper/2025/hash/48404cd9ce03946c6b7177691f3267a1-Abstract-Conference.html) |
| Mistral Large | Alternativa de contingência, especialmente para extração | Claimify sustenta a qualidade da extração, mas não seleciona o modelo como juiz holístico. [Metropolitansky e Larson (2025)](https://aclanthology.org/2025.acl-long.348/) |
| `gpt-4o-mini` | Excluída do juiz principal | Relação com o classificador histórico, menor independência do gerador GPT e condição de depreciação no catálogo público. |
| GPT-4o | Não selecionado como principal | Há evidência publicada, porém indireta e limitada, em suporte RAG e fact-checking multilíngue; continua na família OpenAI e pode ser usado somente como análise de sensibilidade se autorizado. [Thakur et al. (2025)](https://arxiv.org/abs/2504.15205), [Singhal et al. (2024)](https://aclanthology.org/2024.nlp4pi-1.2/) |
| Prometheus 2 | Não selecionado neste ciclo | É um julgador aberto especializado e obteve a melhor correlação entre os julgadores abertos nos benchmarks avaliados no artigo, mas não há validação direta para RAG corporativo em português e sua implantação local ampliaria o escopo de três semanas. [Kim et al. (2024)](https://aclanthology.org/2024.emnlp-main.248/) |

## Critérios de aceitação no piloto

Gemini 2.5 Flash será executado nos casos pré-selecionados do conjunto de desenvolvimento, com prompts, schemas, parâmetros e três repetições idênticos. O piloto de aceitação considerará, nesta ordem:

1. validade do JSON e das citações literais de evidência;
2. repetibilidade das saídas e dos rótulos;
3. auditoria formativa da pesquisadora sobre atomicidade, cobertura e evidência em 20–30 casos estratificados;
4. taxa de `nao_avaliavel` e de recusa, desde que interpretadas junto aos casos;
5. viabilidade de autorização, proteção de dados, identificador fixo e custo.

A concordância com a referência operacional legada será análise secundária, e não critério único de seleção. Estudos amplos de LLM-as-a-Judge mostram que o desempenho muda conforme tarefa, dados e tipo de anotador; por isso nenhum benchmark externo substitui esse piloto local. [Bavaresco et al. (2025)](https://aclanthology.org/2025.acl-short.20/)

## Condições de congelamento

Antes do conjunto de teste, o piloto no conjunto `desenvolvimento.parquet` deverá confirmar:

1. autorização institucional e corporativa para o endpoint escolhido e dados anonimizados;
2. identificador de modelo/snapshot, região, data, parâmetros e suporte a saída estruturada nativa;
3. validade do JSON e das citações literais de evidência;
4. repetibilidade em três execuções de uma amostra estratificada predefinida;
5. auditoria formativa e limitada da pesquisadora em 20–30 respostas para verificar atomicidade, cobertura e não invenção de evidência. Essa auditoria controla a qualidade do piloto; não constitui novo padrão-ouro nem validação humana independente.

Se Gemini não for autorizável ou não cumprir os critérios do piloto, a decisão será reaberta para Claude Sonnet ou Mistral Large, conforme a disponibilidade. O experimento não migrará automaticamente para `gpt-4o-mini`. O conjunto de teste permanecerá intocado até esse congelamento.

## Ameaça à validade remanescente

Usar um fornecedor diferente reduz, mas não elimina, vieses de modelo, sobreposição de dados de treinamento ou efeitos de prompt. Os resultados devem ser interpretados como comparação entre protocolos sob um juiz específico, não como verdade absoluta ou validação humana definitiva.
