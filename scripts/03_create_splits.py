"""Cria a divisão congelada entre desenvolvimento e teste sem alterar dados brutos."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from supercarol_eval.config import (
    DEVELOPMENT_SPLIT_PATH,
    PREPARED_CORPUS_PATH,
    SPLIT_MANIFEST_PATH,
    TEST_SPLIT_PATH,
)
from supercarol_eval.data import save_json
from supercarol_eval.splits import build_split_manifest, create_development_test_split


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=PREPARED_CORPUS_PATH,
        help="Corpus Parquet gerado por scripts/01_prepare_corpus.py.",
    )
    parser.add_argument(
        "--development-output",
        type=Path,
        default=DEVELOPMENT_SPLIT_PATH,
        help="Destino do conjunto de desenvolvimento.",
    )
    parser.add_argument(
        "--test-output",
        type=Path,
        default=TEST_SPLIT_PATH,
        help="Destino do conjunto de teste.",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=SPLIT_MANIFEST_PATH,
        help="Destino do manifesto da divisão.",
    )
    parser.add_argument(
        "--development-fraction",
        type=float,
        default=0.20,
        help="Fração do corpus reservada ao desenvolvimento; padrão: 0.20.",
    )
    parser.add_argument(
        "--random-seed",
        type=int,
        default=20261118,
        help="Semente para reproduzir a divisão; padrão: 20261118.",
    )
    parser.add_argument(
        "--no-stratify-by-operational-label",
        action="store_false",
        dest="stratify_by_operational_label",
        help="Não usar rótulos operacionais legados para equilibrar a divisão.",
    )
    parser.set_defaults(stratify_by_operational_label=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    source_path = args.input.resolve()
    if not source_path.exists():
        raise FileNotFoundError(
            f"Corpus não encontrado: {source_path}. Execute scripts/01_prepare_corpus.py primeiro."
        )

    corpus = pd.read_parquet(source_path)
    split = create_development_test_split(
        corpus,
        development_fraction=args.development_fraction,
        random_seed=args.random_seed,
        stratify_by_operational_label=args.stratify_by_operational_label,
    )
    manifest = build_split_manifest(
        source_path,
        split,
        development_fraction_requested=args.development_fraction,
        random_seed=args.random_seed,
    )

    args.development_output.parent.mkdir(parents=True, exist_ok=True)
    args.test_output.parent.mkdir(parents=True, exist_ok=True)
    split.development.to_parquet(args.development_output, index=False)
    split.test.to_parquet(args.test_output, index=False)
    save_json(manifest, args.manifest)

    print(f"Desenvolvimento: {args.development_output} ({manifest['development_rows']} registros)")
    print(f"Teste: {args.test_output} ({manifest['test_rows']} registros)")
    print(f"Manifesto: {args.manifest}")
    print(f"Sobreposição de grupos duplicados: {manifest['overlapping_duplicate_groups']}")


if __name__ == "__main__":
    main()
