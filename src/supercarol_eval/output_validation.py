"""Valida os contratos de saída dos protocolos LLM sem chamar provedores externos."""

from __future__ import annotations

import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

SCHEMA_DIRECTORY = Path(__file__).resolve().parents[2] / "config" / "schemas"
SUPPORTED_SCHEMAS = frozenset(
    {
        "holistic_fidelity_v1",
        "claim_extraction_v1",
        "claim_verification_v1",
    }
)


@dataclass(frozen=True)
class SchemaValidationResult:
    """Resultado auditável da validação estrutural de uma saída do modelo."""

    valid: bool
    errors: tuple[str, ...]


def _normalize_whitespace(value: str) -> str:
    """Normaliza apenas espaços para comparar uma citação a seu contexto."""

    return re.sub(r"\s+", " ", value).strip()


@cache
def load_schema(schema_name: str) -> dict[str, Any]:
    """Carrega e verifica um schema versionado permitido pelo experimento."""

    if schema_name not in SUPPORTED_SCHEMAS:
        raise ValueError(f"Schema não suportado: {schema_name!r}")

    schema_path = SCHEMA_DIRECTORY / f"{schema_name}.schema.json"
    with schema_path.open(encoding="utf-8") as schema_file:
        schema = json.load(schema_file)

    Draft202012Validator.check_schema(schema)
    return schema


def validate_model_output(
    payload: Mapping[str, Any], schema_name: str
) -> SchemaValidationResult:
    """Valida um objeto já parseado, sem corrigir ou modificar seu conteúdo."""

    try:
        validator = Draft202012Validator(load_schema(schema_name))
    except SchemaError as error:
        raise RuntimeError(f"Schema inválido em {schema_name!r}") from error

    errors = sorted(validator.iter_errors(dict(payload)), key=lambda error: list(error.path))
    return SchemaValidationResult(
        valid=not errors,
        errors=tuple(error.message for error in errors),
    )


def validate_evidence_quotes(
    evidence: Sequence[Mapping[str, Any]], rag_document: str
) -> SchemaValidationResult:
    """Confere se toda citação de evidência ocorre literalmente no contexto RAG.

    A normalização é propositalmente limitada a espaços em branco. Não há busca
    aproximada nem correção automática, pois ambas enfraqueceriam a rastreabilidade.
    """

    normalized_context = _normalize_whitespace(rag_document)
    errors: list[str] = []
    for index, item in enumerate(evidence):
        quote = item.get("quote")
        if not isinstance(quote, str) or not quote.strip():
            errors.append(f"evidence[{index}].quote não contém texto.")
            continue

        if _normalize_whitespace(quote) not in normalized_context:
            errors.append(
                f"evidence[{index}].quote não foi encontrada literalmente no contexto RAG."
            )

    return SchemaValidationResult(valid=not errors, errors=tuple(errors))
