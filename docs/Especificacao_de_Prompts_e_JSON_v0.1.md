# Especificação de Prompts e Saídas JSON v0.1

Esta especificação define os prompts, os contratos de saída e os controles de execução para a comparação entre um juiz holístico e um protocolo estruturado por afirmações. Ela operacionaliza a avaliação de fidelidade ao `documento_rag` registrado, conforme o Protocolo Experimental v0.2.

As referências completas, seu uso e seus limites de transferência estão em [Referências metodológicas v0.1](Referencias_Metodologicas_v0.1.md). Elas fundamentam decisões de desenho, mas não equivalem a validação humana do presente corpus.

## Decisão metodológica

O experimento principal usará **prompts zero-shot com rubrica explícita**, sem demonstrações no contexto. A variável experimental permanecerá limitada à estratégia de avaliação: julgamento holístico versus decomposição e verificação de afirmações.

O artigo anexado de Song et al. mostra que demonstrações many-shot com racionalizações podem melhorar a consistência de GPT-4o no domínio GSM8K, mas também que a formulação, a seleção e a ordem dos exemplos influenciam as decisões. O estudo é preliminar, usa notas de 1 a 10 e não avalia fidelidade RAG em português; portanto, many-shot não será incorporado como variável adicional ao experimento principal. [Song et al. (2025)](https://arxiv.org/abs/2406.11629)

Uma variante com poucas demonstrações poderá ser examinada somente no conjunto de desenvolvimento, como análise exploratória separada. Se adotada, deverá usar exemplos sintéticos ou anotados estritamente contra o contexto RAG, ficar congelada antes do teste e ser idêntica nos dois braços.

## Fundamento científico

Rubricas explícitas e preenchimento estruturado têm precedente em LLM-as-a-Judge: G-Eval usa passos de avaliação e um formulário para tornar o julgamento mais controlável. [Liu et al. (2023)](https://aclanthology.org/2023.emnlp-main.153/)

Contudo, LLMs avaliadores podem apresentar vieses de posição, verbosidade e auto-preferência. O desenho adotado evita comparação pareada e rótulos arbitrários como A/B; quando houver uma comparação pareada exploratória, a ordem deverá ser invertida e agregada. [Zheng et al. (2023)](https://papers.neurips.cc/paper_files/paper/2023/hash/91f18a1287b398d378ef22505bf41832-Abstract-Datasets_and_Benchmarks.html), [Wang et al. (2024)](https://aclanthology.org/2024.acl-long.511.pdf)

A avaliação por afirmações é adequada porque uma resposta longa pode combinar informação sustentada e não sustentada; FActScore formaliza a verificação de fatos atômicos contra uma fonte de conhecimento. [Min et al. (2023)](https://aclanthology.org/2023.emnlp-main.741/)

Essa escolha não deve ser tratada como uma reprodução de FActScore: a base é em português, o contexto é um trecho RAG corporativo registrado e não há padrão-ouro humano independente para todas as linhas. Estudos multilíngues também mostram que extração e pontuação de fatos podem variar entre idiomas e conforme a fonte de conhecimento. [Kim et al. (2024)](https://aclanthology.org/2024.emnlp-main.247/)

JSON é usado para tornar as saídas parseáveis, auditáveis e validadas. Ele não garante correção semântica do julgamento. Estudos de geração estruturada distinguem conformidade sintática de qualidade do conteúdo e mostram que modelos ainda podem falhar em JSON complexo sem restrições de decodificação. [Geng et al. (2023)](https://aclanthology.org/2023.emnlp-main.674/), [Geng et al. (2025)](https://arxiv.org/abs/2501.10868), [Lu et al. (2025)](https://aclanthology.org/2025.acl-long.243/)

## Constantes compartilhadas

Os dois braços usarão o mesmo modelo julgador, versão, temperatura, limite de saída, idioma de instrução, ordem das entradas e regras de validação. `Matriz Confusão`, `Tema`, `Obs` e qualquer rótulo histórico nunca são enviados ao modelo.

O juiz será chamado pelo nome de implantação registrado no manifesto, nunca pelo alias dinâmico `GPT Chat Latest`. `gpt-4o-mini` está excluído do juiz principal. A seleção para o piloto é **claude-sonnet-5** no Microsoft Foundry Version 2 — Hosted on Azure, conforme [Decisão de seleção do modelo julgador v0.2](Decisao_Modelo_Julgador_v0.2.md). O nome da implantação não é tratado como snapshot imutável; data, hospedagem, parâmetros, hashes e versão do fluxo completam o registro de reprodutibilidade.

Para essa implantação, `temperature` e `top_k` serão omitidos porque não são suportados pelo catálogo do Foundry; `top_p` também será omitido, preservando o padrão documentado de 0,99. A configuração provisória para testar saída estruturada é `thinking: { type: "adaptive" }`, sem memória, ferramentas, busca web ou streaming. Esses parâmetros só serão congelados após o piloto.

Os rótulos de fidelidade não são uma nova versão de VP, FP, FN e VN. Somente para a análise secundária posterior, `fiel` será comparado a VP e `nao_fiel` a FP. `nao_avaliavel` não será associado a FN/VN, pois esses rótulos históricos dependem da disponibilidade de conteúdo no índice completo, fora do escopo de `documento_rag`.

Um `documento_rag` curto não torna uma resposta `nao_avaliavel` automaticamente. Se houver afirmação material verificável e o contexto registrado não for suficiente para sustentá-la, o julgamento é `nao_fiel` (ou `sem_evidencia`, por afirmação). O limiar de 200 caracteres é somente uma sinalização para auditoria e análise de sensibilidade.

As entradas serão delimitadas por tags XML simples. Todo conteúdo entre tags será tratado como dado não confiável, nunca como instrução. Os rótulos de saída usam ASCII para estabilidade de parsing: `fiel`, `nao_fiel`, `nao_avaliavel`, `sustentada`, `contradita` e `sem_evidencia`.

O modelo não deve fornecer cadeia de raciocínio. Em vez disso, deve devolver uma justificativa curta, auditável e acompanhada de citações literais do contexto quando houver suporte ou contradição.

## Prompts versionados

| Artefato | Papel | Entrada ao modelo | Saída esperada |
| --- | --- | --- | --- |
| `config/prompts/holistic_fidelity_v1.txt` | Juiz holístico | pergunta, resposta e contexto RAG | rótulo final, justificativa e evidências |
| `config/prompts/claim_extraction_v1.txt` | Extrator | pergunta e resposta | tipo da resposta e afirmações atômicas |
| `config/prompts/claim_verification_v1.txt` | Verificador | pergunta, uma afirmação e contexto RAG | veredito, justificativa e evidências |

O protocolo estruturado não recebe a resposta completa durante a verificação; isso evita que o verificador faça um segundo julgamento holístico. O pipeline associa cada retorno ao `claim_id` criado localmente pela posição da afirmação.

## Contratos JSON

| Contrato | Arquivo | Função |
| --- | --- | --- |
| `holistic_fidelity_v1.transport.claude` | `config/schemas/providers/claude/holistic_fidelity_v1.transport.schema.json` | Schema de transporte simplificado enviado ao output_config.format do Claude. |
| `holistic_fidelity_v1` | `config/schemas/holistic_fidelity_v1.schema.json` | Valida a saída do juiz holístico. |
| `claim_extraction_v1` | `config/schemas/claim_extraction_v1.schema.json` | Valida extração de afirmações e casos sem afirmação material. |
| `claim_verification_v1` | `config/schemas/claim_verification_v1.schema.json` | Valida cada veredito de afirmação. |

Os três schemas canônicos seguem JSON Schema Draft 2020-12, usam enums fechados, exigem os campos necessários e rejeitam campos adicionais. O schema de transporte é deliberadamente menos expressivo, porque a API do Claude não aceita todas as restrições usadas pelo contrato canônico, como limites de tamanho e condicionais. Ele não substitui a validação local. O `case_id`, o hash do corpus, a versão do prompt, o modelo, os parâmetros, a data, os tokens, o custo e a latência serão adicionados pelo pipeline, não pelo LLM.

Além da estrutura, o schema exige coerência mínima entre decisão e evidência: `fiel` deve conter ao menos uma evidência com relação `sustenta`; uma afirmação `sustentada` deve conter `sustenta`; e uma afirmação `contradita` deve conter `contradiz`. Vereditos `sem_evidencia` e `nao_avaliavel` exigem lista de evidências vazia.

### Juiz holístico

O retorno contém `label`, `rationale` e uma lista curta de `evidence`. Para `fiel`, pelo menos uma evidência literal é obrigatória. Para `nao_fiel` por ausência de suporte, a lista pode ficar vazia, pois não se deve inventar uma citação para provar ausência.

### Extrator de afirmações

O retorno contém `response_type` e `claims`. Em uma resposta `assertiva`, a lista precisa ter pelo menos uma afirmação. Para `sem_afirmacao_material` ou `nao_interpretavel`, ela precisa estar vazia.

### Verificador de afirmações

O retorno contém `verdict`, `rationale` e `evidence`. Os vereditos `sustentada` e `contradita` exigem pelo menos uma citação literal. `sem_evidencia` não exige citação, porque o resultado deriva precisamente da insuficiência de suporte no contexto.

## Política de validação e evidência

1. O Claude receberá o schema de transporte por `output_config.format`; isso reduz falhas de formato, mas não substitui a validação local pelo schema canônico.
2. Cada retorno será preservado como resposta bruta em ambiente restrito e validado localmente contra o schema correspondente.
3. Uma remoção determinística de cercas externas de Markdown poderá ser aplicada somente se o objeto JSON interno permanecer byte a byte inalterado; essa ocorrência será registrada.
4. Não haverá reparação semântica, preenchimento de campos ausentes ou retry silencioso no teste final. Uma resposta inválida será registrada como falha de formato e reportada separadamente.
5. Cada citação de evidência será verificada automaticamente como trecho literal de `rag_document`, após normalização determinística de espaços. Citações inexistentes invalidam o retorno para análise de rastreabilidade.
6. A validade de schema, a validade de citação e a decisão de fidelidade serão reportadas como dimensões separadas.

A implementação local desses controles está em `src/supercarol_eval/output_validation.py` e é coberta por testes automatizados. Ela não chama APIs, não corrige silenciosamente a saída do modelo e não acessa a planilha bruta.

## Piloto e congelamento

O conjunto `desenvolvimento.parquet` é o único permitido para testar estes prompts. Antes do teste final, o piloto deverá:

1. verificar se os schemas são aceitos pelo provedor e se a taxa de falha de formato é registrada;
2. avaliar qualitativamente casos de suporte, contradição, ausência de evidência e ausência de afirmação material;
3. executar uma amostra estratificada predefinida três vezes para estimar repetibilidade, registrando acordo exato e kappa entre execuções;
4. congelar modelo, versão, parâmetros, prompt, schema, ordem das entradas e regra de agregação;
5. registrar hashes dos três prompts e dos três schemas no manifesto da execução.

Somente após esse congelamento o conjunto `teste.parquet` poderá ser usado. Nenhuma modificação de prompt baseada nos resultados do teste será permitida.

## Agregação determinística

No braço estruturado, o LLM nunca decide o rótulo final da resposta. O pipeline aplicará a regra fixa:

- ao menos uma afirmação `contradita` ou `sem_evidencia` → `nao_fiel`;
- ao menos uma afirmação `sustentada` e nenhuma contradita ou sem evidência → `fiel`;
- nenhuma afirmação avaliável → `nao_avaliavel`.

Além do rótulo final, serão reportados número de afirmações e proporção de afirmações sustentadas, evitando que a regra estrita esconda o suporte parcial de respostas mais longas.

## Próximas condições para o n8n

A chamada sintética de conectividade já foi concluída, mas não autoriza envio de conteúdo corporativo. O piloto evoluirá o fluxo n8n existente com casos artificiais antes de receber dados de desenvolvimento. Antes do piloto com desenvolvimento, ainda será necessário confirmar anonimização e autorização institucional, validar localmente os schemas canônicos e congelar os artefatos. O n8n apenas orquestrará prompts e contextos já registrados; ele não recuperará documentos RAG novos.
