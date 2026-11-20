"""Caminhos e constantes compartilhadas pelo projeto."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATASET_PATH = DATA_DIR / "raw" / "base_treinamento_super_carol.xlsx"
PROCESSED_DIR = DATA_DIR / "processed"
MANIFEST_DIR = DATA_DIR / "manifests"
SPLITS_DIR = DATA_DIR / "splits"
PREPARED_CORPUS_PATH = PROCESSED_DIR / "corpus_fidelidade.parquet"
CORPUS_MANIFEST_PATH = MANIFEST_DIR / "corpus_fidelidade_manifest.json"
RAG_CONTEXT_AUDIT_PATH = MANIFEST_DIR / "auditoria_contexto_rag.json"
DEVELOPMENT_SPLIT_PATH = SPLITS_DIR / "desenvolvimento.parquet"
TEST_SPLIT_PATH = SPLITS_DIR / "teste.parquet"
SPLIT_MANIFEST_PATH = MANIFEST_DIR / "divisao_desenvolvimento_teste_manifest.json"

WORKSHEET_NAME = "Planilha1"
REQUIRED_COLUMNS = (
    "Pergunta",
    "Resposta",
    "documento_rag",
)
# Os campos abaixo são preservados quando existirem, mas não definem a
# elegibilidade para a análise primária de fidelidade.
OPTIONAL_COLUMNS = ("Matriz Confusão", "Tema", "Obs")
