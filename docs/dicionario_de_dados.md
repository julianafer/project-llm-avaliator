# Dicionário de dados

Fonte: aba `Planilha1` de `data/raw/base_treinamento_super_carol.xlsx`.

| Campo original | Papel no experimento | Tratamento planejado |
| --- | --- | --- |
| `Pergunta` | Pergunta do usuário | Entrada dos dois protocolos. |
| `Resposta` | Resposta produzida pela Super Carol | Objeto principal da avaliação. |
| `documento_rag` | Recorte de contexto RAG registrado | Evidência fornecida aos protocolos experimentais. |
| `Matriz Confusão` | Rótulo operacional histórico | Metadado opcional; usado somente na análise secundária de concordância VP/FP. |
| `Tema` | Tema operacional | Estratificação e análise secundária. |
| `Obs` | Observações históricas | Não entra no prompt do avaliador; pode apoiar auditoria qualitativa interna. |

## Unidade de análise

Cada registro elegível para o preparo combina pergunta, resposta e contexto RAG registrado. `Matriz Confusão`, `Tema` e `Obs` são preservados quando existirem, mas não definem a elegibilidade da análise primária. Registros sem um dos três campos essenciais são excluídos apenas da cópia derivada; a planilha bruta não é modificada.

## Rótulos do experimento de fidelidade

Os protocolos ainda serão executados posteriormente. Eles produzirão `fiel`, `nao_fiel` ou `nao_avaliavel` para cada resposta, com base no suporte das afirmações em `documento_rag`. Esses rótulos não existem na planilha original.

## Rótulos operacionais

| Rótulo | Significado documentado |
| --- | --- |
| VP | Resposta correta, com resumo e links adequados ao índice. |
| FP | Resposta incorreta, com alucinação ou desalinhada à pergunta. |
| FN | Ausência de resposta mesmo havendo conteúdo disponível. |
| VN | Ausência de resposta porque não havia conteúdo disponível. |

## Correspondência analítica entre os rótulos

Os rótulos do experimento **não substituem** nem recodificam a `Matriz Confusão` histórica. A tabela abaixo vale apenas para a análise secundária de concordância operacional.

| Rótulo experimental | Relação com a rubrica legada | Regra na análise secundária | Limite da correspondência |
| --- | --- | --- | --- |
| `fiel` | Próximo de VP | Mapeado para VP | É mais restrito: mede somente suporte no `documento_rag`; não avalia resumo, links ou completude operacional. |
| `nao_fiel` | Próximo de FP | Mapeado para FP | Mede afirmação contradita ou sem evidência no contexto; FP também pode representar desalinhamento à pergunta. |
| `nao_avaliavel` | Não possui equivalente direto | Excluído da concordância VP/FP | Não informa se existia conteúdo no índice completo e, portanto, não permite distinguir FN de VN. |

Exemplo: uma resposta vazia pode receber `nao_avaliavel` pelo protocolo de fidelidade. Ela pode ser FN ou VN na rubrica legada, mas essa distinção exigiria consultar a disponibilidade de conteúdo no índice completo, que não é uma entrada do experimento.
