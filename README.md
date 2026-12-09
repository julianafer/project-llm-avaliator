# Avaliação RAG da Super Carol

Projeto de mestrado para comparar dois protocolos de avaliação automática de respostas RAG da Super Carol:

1. julgamento holístico da resposta; e
2. julgamento estruturado por afirmações verificáveis.

O estudo compara a **fidelidade ao contexto RAG registrado** em respostas assertivas, por meio de julgamento holístico e julgamento estruturado por afirmações verificáveis. A referência operacional legada, validada por revisora única, é usada apenas como análise secundária de concordância. Consulte o [protocolo experimental vigente](docs/Protocolo_Experimental_v0.2.md) e o [guia de execução](docs/Guia_de_Execucao_v0.2.md) antes de executar qualquer etapa.

## Estrutura do projeto

```text
.
├── config/                 # Configurações, prompts e schemas sem segredos
├── data/
│   ├── raw/                # Fonte original, preservada sem alterações
│   ├── processed/          # Dados derivados pelo preparo do corpus
│   ├── splits/             # Divisões desenvolvimento/teste
│   └── manifests/          # Hashes, critérios e metadados de execução
├── docs/                   # Protocolo, dicionário e proveniência dos dados
├── outputs/                # Logs, resultados e figuras gerados
├── scripts/                # Pontos de entrada executáveis
├── src/supercarol_eval/    # Código reutilizável do experimento
├── tests/                  # Testes automatizados
├── archive/                # Material histórico fora do escopo ativo
└── .secrets/               # Credenciais locais; nunca versionar
```

## Fluxo de trabalho

1. Leia `docs/Protocolo_Experimental_v0.2.md`.
2. Crie um ambiente virtual e instale as dependências:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```

3. Gere uma cópia derivada e um manifesto sem modificar a planilha original:

   ```powershell
   python scripts/01_prepare_corpus.py
   ```

4. Audite a disponibilidade agregada dos contextos RAG:

   ```powershell
   python scripts/02_audit_rag_context.py
   ```

5. Crie a divisão congelada entre desenvolvimento e teste:

   ```powershell
   python scripts/03_create_splits.py
   ```

6. Revise a [especificação de prompts e JSON](docs/Especificacao_de_Prompts_e_JSON_v0.1.md), as [referências metodológicas](docs/Referencias_Metodologicas_v0.1.md) e a [decisão de seleção do modelo julgador v0.2](docs/Decisao_Modelo_Julgador_v0.2.md). O piloto usa a implantação `claude-sonnet-5` no Microsoft Foundry; dados corporativos só podem ser enviados após autorização, anonimização e congelamento dos artefatos.

## Segurança dos dados

- Não envie a planilha ou trechos corporativos a serviços externos sem anonimização e autorização.
- Use variáveis de ambiente para chaves de API. Os arquivos em `.secrets/` são apenas legado local e não devem ser lidos pelo código novo.
- Dados brutos, resultados derivados, saídas e material histórico são ignorados pelo Git para reduzir o risco de exposição acidental.

## Estado atual

O código ativo prepara o corpus de fidelidade, audita a disponibilidade dos contextos RAG, cria a divisão desenvolvimento/teste e valida localmente os contratos JSON e as citações de evidência. A implantação `claude-sonnet-5` no Microsoft Foundry foi selecionada e teve conectividade sintética validada; JSON Schema, citações, repetibilidade, autorização para dados anonimizados e congelamento do piloto ainda são necessários antes da execução dos protocolos LLM no corpus.
