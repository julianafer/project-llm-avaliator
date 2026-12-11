# Resumo final da execução

## Cobertura da avaliação
- Casos recebidos no arquivo: 100.
- Casos enviados aos dois julgamentos de fidelidade: 74.
- Casos não verificáveis segundo a triagem: 26.
- Casos sem resultado de triagem: 0.
- Casos elegíveis sem resultado final válido: 0.

## Casos em revisão técnica
- Nenhum caso exigiu revisão técnica de evidência.

## Comparação com a referência operacional legada
- Casos comparáveis: 69.
- Regra analítica: VP é comparado a fiel; FP é comparado a nao_fiel.
- FN e VN ficam fora dessa comparação, pois dependem do índice completo.

### Método atômico
- Concordância: 38/69 (55.07%).
- Macro-F1 contra a referência legada: 0.4999.
- Kappa de Cohen: 0.1641.

### Método holístico
- Concordância: 52/69 (75.36%).
- Macro-F1 contra a referência legada: 0.6615.
- Kappa de Cohen: 0.3642.

## Consistência entre os protocolos
- Casos com resultado nos dois métodos: 74.
- Casos com o mesmo resultado: 59.

## Interpretação metodológica
- Os indicadores representam concordância com a referência operacional legada; não representam acurácia absoluta de fidelidade ao RAG.
- Casos em revisão técnica são mantidos rastreáveis, mas excluídos dos indicadores até inspeção manual.
- Divergências podem decorrer de a matriz histórica avaliar também qualidade geral, aderência à pergunta, links e conteúdo do índice completo.

## Exemplos para inspeção
- Caso super-carol-17: status = comparavel; atômico = nao_fiel; holístico = nao_fiel. 
  - Resposta: \"A cobrança que você está recebendo pode estar relacionada a algum plano ou serviço adicional que foi contratado junto com a Tag. É importante verificar se há algum plano associado à sua conta que possa estar gerando essa mensalidade.\r
\r
Se precisar de mais informações sobre sua conta ou serviços, re...\"
- Caso super-carol-318: status = comparavel; atômico = nao_fiel; holístico = fiel. 
  - Resposta: \"Para abastecer com a tag Sem Parar, você não precisa necessariamente de um cartão de crédito, pois o sistema pode estar vinculado a outras formas de pagamento, como débito em conta ou pré-pago. No entanto, se você optar pela modalidade pré-paga, é necessário ter um cartão de crédito para configurar ...\"
- Caso super-carol-1026: status = comparavel; atômico = nao_fiel; holístico = nao_fiel. 
  - Resposta: \"Para saber o que contempla o seu plano, você pode acessar o Minha Conta pelo link: https://minhaconta.semparar.com.br/index.html#/login. Lá, você encontrará informações detalhadas sobre os benefícios e serviços inclusos no seu plano. ?? 

Se precisar de mais alguma informação específica, é só pergun...\"

## Limitação desta execução
- Resultados devem ser interpretados como exploratórios enquanto não houver uma referência humana específica de fidelidade ao contexto RAG.