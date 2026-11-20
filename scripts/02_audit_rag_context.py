"""Gera uma auditoria agregada dos contextos RAG sem expor seu conteúdo."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from supercarol_eval.config import PREPARED_CORPUS_PATH, RAG_CONTEXT_AUDIT_PATH
from supercarol_eval.data import build_rag_context_audit, save_json


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=PREPARED_CORPUS_PATH,
        help="Corpus Parquet gerado por scripts/01_prepare_corpus.py.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=RAG_CONTEXT_AUDIT_PATH,
        help="Destino do relatório JSON agregado.",
    )
    parser.add_argument(
        "--short-context-threshold",
        type=int,
        default=200,
        help="Limiar em caracteres usado apenas para sinalizar contextos curtos.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = args.input.resolve()
    if not input_path.exists():
        raise FileNotFoundError(
            f"Corpus não encontrado: {input_path}. Execute scripts/01_prepare_corpus.py primeiro."
        )

    prepared = pd.read_parquet(input_path)
    audit = build_rag_context_audit(prepared, args.short_context_threshold)
    save_json(audit, args.output)

    print(f"Auditoria RAG: {args.output}")
    print(f"Registros analisados: {audit['rows_analyzed']}")
    print(f"Contextos não vazios: {audit['non_empty_contexts']}")
    print(f"Contextos abaixo do limiar: {audit['contexts_below_threshold']}")


if __name__ == "__main__":
    main()
