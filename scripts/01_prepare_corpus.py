"""Gera o corpus derivado e o manifesto sem alterar a planilha original."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from supercarol_eval.config import CORPUS_MANIFEST_PATH, PREPARED_CORPUS_PATH, RAW_DATASET_PATH
from supercarol_eval.data import (
    build_manifest,
    load_raw_dataset,
    prepare_fidelity_dataset,
    save_manifest,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=RAW_DATASET_PATH,
        help="Planilha bruta a preservar sem alterações.",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=PREPARED_CORPUS_PATH,
        help="Destino da cópia derivada para o experimento de fidelidade.",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=CORPUS_MANIFEST_PATH,
        help="Destino do manifesto de proveniência.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    source_path = args.input.resolve()
    dataframe = load_raw_dataset(source_path)
    prepared = prepare_fidelity_dataset(dataframe)
    manifest = build_manifest(source_path, prepared)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    prepared.to_parquet(args.output, index=False)
    save_manifest(manifest, args.manifest)

    print(f"Corpus derivado: {args.output}")
    print(f"Manifesto: {args.manifest}")
    print(f"Registros elegíveis: {manifest['eligible_rows']}")


if __name__ == "__main__":
    main()
