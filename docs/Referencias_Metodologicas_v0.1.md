# Referências metodológicas v0.1

Este documento registra as fontes que fundamentam a especificação de prompts e saídas estruturadas do experimento. Elas orientam decisões de desenho; não transformam a referência operacional legada em padrão-ouro nem provam, por si só, que um julgamento do LLM é correto.

## Como as evidências foram usadas

| Fonte | Contribuição para este projeto | Limite de transferência |
| --- | --- | --- |
| Song et al. (2025) | Mostra sensibilidade do LLM avaliador à redação e ordem do prompt, além de resultados de many-shot. Fundamenta o congelamento de prompts e a opção de não adicionar many-shot ao experimento principal. | O estudo avalia GSM8K, em inglês e com notas; não é validação de fidelidade RAG corporativa em português. |
| Liu et al. (2023) — G-Eval | Dá precedente para rubrica explícita e preenchimento estruturado em LLM-as-a-Judge. | Avalia qualidade de geração, não fidelidade a um trecho RAG registrado. |
| Min et al. (2023) — FActScore | Fundamenta decompor respostas longas em afirmações atômicas, pois elas podem misturar conteúdo sustentado e não sustentado. | A tarefa, fonte de conhecimento e idioma diferem deste experimento. Não estamos reproduzindo FActScore. |
| Kim et al. (2024) | Adverte que extração e pontuação de fatos variam entre idiomas e dependem da fonte de conhecimento. Fundamenta relatar o idioma português e testar repetibilidade no desenvolvimento. | Não avalia esta base nem este modelo julgador específico. |
| Geng et al. (2023) e Geng et al. (2025) | Justificam saída estruturada/decodificação restrita e a separação entre conformidade estrutural e qualidade do conteúdo. | JSON válido não é evidência de julgamento semanticamente correto. |
| Wang et al. (2024) | Documenta viés de posição em comparação pareada. Fundamenta não usar A/B como saída principal e inverter posições se esse desenho vier a ser explorado. | O experimento principal deste projeto não é uma comparação pareada. |
| Panickssery et al. (2024) e Liu et al. (2024) | Documentam autopreferência e inflação de avaliações quando o gerador e o avaliador são relacionados. Fundamentam excluir `gpt-4o-mini`, usado historicamente no classificador, do juiz principal. | Os estudos não demonstram automaticamente o efeito entre qualquer par de versões GPT neste corpus. |
| Metropolitansky e Larson (2025) | Para Claimify com `mistral-large-2411`, reporta 95,4% de afirmações implicadas pelo texto-fonte, 74,9% de cobertura elementar e 80,3% de descontextualização adequada na extração de afirmações. | Não compara Claude/Gemini, não avalia julgamento holístico de fidelidade RAG nem português corporativo; portanto, não permite ranquear modelos para este experimento. |
| Cheng et al. (2025) — FACTS Leaderboard | Em 320 casos privados com rótulos humanos, `gemini-2.5-flash` com o prompt v2 obteve Macro-F1 de 65,33, F1 de 84,51 para respostas consideradas fundamentadas, F1 de 46,15 para não fundamentadas, acurácia de 75,94, precisão de 85,71 e revocação de 83,33. A tarefa classifica holisticamente se a resposta inteira está fundamentada no pedido e no documento. | Relatório técnico de fornecedor, casos privados em inglês e julgamento holístico; não avalia extração de afirmações nem este corpus. |
| Ming et al. (2025) — FaithEval | Em 4,9 mil problemas com contextos não respondíveis, inconsistentes e contrafactuais, Claude 3.5 Sonnet ficou entre os modelos mais robustos, com posição alta tanto no contexto original quanto no contrafactual. | Avalia geração, não Claude como juiz; usa outro idioma, tarefa e versão de modelo. |
| Microsoft Foundry e Anthropic — documentação técnica | Documentam claude-sonnet-5 Version 2 hospedado no Azure, a API Messages e saída estruturada por JSON Schema. Fundamentam a viabilidade técnica do piloto e a separação entre schema de transporte e validação canônica local. | Documentação de fornecedor não é benchmark independente nem valida fidelidade, português brasileiro, citações ou repetibilidade neste corpus. |
| Sorodoc et al. (2025) — GaRAGe | Em benchmark RAG com passagens de grounding anotadas, Gemini 1.5 Flash obteve a maior factualidade e ficou entre os melhores resultados de factualidade ajustada à relevância entre os modelos comparados. | Mede desempenho do gerador, não qualidade de Gemini como juiz; o benchmark e o idioma diferem deste estudo. |
| Bavaresco et al. (2025) e Fu & Liu (2025) | Bavaresco et al. observam grande variação da concordância dos julgadores por tarefa e tipo de anotador; Fu & Liu encontram consistência multilíngue baixa, com Fleiss’ kappa médio próximo de 0,3 em 25 idiomas. | Não selecionam um juiz específico para fidelidade RAG corporativa em português. |
| Thakur et al. (2025) | Avalia GPT-4o contra humanos em suporte RAG e é usado para contextualizar, sem selecionar, a alternativa GPT-4o. | É preprint e utiliza tópicos/documentos distintos desta pesquisa. |

