# Guia de Execução v0.2

Este guia descreve as etapas executáveis do experimento de fidelidade ao contexto RAG registrado. Cada comando abaixo tem um resultado definido e não altera a planilha bruta.

## Antes de começar

- Leia o [Protocolo Experimental v0.2](Protocolo_Experimental_v0.2.md).
- Mantenha `data/raw/base_treinamento_super_carol.xlsx` inalterado.
- Não envie conteúdo corporativo a uma API externa sem anonimização e autorização formal.
- **Ainda não crie o fluxo n8n de produção.** Ele será criado somente depois da auditoria do contexto, da autorização de API e do congelamento dos prompts.

## Etapa 1 — Preparar o ambiente

Crie o ambiente virtual **uma única vez**, quando a pasta `.venv` ainda não existir. Não execute `python -m venv .venv` novamente quando o terminal já mostrar `(venv)` no início da linha.

No PowerShell, na raiz do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

No Git Bash, como o terminal integrado mostrado no VS Code:

```bash
python -m venv .venv
source .venv/Scripts/activate
```

Depois de ativar o ambiente, nos dois terminais execute:

```powershell
python -m pip install -r requirements.txt
```

O que isso faz:

- cria um ambiente Python isolado em `.venv`;
- instala as bibliotecas necessárias para ler Excel, gerar Parquet e executar os testes;
- não lê, altera ou envia os dados da pesquisa.

Resultado esperado: a pasta `.venv` passa a existir e o terminal passa a mostrar `(venv)`. A partir desse ponto, não recrie o ambiente; apenas execute os comandos seguintes.

## Etapa 2 — Verificar o código

Com o ambiente virtual ativo, execute:

```powershell
python -m pytest
```

O que isso faz:

- executa testes com dados sintéticos;
- confirma que pergunta, resposta e `documento_rag` são os únicos campos obrigatórios;
- confirma que VP/FP/FN/VN são metadados secundários;
- confirma que as métricas e a auditoria RAG não exportam textos de contexto.

Resultado esperado: todos os testes passam. Esse comando não acessa a planilha corporativa e não cria resultados do experimento.

## Etapa 3 — Criar o corpus derivado

Execute:

```powershell
python scripts/01_prepare_corpus.py
```

O que isso faz:

1. lê a aba `Planilha1` da planilha bruta;
2. mantém apenas registros com `Pergunta`, `Resposta` e `documento_rag` preenchidos;
3. normaliza os campos textuais somente na cópia derivada, inclusive se alguma célula tiver sido preenchida como número no Excel;
4. preserva `Matriz Confusão`, `Tema` e `Obs` quando existirem, sem usá-los para excluir casos;
5. cria `case_id`, identifica duplicatas de pergunta e resposta e registra a linha de origem;
6. grava uma cópia derivada, sem modificar a planilha original.

Arquivos esperados:

- `data/processed/corpus_fidelidade.parquet` — corpus derivado para as próximas etapas;
- `data/manifests/corpus_fidelidade_manifest.json` — hash da fonte, contagens e informações de proveniência.

O arquivo Parquet contém dados corporativos e deve continuar restrito ao ambiente autorizado.

## Etapa 4 — Auditar a disponibilidade dos contextos RAG

Execute:

```powershell
python scripts/02_audit_rag_context.py
```

O que isso faz:

1. lê `data/processed/corpus_fidelidade.parquet`;
2. mede, de forma agregada, quantidade de contextos vazios, comprimento em caracteres e quantidade de palavras;
3. sinaliza quantos contextos têm menos de 200 caracteres;
4. não exporta perguntas, respostas nem textos de `documento_rag`.

Arquivo esperado:

- `data/manifests/auditoria_contexto_rag.json` — somente estatísticas agregadas.

Para ver o resultado no PowerShell:

```powershell
Get-Content data/manifests/auditoria_contexto_rag.json
```

No Git Bash:

```bash
cat data/manifests/auditoria_contexto_rag.json
```

Como interpretar:

- `empty_contexts` deve ser `0`, pois o preparo exige `documento_rag` preenchido;
- `contexts_below_threshold` é um alerta para inspeção metodológica, não uma exclusão automática;
- a mediana e os percentis de `character_length` ajudam a decidir se os trechos preservados parecem suficientemente informativos para uma verificação de fidelidade.

Um contexto curto não deve ser convertido manualmente em `nao_avaliavel`: se uma resposta tiver afirmação material e o contexto não a sustentar, a rubrica prevê `sem_evidencia`/`nao_fiel`. Após a divisão desenvolvimento/teste, não altere casos ou crie rótulos humanos a partir dessa inspeção; registre somente a decisão de auditoria. Nesta execução, os três registros abaixo do limiar foram mantidos nas divisões congeladas, conforme `data/manifests/revisao_contextos_rag_curtos_v1.json`.

Depois de executar as etapas 3 e 4, revise as estatísticas agregadas dos dois JSONs. Com contextos disponíveis e utilizáveis, prossiga para a divisão congelada.

## Etapa 5 — Criar a divisão entre desenvolvimento e teste

Execute:

```powershell
python scripts/03_create_splits.py
```

O que isso faz:

1. lê o corpus derivado, sem reler ou alterar o Excel original;
2. reserva aproximadamente 20% das interações para desenvolvimento e 80% para teste;
3. mantém todos os casos com o mesmo `duplicate_group_id` no mesmo conjunto;
4. usa VP/FP/FN/VN somente para equilibrar aproximadamente a análise secundária; esses rótulos não entram nos prompts;
5. registra a estratégia, semente, contagens, distribuições históricas e a ausência de sobreposição de duplicatas.

Arquivos esperados:

- `data/splits/desenvolvimento.parquet` — único conjunto permitido para testar e ajustar prompts;
- `data/splits/teste.parquet` — conjunto final que deve permanecer intocado até o congelamento do experimento;
- `data/manifests/divisao_desenvolvimento_teste_manifest.json` — prova reprodutível da divisão.

O resultado esperado no manifesto é `overlapping_duplicate_groups: 0`. A divisão não classifica respostas, não chama LLMs e não envia dados para fora do ambiente.

## Quando criar o fluxo no n8n

O fluxo n8n existente pode evoluir agora com casos sintéticos: eles não contêm dados corporativos e testam somente a integração, o schema de transporte e a auditoria básica. O fluxo n8n de produção, porém, só poderá ser criado quando todos estes itens estiverem concluídos:

1. o corpus derivado, a auditoria RAG e a divisão desenvolvimento/teste foram revisados e congelados;
2. a empresa e a instituição autorizaram o envio de dados anonimizados ao modelo escolhido;
3. a [decisão de seleção do modelo julgador v0.2](Decisao_Modelo_Julgador_v0.2.md) foi aprovada, e implantação, hospedagem, parâmetros compatíveis, prompts, rubrica e formato JSON foram definidos no conjunto de desenvolvimento;
4. essas decisões foram congeladas antes do conjunto de teste.

Nesse momento, o fluxo n8n receberá por linha `case_id`, `question`, `answer` e `rag_document`. Ele não buscará documentos novos: apenas passará o contexto RAG já registrado aos juízes e armazenará logs estruturados. O fluxo de produção não usará AI Agent, memória ou ferramentas, para preservar o controle experimental.
