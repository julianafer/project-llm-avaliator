# Proveniência dos dados

## Fonte principal

A fonte ativa do experimento é `base_treinamento_super_carol.xlsx`, aba `Planilha1`. Ela é utilizada como referência operacional legada, não como padrão-ouro humano independente.

## Processo histórico de classificação

Segundo esclarecimento escrito da responsável pelo processo de classificação em 17 de novembro de 2026, as interações da Super Carol são inicialmente classificadas por automação devido ao volume. Uma amostra aleatória é revisada manualmente, e somente casos validados pela revisora são incorporados à base de exemplos. A responsável confirmou que a base de treinamento usada neste estudo foi validada por ela.

A rubrica interna define VP, FP, FN e VN. A revisão considera o conteúdo do índice da solução e a coerência semântica geral da resposta. Em alguns casos, a revisora ajusta sentenças de ativação quando o índice não recupera o conteúdo esperado.

## Implicações metodológicas

- A referência tem validação humana por revisora única, mas não possui dupla anotação ou medida de concordância interavaliador.
- Não há metadados por registro que identifiquem a origem automática ou a etapa de revisão humana.
- O índice completo usado na revisão operacional pode ser mais amplo que `documento_rag`, que é o recorte disponibilizado ao experimento.
- A análise primária mede fidelidade ao `documento_rag` registrado. A concordância com VP/FP é secundária e não expressa acurácia absoluta ou fidelidade RAG estrita perante o índice completo.

## Evidências internas restritas

- Documento interno `index.pdf`, com a rubrica da matriz de confusão.
- Registro de esclarecimentos com a responsável pelo processo de classificação, em 17 de novembro de 2026.

Essas evidências devem permanecer em ambiente corporativo restrito e não devem ser publicadas integralmente na dissertação.
