# Avaliação de fidelidade contextual em respostas RAG

Pesquisa de mestrado que compara duas formas de usar um modelo de linguagem como juiz da fidelidade de respostas em português ao contexto RAG registrado:

- **Holística:** avalia a resposta completa.
- **Atômica:** extrai e avalia afirmações individuais e agrega os julgamentos.

O estudo analisa se a resposta é sustentada pelo contexto registrado, sem tomar essa medida como verificação da verdade externa ou da qualidade de todo o sistema.

## Estrutura

```text
.
├── article/             # Artigo em PDF
├── data/
│   ├── raw/             # Planilha de origem local, fora do Git
│   ├── sample/          # Amostra de 100 interações
│   ├── processed/       # Corpus derivado, criado pelo script de preparo
│   └── manifests/       # Manifesto de preparo, criado pelo script
├── n8n/
│   ├── docs/
│   │   ├── sintese_resultados_experimento.md
│   │   └── auditoria_pos_hoc_divergencias.md
│   ├── fluxo/           # Exportação do fluxo de avaliação
│   ├── prompts/         # Instruções das etapas de julgamento
│   ├── schemas/         # Formatos JSON esperados
│   └── image/           # Imagem do fluxo
└── scripts/
    ├── 01_prepare_corpus.py
    └── 02_create_real_sample.py
```

As pastas `data/processed/` e `data/manifests/` são criadas quando o script de preparo é executado. A pasta `article/` contém o PDF final; os arquivos-fonte LaTeX não fazem parte da estrutura atual.

## Dados e amostragem

A base de entrada esperada é `data/raw/base_interacoes_rag.xlsx`, na aba `Planilha1`. A base original é mantida localmente e está configurada para ficar fora dos próximos commits. A remoção da versão atual não apaga cópias de commits anteriores. A amostra está em `data/sample/amostra_100_interacoes_seed_20261203.xlsx` e contém as abas de dados, metadados e proveniência.

O sorteio seleciona 100 linhas sem reposição entre as que têm pergunta, resposta e contexto RAG preenchidos. A semente é **20261203**. Para reproduzir a mesma seleção, são necessários a mesma planilha de origem, a mesma ordem das linhas e o mesmo procedimento.

## Executar os scripts

Use Python 3.10 ou superior. Em um ambiente virtual, instale as dependências:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install pandas openpyxl pyarrow
```

O preparo lê a planilha original sem modificá-la e gera um corpus Parquet e um manifesto. Se os arquivos de saída já existirem nos destinos escolhidos, eles serão substituídos:

```powershell
python scripts/01_prepare_corpus.py
```

O sorteio lê a planilha original diretamente, sem depender do script de preparo. Para gerar outra cópia sem substituir a amostra existente:

```powershell
python scripts/02_create_real_sample.py --output data/sample/amostra_reproduzida.xlsx
```

Use `--help` em cada script para consultar as opções disponíveis. A planilha de origem não é alterada pelos scripts.

## Avaliação e resultados

O fluxo foi implementado no n8n e utiliza Claude Sonnet 5 em ambiente corporativo. Após a triagem, os casos avaliáveis seguem pelos dois protocolos usando o mesmo contexto. As saídas são comparadas entre si e, quando cabível, com uma **referência operacional legada**, cujo escopo é mais amplo que fidelidade contextual.

Dos 100 casos, 74 foram julgados pelos dois protocolos e 26 foram considerados não verificáveis na triagem. Dos 74 julgados, 69 eram comparáveis à referência legada: a concordância foi de **38/69 (55,07%)** no protocolo atômico e **52/69 (75,36%)** no holístico. Esses valores indicam concordância com a referência utilizada, não acurácia absoluta de fidelidade.

Os protocolos divergiram em 15 casos. Uma auditoria pós-hoc direcionada examinou essas divergências com revisão humana única e não cega. Seus achados são diagnósticos e não demonstram superioridade geral de um protocolo.

## Fluxo n8n e dados da execução

`n8n/fluxo/avaliacao_fidelidade_rag.json` é a exportação do fluxo e contém dados fixados no n8n: uma cópia da amostra e os 148 registros individuais dos dois julgamentos. As referências a credenciais do ambiente original também aparecem na exportação; ao importar o fluxo em outra instância, será necessário configurar as credenciais adequadas.

A base original é mantida fora dos próximos commits do Git. A amostra, o fluxo com dados fixados e alguns trechos em `n8n/docs/` são versionáveis e contêm informações da pesquisa. Permanecem ignorados o ambiente Python e os caches locais.
