"""Testes dos rótulos de fidelidade e da rubrica operacional legada."""

import pytest

from supercarol_eval.labels import (
    ClaimVerdict,
    FidelityLabel,
    OperationalLabel,
    aggregate_claim_verdicts,
    map_fidelity_to_legacy_vp_fp,
    normalize_claim_verdict,
    normalize_fidelity_label,
    normalize_label,
)


def test_normalize_label_accepts_valid_values() -> None:
    assert normalize_label(" vp ") == OperationalLabel.VP
    assert normalize_label("FP") == OperationalLabel.FP


def test_normalize_label_rejects_unknown_values() -> None:
    assert normalize_label(None) is None
    assert normalize_label("indefinido") is None


def test_normalize_fidelity_labels_accepts_accents_and_separators() -> None:
    assert normalize_fidelity_label("fiel") == FidelityLabel.FIEL
    assert normalize_fidelity_label("não fiel") == FidelityLabel.NAO_FIEL
    assert normalize_fidelity_label("nao_avaliavel") == FidelityLabel.NAO_AVALIAVEL


def test_aggregate_claim_verdicts_applies_the_strict_rule() -> None:
    assert aggregate_claim_verdicts(["sustentada", "sustentada"]) == FidelityLabel.FIEL
    assert (
        aggregate_claim_verdicts([ClaimVerdict.SUSTENTADA, "sem evidência"])
        == FidelityLabel.NAO_FIEL
    )
    assert aggregate_claim_verdicts(["não avaliável"]) == FidelityLabel.NAO_AVALIAVEL


def test_aggregate_claim_verdicts_rejects_unknown_values() -> None:
    with pytest.raises(ValueError, match="inválido"):
        aggregate_claim_verdicts(["não sei"])


def test_claim_verdict_and_legacy_mapping() -> None:
    assert normalize_claim_verdict("sem evidência") == ClaimVerdict.SEM_EVIDENCIA
    assert map_fidelity_to_legacy_vp_fp(FidelityLabel.FIEL) == OperationalLabel.VP
    assert map_fidelity_to_legacy_vp_fp(FidelityLabel.NAO_FIEL) == OperationalLabel.FP
    assert map_fidelity_to_legacy_vp_fp(FidelityLabel.NAO_AVALIAVEL) is None
