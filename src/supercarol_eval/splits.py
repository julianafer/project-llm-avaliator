"""Divisão reproduzível entre desenvolvimento e teste para o experimento."""

from __future__ import annotations

from dataclasses import dataclass
from math import isclose
from pathlib import Path
from typing import Any

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit, StratifiedGroupKFold

from .data import file_sha256

REQUIRED_SPLIT_COLUMNS = ("case_id", "duplicate_group_id")
UNLABELED_STRATUM = "SEM_ROTULO_OPERACIONAL"


@dataclass(frozen=True)
class DevelopmentTestSplit:
    """Resultado da divisão do corpus, com informações para o manifesto."""

    development: pd.DataFrame
    test: pd.DataFrame
    strategy: str
    stratifier: str
    n_splits: int


def _n_splits_from_fraction(development_fraction: float) -> int:
    if not 0 < development_fraction < 1:
        raise ValueError("A fração de desenvolvimento deve estar entre zero e um.")

    n_splits = round(1 / development_fraction)
    if n_splits < 2 or not isclose(development_fraction, 1 / n_splits, abs_tol=1e-9):
        raise ValueError(
            "A fração de desenvolvimento deve ser o inverso de um inteiro, como 0.20 ou 0.25."
        )
    return n_splits


def _validate_input(corpus: pd.DataFrame) -> None:
    missing_columns = sorted(set(REQUIRED_SPLIT_COLUMNS) - set(corpus.columns))
    if missing_columns:
        missing = ", ".join(missing_columns)
        raise ValueError(f"O corpus não contém as colunas necessárias para a divisão: {missing}.")

    for column in REQUIRED_SPLIT_COLUMNS:
        if corpus[column].isna().any():
            raise ValueError(f"O corpus contém valores ausentes em '{column}'.")

    if corpus["case_id"].duplicated().any():
        raise ValueError("O corpus contém case_id duplicado.")
    if corpus["duplicate_group_id"].nunique() < 2:
        raise ValueError("São necessários ao menos dois grupos de duplicatas para criar a divisão.")


def _build_strata(
    corpus: pd.DataFrame, stratify_by_operational_label: bool
) -> tuple[pd.Series, str]:
    if not stratify_by_operational_label:
        return (
            pd.Series(UNLABELED_STRATUM, index=corpus.index, dtype="string"),
            "sem_estratificacao",
        )
    if "operational_label" not in corpus.columns:
        return (
            pd.Series(UNLABELED_STRATUM, index=corpus.index, dtype="string"),
            "sem_rotulo_operacional",
        )

    labels = corpus["operational_label"].astype("string").fillna(UNLABELED_STRATUM)
    if labels.eq(UNLABELED_STRATUM).all():
        return labels, "sem_rotulo_operacional"
    return labels, "operational_label_secundario"


def _can_stratify_groups(strata: pd.Series, groups: pd.Series, n_splits: int) -> bool:
    groups_per_stratum = (
        pd.DataFrame({"stratum": strata, "group": groups})
        .groupby("stratum", dropna=False)["group"]
        .nunique()
    )
    return bool((groups_per_stratum >= n_splits).all())


def _validate_partitions(
    corpus: pd.DataFrame, development: pd.DataFrame, test: pd.DataFrame
) -> None:
    overlapping_groups = set(development["duplicate_group_id"]) & set(test["duplicate_group_id"])
    if overlapping_groups:
        raise RuntimeError("Um grupo de duplicatas foi dividido entre desenvolvimento e teste.")

    partition_case_ids = set(development["case_id"]) | set(test["case_id"])
    if len(development) + len(test) != len(corpus) or partition_case_ids != set(corpus["case_id"]):
        raise RuntimeError("A divisão não preservou todos os casos exatamente uma vez.")


def create_development_test_split(
    corpus: pd.DataFrame,
    development_fraction: float = 0.20,
    random_seed: int = 20261118,
    stratify_by_operational_label: bool = True,
) -> DevelopmentTestSplit:
    """Cria uma divisão pareada e segura para ajuste e teste final.

    A estratificação usa os rótulos legados somente para manter uma distribuição
    aproximada para a análise secundária. Se não houver grupos suficientes por
    estrato, o método recua para uma divisão por grupo sem estratificação.
    """

    _validate_input(corpus)
    n_splits = _n_splits_from_fraction(development_fraction)
    working_corpus = corpus.reset_index(drop=True).copy()
    groups = working_corpus["duplicate_group_id"]
    strata, stratifier = _build_strata(working_corpus, stratify_by_operational_label)

    if _can_stratify_groups(strata, groups, n_splits):
        splitter = StratifiedGroupKFold(n_splits=n_splits, shuffle=True, random_state=random_seed)
        final_test_indices, development_indices = next(
            splitter.split(working_corpus, strata, groups)
        )
        strategy = "StratifiedGroupKFold"
    else:
        splitter = GroupShuffleSplit(
            n_splits=1, test_size=development_fraction, random_state=random_seed
        )
        final_test_indices, development_indices = next(
            splitter.split(working_corpus, groups=groups)
        )
        strategy = "GroupShuffleSplit_fallback"
        stratifier = "sem_estratificacao_por_grupos_insuficientes"

    development = working_corpus.iloc[development_indices].sort_index().reset_index(drop=True)
    test = working_corpus.iloc[final_test_indices].sort_index().reset_index(drop=True)
    _validate_partitions(working_corpus, development, test)

    return DevelopmentTestSplit(
        development=development,
        test=test,
        strategy=strategy,
        stratifier=stratifier,
        n_splits=n_splits,
    )


def _legacy_label_counts(dataframe: pd.DataFrame) -> dict[str, int]:
    if "operational_label" not in dataframe.columns:
        return {}

    counts = dataframe["operational_label"].dropna().value_counts().sort_index()
    return {str(label): int(count) for label, count in counts.items()}


def _mixed_legacy_label_group_count(dataframe: pd.DataFrame) -> int:
    if "operational_label" not in dataframe.columns:
        return 0

    labels_per_group = dataframe.groupby("duplicate_group_id")["operational_label"].nunique(
        dropna=True
    )
    return int((labels_per_group > 1).sum())


def build_split_manifest(
    source_path: Path,
    split: DevelopmentTestSplit,
    development_fraction_requested: float,
    random_seed: int,
) -> dict[str, Any]:
    """Registra a proveniência e as garantias da divisão congelada."""

    development = split.development
    test = split.test
    overlap_count = len(set(development["duplicate_group_id"]) & set(test["duplicate_group_id"]))
    total_rows = len(development) + len(test)
    combined = pd.concat([development, test], ignore_index=True)

    return {
        "source_file": source_path.name,
        "source_sha256": file_sha256(source_path),
        "development_fraction_requested": development_fraction_requested,
        "development_fraction_observed": len(development) / total_rows,
        "random_seed": random_seed,
        "strategy": split.strategy,
        "stratifier": split.stratifier,
        "n_splits": split.n_splits,
        "development_rows": int(len(development)),
        "test_rows": int(len(test)),
        "development_duplicate_groups": int(development["duplicate_group_id"].nunique()),
        "test_duplicate_groups": int(test["duplicate_group_id"].nunique()),
        "overlapping_duplicate_groups": overlap_count,
        "mixed_legacy_label_groups": _mixed_legacy_label_group_count(combined),
        "development_legacy_label_counts": _legacy_label_counts(development),
        "test_legacy_label_counts": _legacy_label_counts(test),
    }
