"""Testes para o preparo não destrutivo dos dados."""

import json
from io import BytesIO

import pandas as pd

from supercarol_eval.data import (
    build_rag_context_audit,
    prepare_fidelity_dataset,
    prepare_reference_dataset,
)


def test_prepare_fidelity_dataset_filters_incomplete_rows_and_marks_duplicates() -> None:
    dataframe = pd.DataFrame(
        {
            "Pergunta": ["Como cancelar?", "Como cancelar?", ""],
            "Resposta": ["Use o portal.", "Use o portal.", "Resposta"],
            "documento_rag": ["Documento", "Documento", "Documento"],
            "Matriz Confusão": ["VP", "VP", "FP"],
            "Tema": ["Cancelamento", "Cancelamento", "Outro"],
            "Obs": [None, None, None],
        }
    )

    prepared = prepare_fidelity_dataset(dataframe)

    assert len(prepared) == 2
    assert prepared["is_duplicate_pair"].all()
    assert prepared["operational_label"].tolist() == ["VP", "VP"]
    assert prepared["case_id"].tolist() == ["super-carol-2", "super-carol-3"]


def test_prepare_fidelity_dataset_preserves_rows_without_legacy_metadata() -> None:
    dataframe = pd.DataFrame(
        {
            "Pergunta": ["Como acessar?", ""],
            "Resposta": ["Use o portal.", "Resposta sem pergunta"],
            "documento_rag": ["Acesse pelo portal institucional.", "Contexto"],
        }
    )

    prepared = prepare_fidelity_dataset(dataframe)

    assert len(prepared) == 1
    assert prepared["operational_label"].isna().all()
    assert prepared["theme"].isna().all()
    assert prepared["notes"].isna().all()
    assert prepare_reference_dataset(dataframe).equals(prepared)


def test_prepare_fidelity_dataset_normalizes_mixed_values_for_parquet() -> None:
    dataframe = pd.DataFrame(
        {
            "Pergunta": ["Como acessar?", 123],
            "Resposta": [456, "Use o portal."],
            "documento_rag": ["Acesse pelo portal.", 789],
            "Tema": ["Acesso", 10],
        }
    )

    prepared = prepare_fidelity_dataset(dataframe)
    parquet_buffer = BytesIO()
    prepared.to_parquet(parquet_buffer, index=False)
    parquet_buffer.seek(0)

    assert prepared["question"].tolist() == ["Como acessar?", "123"]
    assert prepared["answer"].tolist() == ["456", "Use o portal."]
    assert pd.read_parquet(parquet_buffer)["rag_document"].tolist() == [
        "Acesse pelo portal.",
        "789",
    ]


def test_rag_context_audit_contains_aggregates_but_not_context_text() -> None:
    prepared = pd.DataFrame(
        {"rag_document": ["texto curto", "texto com mais palavras para auditoria"]}
    )

    audit = build_rag_context_audit(prepared, short_context_character_threshold=20)

    serialized_audit = json.dumps(audit, ensure_ascii=False)
    assert audit["rows_analyzed"] == 2
    assert audit["non_empty_contexts"] == 2
    assert audit["contexts_below_threshold"] == 1
    assert "texto curto" not in serialized_audit
