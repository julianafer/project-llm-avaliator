"""Rótulos da avaliação de fidelidade e da referência operacional legada."""

import unicodedata
from collections.abc import Sequence
from enum import StrEnum


class OperationalLabel(StrEnum):
    """Rótulos definidos pela rubrica operacional interna."""

    VP = "VP"
    FP = "FP"
    FN = "FN"
    VN = "VN"


LABEL_DEFINITIONS = {
    OperationalLabel.VP: "Resposta correta, com resumo e links adequados ao índice.",
    OperationalLabel.FP: "Resposta incorreta, com alucinação ou desalinhada à pergunta.",
    OperationalLabel.FN: "Ausência de resposta apesar de haver conteúdo disponível.",
    OperationalLabel.VN: "Ausência de resposta porque não havia conteúdo disponível.",
}


class FidelityLabel(StrEnum):
    """Rótulos finais do desfecho primário de fidelidade contextual."""

    FIEL = "fiel"
    NAO_FIEL = "nao_fiel"
    NAO_AVALIAVEL = "nao_avaliavel"


class ClaimVerdict(StrEnum):
    """Vereditos aplicados a cada afirmação verificável."""

    SUSTENTADA = "sustentada"
    CONTRADITA = "contradita"
    SEM_EVIDENCIA = "sem_evidencia"
    NAO_AVALIAVEL = "nao_avaliavel"


FIDELITY_LABEL_ORDER = [label.value for label in FidelityLabel]
OPERATIONAL_VP_FP_ORDER = [OperationalLabel.VP.value, OperationalLabel.FP.value]


def _normalized_token(value: object) -> str:
    """Normaliza texto para aceitar acentos e separadores usuais nas saídas."""

    normalized = unicodedata.normalize("NFKD", str(value).strip())
    normalized = "".join(
        character for character in normalized if not unicodedata.combining(character)
    )
    return normalized.casefold().replace("_", " ").replace("-", " ")


def normalize_label(value: object) -> OperationalLabel | None:
    """Normaliza um rótulo histórico, retornando ``None`` quando inválido."""

    if value is None:
        return None

    normalized = str(value).strip().upper()
    valid_labels = {label.value for label in OperationalLabel}
    return OperationalLabel(normalized) if normalized in valid_labels else None


def normalize_fidelity_label(value: object) -> FidelityLabel | None:
    """Normaliza um rótulo final de fidelidade para o formato interno estável."""

    if value is None:
        return None

    normalized = _normalized_token(value)
    aliases = {
        "fiel": FidelityLabel.FIEL,
        "nao fiel": FidelityLabel.NAO_FIEL,
        "nao avaliavel": FidelityLabel.NAO_AVALIAVEL,
    }
    return aliases.get(normalized)


def normalize_claim_verdict(value: object) -> ClaimVerdict | None:
    """Normaliza um veredito de afirmação para o formato interno estável."""

    if value is None:
        return None

    normalized = _normalized_token(value)
    aliases = {
        "sustentada": ClaimVerdict.SUSTENTADA,
        "contradita": ClaimVerdict.CONTRADITA,
        "sem evidencia": ClaimVerdict.SEM_EVIDENCIA,
        "nao avaliavel": ClaimVerdict.NAO_AVALIAVEL,
    }
    return aliases.get(normalized)


def aggregate_claim_verdicts(verdicts: Sequence[ClaimVerdict | str]) -> FidelityLabel:
    """Aplica a regra estrita de agregação definida no protocolo v0.2.

    Afirmações não avaliáveis não tornam uma resposta não fiel por si só. Se não
    houver nenhuma afirmação sustentada, contradita ou sem evidência, a resposta
    inteira será classificada como não avaliável.
    """

    normalized_verdicts: list[ClaimVerdict] = []
    for verdict in verdicts:
        normalized = normalize_claim_verdict(verdict)
        if normalized is None:
            raise ValueError(f"Veredito de afirmação inválido: {verdict!r}")
        normalized_verdicts.append(normalized)

    if any(
        verdict in {ClaimVerdict.CONTRADITA, ClaimVerdict.SEM_EVIDENCIA}
        for verdict in normalized_verdicts
    ):
        return FidelityLabel.NAO_FIEL
    if ClaimVerdict.SUSTENTADA in normalized_verdicts:
        return FidelityLabel.FIEL
    return FidelityLabel.NAO_AVALIAVEL


def map_fidelity_to_legacy_vp_fp(value: object) -> OperationalLabel | None:
    """Mapeia fidelidade para VP/FP apenas na análise operacional secundária."""

    fidelity_label = normalize_fidelity_label(value)
    if fidelity_label == FidelityLabel.FIEL:
        return OperationalLabel.VP
    if fidelity_label == FidelityLabel.NAO_FIEL:
        return OperationalLabel.FP
    return None
