"""Testes das métricas do protocolo de fidelidade."""

from supercarol_eval.labels import FidelityLabel
from supercarol_eval.metrics import calculate_fidelity_agreement, calculate_legacy_vp_fp_agreement


def test_calculate_fidelity_agreement_uses_the_primary_label_space() -> None:
    metrics = calculate_fidelity_agreement(
        [FidelityLabel.FIEL, FidelityLabel.NAO_FIEL],
        ["fiel", "não fiel"],
    )

    assert metrics["pairs_evaluated"] == 2
    assert metrics["agreement_rate"] == 1.0
    assert metrics["label_order"] == ["fiel", "nao_fiel", "nao_avaliavel"]


def test_legacy_agreement_excludes_fn_vn_and_non_evaluable() -> None:
    metrics = calculate_legacy_vp_fp_agreement(
        ["VP", "FP", "FN", "VN"],
        ["fiel", "não fiel", "fiel", "não avaliável"],
    )

    assert metrics["pairs_evaluated"] == 2
    assert metrics["pairs_excluded"] == 2
    assert metrics["agreement_rate"] == 1.0
