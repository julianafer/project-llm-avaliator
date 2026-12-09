# Decisão de seleção do modelo julgador v0.2

> **Estado:** seleção operacional para o piloto, atualizada em 23 de novembro de 2026. O modelo selecionado é a implantação **claude-sonnet-5** no Microsoft Foundry, versão 2 — Hosted on Azure. Esta decisão não encerra a validação científica: a passagem ao conjunto de teste continua condicionada ao piloto no conjunto de desenvolvimento, à autorização para os dados anonimizados e ao congelamento dos artefatos experimentais.

## 1. Decisão e objeto selecionado

O juiz dos dois braços do experimento será, inicialmente, a implantação **claude-sonnet-5** disponibilizada no projeto corporativo Microsoft Foundry. A configuração observada é:

| Campo | Registro para o piloto |
| --- | --- |
| Provedor | Microsoft Foundry |
| Nome da implantação | claude-sonnet-5 |
| Versão de hospedagem | 2 — Hosted on Azure |
| Tipo de implantação | GlobalStandard |
| API | Anthropic Messages |
| Autenticação | chave de API armazenada como credencial do n8n; a chave não é registrada neste repositório |

O nome da implantação permite rotear a chamada, mas não prova a existência de um snapshot imutável. Cada execução deverá registrar, além desse nome, a data e hora, versão de hospedagem, tipo de implantação, parâmetros, hashes de prompt e schema, identificador de requisição devolvido pelo provedor e a versão do fluxo n8n. Nenhum segredo ou endpoint específico deve entrar no manifesto versionado.

## 2. Motivos da escolha

### Independência em relação ao agente avaliado

