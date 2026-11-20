"""Testes dos contratos JSON e das evidências auditáveis dos julgadores."""

import pytest

from supercarol_eval.output_validation import (
    SUPPORTED_SCHEMAS,
    load_schema,
    validate_evidence_quotes,
    validate_model_output,
)


@pytest.mark.parametrize("schema_name", sorted(SUPPORTED_SCHEMAS))
def test_all_versioned_schemas_are_valid_draft_2020_12(schema_name: str) -> None:
    assert load_schema(schema_name)["$schema"] == "https://json-schema.org/draft/2020-12/schema"


def test_holistic_faithful_requires_supporting_evidence() -> None:
    valid = validate_model_output(
        {
            "label": "fiel",
            "rationale": "O contexto sustenta a informação principal.",
            "evidence": [{"relation": "sustenta", "quote": "Acesso pelo portal."}],
        },
        "holistic_fidelity_v1",
    )
    invalid = validate_model_output(
        {
            "label": "fiel",
            "rationale": "Justificativa.",
            "evidence": [{"relation": "contradiz", "quote": "Acesso negado."}],
        },
        "holistic_fidelity_v1",
    )

    assert valid.valid
    assert not invalid.valid


def test_extractor_rejects_empty_assertive_output_and_extra_fields() -> None:
    result = validate_model_output(
        {"response_type": "assertiva", "claims": [], "extra": "não permitido"},
        "claim_extraction_v1",
    )

    assert not result.valid
    assert any(
        "expected to be empty" in error or "[] should be non-empty" in error
        for error in result.errors
    )
    assert any("Additional properties are not allowed" in error for error in result.errors)


def test_claim_verdict_requires_evidence_relation_coherent_with_verdict() -> None:
    contradicted = validate_model_output(
        {
            "verdict": "contradita",
            "rationale": "O contexto informa o oposto.",
            "evidence": [{"relation": "contradiz", "quote": "Não há acesso."}],
        },
        "claim_verification_v1",
    )
    unsupported_with_quote = validate_model_output(
        {
            "verdict": "sem_evidencia",
            "rationale": "O contexto não trata do ponto.",
            "evidence": [{"relation": "sustenta", "quote": "Trecho irrelevante."}],
        },
        "claim_verification_v1",
    )

    assert contradicted.valid
    assert not unsupported_with_quote.valid


def test_evidence_quote_is_checked_against_rag_context_with_whitespace_only_normalization() -> None:
    result = validate_evidence_quotes(
        [
            {"relation": "sustenta", "quote": "Acesso   pelo\nportal institucional."},
            {"relation": "sustenta", "quote": "Texto que não existe."},
        ],
        "Para acessar, use o Acesso pelo portal institucional. Obrigado.",
    )

    assert not result.valid
    assert len(result.errors) == 1
    assert "evidence[1]" in result.errors[0]
