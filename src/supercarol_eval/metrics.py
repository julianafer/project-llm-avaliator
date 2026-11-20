"""Métricas para fidelidade contextual e análise operacional secundária."""

from collections.abc import Sequence

from sklearn.metrics import classification_report, cohen_kappa_score, confusion_matrix, f1_score

from .labels import (
    FIDELITY_LABEL_ORDER,
    OPERATIONAL_VP_FP_ORDER,
    OperationalLabel,
    map_fidelity_to_legacy_vp_fp,
    normalize_fidelity_label,
    normalize_label,
)

OPERATIONAL_LABEL_ORDER = [label.value for label in OperationalLabel]


def _calculate_label_agreement(
    first_labels: Sequence[str], second_labels: Sequence[str], label_order: Sequence[str]
) -> dict[str, object]:
    """Calcula métricas pareadas para um conjunto de rótulos previamente definido."""

    if len(first_labels) != len(second_labels):
        raise ValueError("As duas sequências de rótulos devem ter o mesmo tamanho.")
    if not first_labels:
        raise ValueError("Não é possível calcular métricas para uma sequência vazia.")

    return {
        "pairs_evaluated": len(first_labels),
        "agreement_rate": float(
            sum(first == second for first, second in zip(first_labels, second_labels, strict=True))
            / len(first_labels)
        ),
        "macro_f1": float(
            f1_score(
                first_labels,
                second_labels,
                labels=label_order,
                average="macro",
                zero_division=0,
            )
        ),
        "cohen_kappa": float(cohen_kappa_score(first_labels, second_labels, labels=label_order)),
        "confusion_matrix": confusion_matrix(
            first_labels, second_labels, labels=label_order
        ).tolist(),
        "classification_report": classification_report(
            first_labels,
            second_labels,
            labels=label_order,
            output_dict=True,
            zero_division=0,
        ),
        "label_order": list(label_order),
    }


def _normalize_fidelity_sequence(labels: Sequence[object]) -> list[str]:
    normalized_labels: list[str] = []
    for label in labels:
        normalized = normalize_fidelity_label(label)
        if normalized is None:
            raise ValueError(f"Rótulo de fidelidade inválido: {label!r}")
        normalized_labels.append(normalized.value)
    return normalized_labels


def calculate_fidelity_agreement(
    first_protocol_labels: Sequence[object], second_protocol_labels: Sequence[object]
) -> dict[str, object]:
    """Compara os dois protocolos no desfecho primário de fidelidade."""

    first_labels = _normalize_fidelity_sequence(first_protocol_labels)
    second_labels = _normalize_fidelity_sequence(second_protocol_labels)
    return _calculate_label_agreement(first_labels, second_labels, FIDELITY_LABEL_ORDER)


def calculate_legacy_vp_fp_agreement(
    legacy_labels: Sequence[object], fidelity_labels: Sequence[object]
) -> dict[str, object]:
    """Compara fidelidade à referência VP/FP somente como análise secundária.

    FN, VN e resultados não avaliáveis são excluídos deliberadamente: eles não
    representam o mesmo desfecho que a fidelidade contextual.
    """

    if len(legacy_labels) != len(fidelity_labels):
        raise ValueError("As duas sequências de rótulos devem ter o mesmo tamanho.")

    comparable_legacy: list[str] = []
    comparable_predictions: list[str] = []
    excluded_pairs = 0

    for legacy_value, fidelity_value in zip(legacy_labels, fidelity_labels, strict=True):
        legacy_label = normalize_label(legacy_value)
        mapped_prediction = map_fidelity_to_legacy_vp_fp(fidelity_value)

        if (
            legacy_label not in {OperationalLabel.VP, OperationalLabel.FP}
            or mapped_prediction is None
        ):
            excluded_pairs += 1
            continue

        comparable_legacy.append(legacy_label.value)
        comparable_predictions.append(mapped_prediction.value)

    if not comparable_legacy:
        return {
            "pairs_evaluated": 0,
            "pairs_excluded": excluded_pairs,
            "metrics": None,
        }

    metrics = _calculate_label_agreement(
        comparable_legacy, comparable_predictions, OPERATIONAL_VP_FP_ORDER
    )
    metrics["pairs_excluded"] = excluded_pairs
    return metrics


def calculate_operational_agreement(
    reference_labels: Sequence[str], predicted_labels: Sequence[str]
) -> dict[str, object]:
    """Calcula a métrica histórica de quatro classes, fora do desfecho primário.

    Esta função é mantida para leituras retrospectivas da matriz operacional. O
    protocolo v0.2 usa ``calculate_fidelity_agreement`` como análise principal.
    """

    return _calculate_label_agreement(reference_labels, predicted_labels, OPERATIONAL_LABEL_ORDER)