## Referências

1. Song, M., Zheng, M., Luo, X., & Pan, Y. (2025). *Can Many-Shot In-Context Learning Help LLMs as Evaluators? A Preliminary Empirical Study* (arXiv:2406.11629v6). [arXiv](https://arxiv.org/abs/2406.11629).  
   Uso: artigo anexado pela pesquisadora. É a principal referência para congelar formulação, ordem e exemplos do prompt. A versão anexada apresenta resultados many-shot, mas eles serão tratados somente como hipótese exploratória no desenvolvimento.

2. Liu, Y., Iter, D., Xu, Y., Wang, S., Xu, R., & Zhu, C. (2023). *G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment*. In *Proceedings of EMNLP 2023* (pp. 2511–2522). ACL. https://doi.org/10.18653/v1/2023.emnlp-main.153. [Texto e metadados oficiais](https://aclanthology.org/2023.emnlp-main.153/).

3. Min, S., Krishna, K., Lyu, X., Lewis, M., Yih, W.-t., Koh, P., Iyyer, M., Zettlemoyer, L., & Hajishirzi, H. (2023). *FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation*. In *Proceedings of EMNLP 2023* (pp. 12076–12100). ACL. https://doi.org/10.18653/v1/2023.emnlp-main.741. [Texto e metadados oficiais](https://aclanthology.org/2023.emnlp-main.741/).

4. Kim, V. T., Krumdick, M., Reddy, V., Dernoncourt, F., & Lai, V. D. (2024). *An Analysis of Multilingual FActScore*. In *Proceedings of EMNLP 2024* (pp. 4309–4333). ACL. https://doi.org/10.18653/v1/2024.emnlp-main.247. [Texto e metadados oficiais](https://aclanthology.org/2024.emnlp-main.247/).

5. Geng, S., Josifoski, M., Peyrard, M., & West, R. (2023). *Grammar-Constrained Decoding for Structured NLP Tasks without Finetuning*. In *Proceedings of EMNLP 2023* (pp. 10932–10952). ACL. https://doi.org/10.18653/v1/2023.emnlp-main.674. [Texto e metadados oficiais](https://aclanthology.org/2023.emnlp-main.674/).

6. Geng, S., Cooper, H., Moskal, M., Jenkins, S., Berman, J., Ranchin, N., West, R., Horvitz, E., & Nori, H. (2025). *JSONSchemaBench: A Rigorous Benchmark of Structured Outputs for Language Models* (arXiv:2501.10868). [arXiv](https://arxiv.org/abs/2501.10868).  
   Nota: é um preprint; será citado como tal, não como evidência revisada por pares.

7. Wang, P., Li, L., Chen, L., Cai, Z., Zhu, D., Lin, B., Cao, Y., Kong, L., Liu, Q., Liu, T., & Sui, Z. (2024). *Large Language Models are not Fair Evaluators*. In *Proceedings of ACL 2024* (pp. 9440–9450). ACL. https://doi.org/10.18653/v1/2024.acl-long.511. [Texto e metadados oficiais](https://aclanthology.org/2024.acl-long.511/).

8. Panickssery, A., Bowman, S. R., & Feng, S. (2024). *LLM Evaluators Recognize and Favor Their Own Generations*. In *Advances in Neural Information Processing Systems 37*. [Texto oficial](https://proceedings.neurips.cc/paper_files/paper/2024/file/7f1f0218e45f5414c79c0679633e47bc-Paper-Conference.pdf).

9. Liu, Y., Moosavi, N., & Lin, C. (2024). *LLMs as Narcissistic Evaluators: When Ego Inflates Evaluation Scores*. In *Findings of ACL 2024* (pp. 12688–12701). ACL. https://doi.org/10.18653/v1/2024.findings-acl.753. [Texto e metadados oficiais](https://aclanthology.org/2024.findings-acl.753/).

10. Metropolitansky, D., & Larson, J. (2025). *Towards Effective Extraction and Evaluation of Factual Claims*. In *Proceedings of ACL 2025* (pp. 6996–7045). ACL. https://doi.org/10.18653/v1/2025.acl-long.348. [Texto e metadados oficiais](https://aclanthology.org/2025.acl-long.348/).

11. Thakur, N., Pradeep, R., Upadhyay, S., Campos, D., Craswell, N., & Lin, J. (2025). *Support Evaluation for the TREC 2024 RAG Track: Comparing Human versus LLM Judges* (arXiv:2504.15205). [arXiv](https://arxiv.org/abs/2504.15205).  
    Nota: preprint; usado como evidência complementar sobre GPT-4o em suporte RAG, não como validação do presente corpus.

12. Kim, S., Suk, J., Longpre, S., Lin, B. Y., Shin, J., Welleck, S., Neubig, G., Lee, M., Lee, K., & Seo, M. (2024). *Prometheus 2: An Open Source Language Model Specialized in Evaluating Other Language Models*. In *Proceedings of EMNLP 2024* (pp. 4334–4353). ACL. https://doi.org/10.18653/v1/2024.emnlp-main.248. [Texto e metadados oficiais](https://aclanthology.org/2024.emnlp-main.248/).

13. Cheng, A., Jacovi, A., Globerson, A., et al. (2025). *The FACTS Leaderboard: A Comprehensive Benchmark for Large Language Model Factuality*. Relatório técnico, Google Research e Google DeepMind. [Texto oficial](https://storage.googleapis.com/deepmind-media/FACTS/FACTS_benchmark_suite_paper.pdf).  
    Resultados reportados: a tabela de validação de julgadores compara `gemini-2.5-flash`, `gemini-2.5-pro`, GPT-5, GPT-4o e Claude 3.5 Sonnet contra rótulos humanos em 320 casos de grounding. Para `gemini-2.5-flash` com prompt v2, são reportados Macro-F1 de 65,33, F1 positivo de 84,51, F1 negativo de 46,15, acurácia de 75,94, precisão de 85,71 e revocação de 83,33. O artigo não avalia o corpus da Super Carol, português corporativo ou extração de afirmações.

14. Ming, Y., Purushwalkam, S., Pandit, S., Ke, Z., Nguyen, X.-P., Xiong, C., & Joty, S. (2025). *FaithEval: Can Your Language Model Stay Faithful to Context, Even If “The Moon is Made of Marshmallows”*. In *International Conference on Learning Representations (ICLR) 2025*. [Texto e metadados oficiais](https://proceedings.iclr.cc/paper_files/paper/2025/hash/48404cd9ce03946c6b7177691f3267a1-Abstract-Conference.html).

15. Sorodoc, I. T., Ribeiro, L. F. R., Blloshmi, R., Davis, C., & de Gispert, A. (2025). *GaRAGe: A Benchmark with Grounding Annotations for RAG Evaluation*. In *Findings of ACL 2025* (pp. 17030–17049). ACL. https://doi.org/10.18653/v1/2025.findings-acl.875. [Texto e metadados oficiais](https://aclanthology.org/2025.findings-acl.875/).

16. Bavaresco, A., Bernardi, R., Bertolazzi, L., et al. (2025). *LLMs instead of Human Judges? A Large Scale Empirical Study across 20 NLP Evaluation Tasks*. In *Proceedings of ACL 2025* (pp. 238–255). ACL. https://doi.org/10.18653/v1/2025.acl-short.20. [Texto e metadados oficiais](https://aclanthology.org/2025.acl-short.20/).

17. Fu, X., & Liu, W. (2025). *How Reliable is Multilingual LLM-as-a-Judge?* In *Findings of EMNLP 2025* (pp. 11040–11053). ACL. https://doi.org/10.18653/v1/2025.findings-emnlp.587. [Texto e metadados oficiais](https://aclanthology.org/2025.findings-emnlp.587/).

18. Microsoft. (2026). *Claude models in Microsoft Foundry*. [Documentação oficial](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models).
    Uso: confirma a disponibilidade de claude-sonnet-5 Hosted on Azure, a API Messages, as opções de thinking e o suporte de saídas estruturadas. Não é evidência de desempenho como juiz.

19. Anthropic. (2026). *Structured outputs*. [Documentação oficial](https://platform.claude.com/docs/en/build-with-claude/structured-outputs).
    Uso: fundamenta o envio de schema por output_config.format e a validação local complementar quando o contrato canônico contém restrições não aceitas pela API.

## Declaração de escopo científico

O experimento não afirma validar uma métrica universal de factualidade, nem substituir revisão humana. Ele compara, **nesta base, com este contexto RAG registrado, em português e sob configurações congeladas**, dois protocolos de avaliação automática de fidelidade. As taxas de validade do JSON, validade das citações, repetibilidade e concordância com a referência operacional legada serão reportadas separadamente.
