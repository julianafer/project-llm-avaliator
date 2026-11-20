# Decisão de seleção do modelo julgador v0.1

## Estado confirmado do agente avaliado

Uma captura de tela fornecida pela pesquisadora em 20 de novembro de 2026 registra que a Super Carol está configurada com **GPT Chat Latest (Oct 2026)** e foi migrada de GPT-4.1. Esse é o modelo gerador das respostas avaliadas neste estudo.

O nome exibido é um alias da interface do agente, e não um identificador de API nem um snapshot imutável. Portanto, não permite inferir a versão técnica exata usada internamente nem deve ser reutilizado como identificação do juiz experimental. A documentação da OpenAI diferencia modelos usados no ChatGPT de modelos recomendados para API e recomenda fixar snapshots de API para preservar comportamento reprodutível. [Catálogo de modelos da OpenAI](https://developers.openai.com/api/docs/models/all), [guia de geração de texto](https://developers.openai.com/api/docs/guides/text).

## Decisão

`gpt-4o-mini` está **excluído como juiz principal** do experimento.

O candidato primário é **Mistral Large**, desde que a empresa e a instituição autorizem formalmente o endpoint e o tratamento de dados anonimizados. A versão exata disponibilizada deverá ser registrada como identificador imutável no manifesto; a evidência publicada usada nesta decisão avaliou `mistral-large-2411`, mas uma versão posterior não deve ser considerada equivalente sem novo piloto.

O mesmo snapshot autorizado de Mistral Large deverá executar os três papéis: julgamento holístico, extração de afirmações e verificação de afirmações. A separação mecânica de sentenças, se necessária, será determinística e local. Assim, a variável principal continua sendo o protocolo de avaliação, e não a capacidade de modelos diferentes.

## Justificativa para não usar gpt-4o-mini

1. O modelo não é independente do ecossistema que gerou a resposta avaliada: a Super Carol usa um modelo GPT, ainda que o alias atual não revele o snapshot técnico. Isso não prova viés entre modelos GPT distintos, mas reduz a independência desejável do avaliador.
2. `gpt-4o-mini` aparece explicitamente em scripts históricos que classificaram matriz e temas da Super Carol. Usá-lo novamente criaria risco adicional de circularidade ao comparar os resultados com a referência operacional legada.
3. Estudos mostram que LLMs podem favorecer textos reconhecidos como próprios e que métricas generativas podem inflar avaliações de saídas de sua própria família. Os estudos não provam esse efeito para cada par de versões GPT, mas justificam evitar essa aproximação quando há alternativa autorizável. [Panickssery, Bowman e Feng (2024)](https://proceedings.neurips.cc/paper_files/paper/2024/file/7f1f0218e45f5414c79c0679633e47bc-Paper-Conference.pdf), [Liu, Moosavi e Lin (2024)](https://aclanthology.org/2024.findings-acl.753/).
4. A documentação pública atual lista GPT-4o mini como modelo depreciado. A disponibilidade no ambiente Azure corporativo deve ser confirmada separadamente, mas não será motivo para adotá-lo em um experimento novo. [Catálogo de modelos da OpenAI](https://developers.openai.com/api/docs/models/all)

## Justificativa para o candidato Mistral Large

O estudo Claimify comparou métodos de extração de afirmações com GPT-4o, Mistral Large e DeepSeek-V3. Com `mistral-large-2411`, Claimify alcançou 95,4% de afirmações implicadas pelo texto-fonte, 74,9% de cobertura elementar e 80,3% de descontextualização adequada. Esses resultados sustentam Mistral Large como candidato plausível para a etapa de extração, que é crítica para o protocolo estruturado. [Metropolitansky e Larson (2025)](https://aclanthology.org/2025.acl-long.348/)

Esse resultado não demonstra superioridade de Mistral Large para fidelidade RAG corporativa em português nem para julgamento holístico. Por isso, a seleção é condicionada a um piloto no conjunto de desenvolvimento; ela não será apresentada como prova de que Mistral Large é universalmente superior a modelos GPT.

## Alternativas avaliadas

| Alternativa | Decisão | Motivo |
| --- | --- | --- |
| `gpt-4o-mini` | Excluída do juiz principal | Relação com o classificador histórico, menor independência do gerador GPT e condição de depreciação no catálogo público. |
| GPT-4o | Não selecionado como principal | Há evidência publicada, porém indireta e limitada, em suporte RAG e fact-checking multilíngue; continua na família OpenAI e pode ser usado somente como análise de sensibilidade se autorizado. [Thakur et al. (2025)](https://arxiv.org/abs/2504.15205), [Singhal et al. (2024)](https://aclanthology.org/2024.nlp4pi-1.2/) |
| Prometheus 2 | Não selecionado neste ciclo | É um julgador aberto especializado e obteve a melhor correlação entre os julgadores abertos nos benchmarks avaliados no artigo, mas não há validação direta para RAG corporativo em português e sua implantação local ampliaria o escopo de três semanas. [Kim et al. (2024)](https://aclanthology.org/2024.emnlp-main.248/) |

## Condições de congelamento

Antes do conjunto de teste, o piloto no conjunto `desenvolvimento.parquet` deverá confirmar:

1. autorização institucional e corporativa para o endpoint escolhido e dados anonimizados;
2. identificador de modelo/snapshot, região, data, parâmetros e suporte a saída estruturada nativa;
3. validade do JSON e das citações literais de evidência;
4. repetibilidade em três execuções de uma amostra estratificada predefinida;
5. auditoria formativa e limitada da pesquisadora em 20–30 respostas para verificar atomicidade, cobertura e não invenção de evidência. Essa auditoria controla a qualidade do piloto; não constitui novo padrão-ouro nem validação humana independente.

Se Mistral Large não for autorizável, o experimento não migrará automaticamente para `gpt-4o-mini`. Será necessária uma decisão documentada sobre outro modelo estável e autorizado, seguida do mesmo piloto. O conjunto de teste permanecerá intocado até esse congelamento.

## Ameaça à validade remanescente

Usar um fornecedor diferente reduz, mas não elimina, vieses de modelo, sobreposição de dados de treinamento ou efeitos de prompt. Os resultados devem ser interpretados como comparação entre protocolos sob um juiz específico, não como verdade absoluta ou validação humana definitiva.
