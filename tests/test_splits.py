"""Testes da divisão reproduzível entre desenvolvimento e teste."""

from pathlib import Path

import pandas as pd
import pytest

from supercarol_eval.splits import build_split_manifest, create_development_test_split


def _build_corpus(include_labels: bool = True) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    labels = ["VP", "FP", "FN", "VN"]
    for label in labels:
        for group_number in range(5):
            group_id = f"{label}-{group_number}"
            for occurrence in range(2):
                row = {
                    "case_id": f"case-{label}-{group_number}-{occurrence}",
                    "duplicate_group_id": group_id,
                    "question": "Pergunta",
                    "answer": "Resposta",
                    "rag_document": "Contexto",
                }
                if include_labels:
                    row["operational_label"] = label
                rows.append(row)
    return pd.DataFrame(rows)


def test_split_keeps_duplicate_groups_together_and_is_reproducible() -> None:
    corpus = _build_corpus()

    first_split = create_development_test_split(corpus, random_seed=7)
    second_split = create_development_test_split(corpus, random_seed=7)

    development_groups = set(first_split.development["duplicate_group_id"])
    test_groups = set(first_split.test["duplicate_group_id"])
    assert not development_groups & test_groups
    assert len(first_split.development) + len(first_split.test) == len(corpus)
    assert set(first_split.development["case_id"]) | set(first_split.test["case_id"]) == set(
        corpus["case_id"]
    )
    assert first_split.development["case_id"].tolist() == second_split.development[
        "case_id"
    ].tolist()
    assert len(first_split.development) == 8
    assert first_split.strategy == "StratifiedGroupKFold"


def test_split_handles_missing_legacy_labels() -> None:
    corpus = _build_corpus(include_labels=False)

    split = create_development_test_split(corpus, random_seed=7)

    assert len(split.development) + len(split.test) == len(corpus)
    assert split.stratifier == "sem_rotulo_operacional"


def test_split_rejects_fraction_that_cannot_be_represented_by_kfold() -> None:
    with pytest.raises(ValueError, match="inverso de um inteiro"):
        create_development_test_split(_build_corpus(), development_fraction=0.30)


def test_split_manifest_records_no_group_overlap() -> None:
    corpus = _build_corpus()
    split = create_development_test_split(corpus, random_seed=7)

    manifest = build_split_manifest(
        Path(__file__), split, development_fraction_requested=0.20, random_seed=7
    )

    assert manifest["overlapping_duplicate_groups"] == 0
    assert manifest["development_rows"] == 8
    assert manifest["test_rows"] == 32
