"""Leitura e preparo não destrutivo do corpus de referência."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

import pandas as pd

from .config import OPTIONAL_COLUMNS, REQUIRED_COLUMNS, WORKSHEET_NAME
from .labels import normalize_label


def file_sha256(path: Path) -> str:
    """Calcula o hash SHA-256 de um arquivo sem modificar seu conteúdo."""

    digest = hashlib.sha256()
    with path.open("rb") as file_handle:
        for chunk in iter(lambda: file_handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_raw_dataset(path: Path, sheet_name: str = WORKSHEET_NAME) -> pd.DataFrame:
    """Lê a planilha original e valida a presença das colunas essenciais."""

    dataframe = pd.read_excel(path, sheet_name=sheet_name, dtype=object)
    missing_columns = sorted(set(REQUIRED_COLUMNS) - set(dataframe.columns))
    if missing_columns:
        missing = ", ".join(missing_columns)
        raise ValueError(f"A planilha não contém as colunas essenciais: {missing}.")
    return dataframe


def _has_text(series: pd.Series) -> pd.Series:
    """Indica valores não nulos e não vazios, preservando a tabela original."""

    return series.notna() & series.astype(str).str.strip().ne("")


def _normalized_text(value: object) -> str:
    """Normaliza texto somente para identificar duplicatas exatas de conteúdo."""

    return re.sub(r"\s+", " ", str(value).strip()).casefold()


def _duplicate_group_id(question: object, answer: object) -> str:
    payload = f"{_normalized_text(question)}\u241f{_normalized_text(answer)}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def prepare_fidelity_dataset(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Cria uma cópia rastreável para o experimento de fidelidade.

    Apenas pergunta, resposta e contexto RAG são obrigatórios. Os metadados
    operacionais são preservados quando existirem, mas não eliminam um caso da
    análise primária.
    """

    required_mask = pd.Series(True, index=dataframe.index)
    for column in REQUIRED_COLUMNS:
        required_mask &= _has_text(dataframe[column])

    available_optional_columns = [
        column for column in OPTIONAL_COLUMNS if column in dataframe.columns
    ]
    selected_columns = [*REQUIRED_COLUMNS, *available_optional_columns]
    prepared = dataframe.loc[required_mask, selected_columns].copy()
    prepared.insert(0, "source_row", prepared.index + 2)
    prepared = prepared.rename(
        columns={
            "Pergunta": "question",
            "Resposta": "answer",
            "documento_rag": "rag_document",
            "Matriz Confusão": "operational_label",
            "Tema": "theme",
            "Obs": "notes",
        }
    )

    for metadata_column in ("operational_label", "theme", "notes"):
        if metadata_column not in prepared.columns:
            prepared[metadata_column] = pd.NA

    # Uma planilha pode conter números, datas ou texto na mesma coluna. A cópia
    # derivada normaliza esses campos como texto para manter um esquema Parquet
    # estável, sem modificar o arquivo Excel original.
    for text_column in ("question", "answer", "rag_document", "theme", "notes"):
        prepared[text_column] = prepared[text_column].astype("string").str.strip()

    prepared["operational_label"] = (
        prepared["operational_label"].map(normalize_label).astype("string")
    )
    prepared.insert(0, "case_id", [f"super-carol-{row}" for row in prepared["source_row"]])
    prepared = prepared.reset_index(drop=True)
    prepared["duplicate_group_id"] = [
        _duplicate_group_id(question, answer)
        for question, answer in zip(prepared["question"], prepared["answer"], strict=True)
    ]
    prepared["is_duplicate_pair"] = prepared["duplicate_group_id"].duplicated(keep=False)
    return prepared[
        [
            "case_id",
            "source_row",
            "question",
            "answer",
            "rag_document",
            "operational_label",
            "theme",
            "notes",
            "duplicate_group_id",
            "is_duplicate_pair",
        ]
    ]


def prepare_reference_dataset(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Alias de compatibilidade para o nome usado na primeira versão do projeto."""

    return prepare_fidelity_dataset(dataframe)


def build_manifest(source_path: Path, prepared: pd.DataFrame) -> dict[str, Any]:
    """Produz metadados para rastrear a cópia derivada do corpus."""

    label_counts = prepared["operational_label"].dropna().value_counts().sort_index().to_dict()
    return {
        "source_file": source_path.name,
        "source_sha256": file_sha256(source_path),
        "worksheet": WORKSHEET_NAME,
        "eligible_rows": int(len(prepared)),
        "rows_with_operational_label": int(prepared["operational_label"].notna().sum()),
        "legacy_label_counts": {str(label): int(count) for label, count in label_counts.items()},
        "duplicate_rows": int(prepared["is_duplicate_pair"].sum()),
        "duplicate_groups": int(
            prepared.loc[prepared["is_duplicate_pair"], "duplicate_group_id"].nunique()
        ),
        "required_columns": list(REQUIRED_COLUMNS),
        "optional_columns": list(OPTIONAL_COLUMNS),
    }


def _length_summary(lengths: pd.Series) -> dict[str, int | float | None]:
    """Resume comprimentos sem incluir qualquer conteúdo corporativo."""

    if lengths.empty:
        return {"min": None, "p25": None, "median": None, "p75": None, "p95": None, "max": None}

    return {
        "min": int(lengths.min()),
        "p25": float(lengths.quantile(0.25)),
        "median": float(lengths.quantile(0.50)),
        "p75": float(lengths.quantile(0.75)),
        "p95": float(lengths.quantile(0.95)),
        "max": int(lengths.max()),
    }


def build_rag_context_audit(
    prepared: pd.DataFrame, short_context_character_threshold: int = 200
) -> dict[str, Any]:
    """Gera estatísticas agregadas dos contextos RAG sem exportar os textos."""

    if "rag_document" not in prepared.columns:
        raise ValueError("O corpus preparado não contém a coluna 'rag_document'.")
    if short_context_character_threshold < 1:
        raise ValueError("O limiar de contexto curto deve ser maior que zero.")

    contexts = prepared["rag_document"].fillna("").astype(str).str.strip()
    character_lengths = contexts.str.len()
    word_counts = contexts.str.split().str.len()
    non_empty_contexts = contexts.ne("")

    return {
        "rows_analyzed": int(len(prepared)),
        "non_empty_contexts": int(non_empty_contexts.sum()),
        "empty_contexts": int((~non_empty_contexts).sum()),
        "short_context_character_threshold": short_context_character_threshold,
        "contexts_below_threshold": int(
            (character_lengths < short_context_character_threshold).sum()
        ),
        "character_length": _length_summary(character_lengths),
        "word_count": _length_summary(word_counts),
    }


def save_json(payload: dict[str, Any], path: Path) -> None:
    """Grava um artefato JSON UTF-8."""

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def save_manifest(manifest: dict[str, Any], path: Path) -> None:
    """Alias semântico para a gravação do manifesto de proveniência."""

    save_json(manifest, path)
