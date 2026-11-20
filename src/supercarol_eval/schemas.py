"""Estruturas de saída previstas para os protocolos futuros."""

from dataclasses import dataclass, field

from .labels import ClaimVerdict, FidelityLabel


@dataclass(frozen=True)
class ClaimVerification:
    """Resultado de verificação de uma afirmação contra o contexto RAG."""

    claim: str
    verdict: ClaimVerdict
    evidence: str | None = None
    rationale: str | None = None


@dataclass(frozen=True)
class FidelityJudgment:
    """Julgamento final de fidelidade de um protocolo de avaliação."""

    label: FidelityLabel
    rationale: str
    evidence: list[str] = field(default_factory=list)
    claims: list[ClaimVerification] = field(default_factory=list)


# Nome preservado para compatibilidade com código ainda não migrado.
OperationalJudgment = FidelityJudgment