A Super Carol é apresentada na interface como usando GPT Chat Latest (Oct 2026). Embora esse alias não revele o snapshot técnico, escolher uma família Anthropic para o juiz reduz a proximidade de família com o gerador e com o classificador histórico que usou gpt-4o-mini. Isso é uma precaução contra autopreferência e inflação de avaliações entre modelos relacionados, não uma prova de neutralidade. [Panickssery, Bowman e Feng (2024)](https://proceedings.neurips.cc/paper_files/paper/2024/file/7f1f0218e45f5414c79c0679633e47bc-Paper-Conference.pdf), [Liu, Moosavi e Lin (2024)](https://aclanthology.org/2024.findings-acl.753/).

### Disponibilidade e adequação operacional

Gemini 2.5 Flash não está disponível entre os modelos autorizados no ambiente corporativo informado para este estudo. Em contraste, claude-sonnet-5 foi implantado com sucesso no Microsoft Foundry corporativo. A documentação atual do Foundry classifica a versão 2 hospedada no Azure como disponibilidade geral (GA), documenta a API Messages para chamadas por chave de API e informa aposentadoria prevista somente para 30 de junho de 2027. Isso torna a configuração identificável e viável para o prazo do estudo; não equivale a uma comparação universal de qualidade entre modelos. [Modelos Claude no Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models), [ciclo de vida dos modelos](https://learn.microsoft.com/en-us/azure/ai-foundry/concepts/model-lifecycle-retirement).

### Estrutura de saída e auditabilidade

O endpoint Messages do Claude suporta saída estruturada por JSON Schema por meio de output_config.format. A API, entretanto, aceita apenas um subconjunto de JSON Schema; por isso o experimento usará um schema de transporte compatível com o provedor e, separadamente, o schema canônico local mais rigoroso. A saída somente é aceita para análise quando passa pelas duas camadas. [Saídas estruturadas do Claude](https://platform.claude.com/docs/en/build-with-claude/structured-outputs), [uso de Claude no Foundry](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-claude).

## 3. Evidência científica e seus limites

FaithEval mostra que Claude 3.5 Sonnet manteve fidelidade contextual em cenários não respondíveis, inconsistentes e contrafactuais. A evidência é relevante para a preocupação central deste projeto — seguir o contexto fornecido mesmo quando ele é incompleto ou conflita com conhecimento externo —, mas avalia geração de respostas, não Claude como juiz contra rótulos humanos. Além disso, não avalia claude-sonnet-5, português brasileiro nem o corpus corporativo deste estudo. [Ming et al. (2025)](https://proceedings.iclr.cc/paper_files/paper/2025/hash/48404cd9ce03946c6b7177691f3267a1-Abstract-Conference.html).

O FACTS Leaderboard incluiu Claude 3.5 Sonnet na comparação de julgadores de grounding contra rótulos humanos; naquele recorte, o resultado reportado foi Macro-F1 de 53,15, inferior ao valor divulgado para Gemini 2.5 Flash. Esse resultado não é transferível para claude-sonnet-5 e não autoriza declarar superioridade do modelo selecionado. Ele reforça, ao contrário, a necessidade do piloto local e da apresentação transparente da mudança motivada por disponibilidade corporativa. [Cheng et al. (2025)](https://storage.googleapis.com/deepmind-media/FACTS/FACTS_benchmark_suite_paper.pdf).

O catálogo público atual do Foundry não lista português entre os idiomas explicitamente enumerados para claude-sonnet-5. Ausência nessa lista não demonstra incapacidade de processar português, mas impede tratar suporte ao português brasileiro como fato validado. O piloto deverá verificá-lo com casos sintéticos e, somente após autorização, no conjunto de desenvolvimento.

## 4. Validação técnica já concluída

Em 23 de novembro de 2026, foram observadas as seguintes evidências operacionais:

1. a implantação claude-sonnet-5 constava como **Succeeded** no Microsoft Foundry;
2. uma chamada sintética pelo n8n, sem conteúdo corporativo, retornou execução bem-sucedida e resposta do modelo;
3. a chamada usou o nome de implantação claude-sonnet-5 e a rota Anthropic Messages hospedada no Foundry.

Essa verificação confirma credencial, roteamento, autenticação e geração básica de texto. Ela **não** valida fidelidade contextual, desempenho em português, saída estruturada, schema, citações literais, repetibilidade, anonimização ou custo. O teste automático de credencial do n8n consultou a rota de descoberta de modelos e retornou 404; isso não invalidou a integração, pois a chamada real a Messages foi bem-sucedida. O fluxo experimental deverá usar a rota Messages explicitamente, não o resultado de descoberta de modelos como critério de aceitação.

## 5. Parâmetros e compatibilidade para o piloto

Para claude-sonnet-5, o catálogo do Foundry informa que os parâmetros temperature e top_k não são suportados e que top_p deve ser omitido ou permanecer em 0,99. O piloto, portanto, não enviará esses parâmetros. Para testar JSON Schema nativo, a configuração inicial será thinking com tipo adaptive, saída não streaming e output_config.format. O valor de max_tokens será provisório no piloto e congelado apenas depois de verificar ausência de truncamento.

O fluxo não usará memória, ferramentas, busca web, prompt caching nem um AI Agent. Eles adicionariam estado ou variáveis fora da comparação metodológica entre julgamento holístico e julgamento por afirmações.

## 6. Critérios de aceitação antes do teste

O modelo poderá ser congelado para o experimento somente se, no conjunto de desenvolvimento e com dados autorizados, todos os itens abaixo forem registrados:

1. retorno HTTP bem-sucedido para a rota Messages com schema de transporte;
2. JSON parseável, sem recorte por max_tokens e sem recusa;
3. aprovação no schema canônico local e verificação literal das citações;
4. comportamento adequado em casos de suporte, contradição, ausência de evidência e ausência de afirmação material;
5. três execuções da amostra estratificada planejada, com estabilidade de rótulos e registro das divergências;
6. confirmação de que n8n, Foundry e o armazenamento de resultados estão no escopo de autorização corporativa e institucional;
7. registro de limitações relativas ao português brasileiro, à ausência de snapshot explicitamente observável e à inexistência de padrão-ouro humano independente.

Até esse congelamento, claude-sonnet-5 é um juiz selecionado para **piloto**, não um juiz cientificamente validado para a população completa.

## 7. Alternativas e histórico

Esta versão substitui a decisão operacional de Gemini 2.5 Flash registrada em [Decisão de seleção do modelo julgador v0.1](Decisao_Modelo_Julgador_v0.1.md). A versão anterior é preservada como histórico: sua evidência externa continua relevante, mas sua execução não é possível no catálogo corporativo atualmente disponível.

gpt-4o-mini permanece excluído do juiz principal por sua relação com o classificador histórico e por reduzir a independência desejável em relação ao gerador GPT da Super Carol. Mistral Large e Claude Opus permanecem alternativas somente se o piloto de claude-sonnet-5 falhar em algum critério de aceitação; uma troca exigirá nova decisão documentada antes de tocar o conjunto de teste.
