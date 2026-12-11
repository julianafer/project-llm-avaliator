"""Cria uma amostra aleatória reprodutível de interações elegíveis.

O arquivo de origem não é alterado. A aba de dados da saída preserva os
mesmos valores e colunas da aba original; as informações de seleção ficam em
abas separadas de metadados e proveniência.
"""

from __future__ import annotations

import argparse
import random
from copy import copy
from pathlib import Path

import openpyxl
from openpyxl import Workbook
from openpyxl.cell.cell import Cell
from openpyxl.worksheet.worksheet import Worksheet

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = PROJECT_ROOT / "data" / "raw" / "base_treinamento_super_carol.xlsx"
DEFAULT_OUTPUT = (
    PROJECT_ROOT / "data" / "sample" / "amostra_100_super_carol_seed_20261203.xlsx"
)
WORKSHEET_NAME = "Planilha1"
REQUIRED_COLUMNS = ("Pergunta", "Resposta", "documento_rag")
DEFAULT_SAMPLE_SIZE = 100
DEFAULT_SEED = 20261203


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--size", type=int, default=DEFAULT_SAMPLE_SIZE)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument(
        "--force",
        action="store_true",
        help="Permite sobrescrever o arquivo de saída, se ele já existir.",
    )
    return parser.parse_args()


def has_text(value: object) -> bool:
    return value is not None and str(value).strip() != ""


def copy_cell(source: Cell, target: Cell) -> None:
    """Copia valor e formatação sem tocar na planilha de origem."""

    target.value = source.value
    if source.has_style:
        target._style = copy(source._style)
    if source.number_format:
        target.number_format = source.number_format
    if source.alignment:
        target.alignment = copy(source.alignment)
    if source.protection:
        target.protection = copy(source.protection)
    if source.font:
        target.font = copy(source.font)
    if source.fill:
        target.fill = copy(source.fill)
    if source.border:
        target.border = copy(source.border)


def copy_selected_rows(
    source: Worksheet, target: Worksheet, selected_rows: list[int]
) -> None:
    target.sheet_view.showGridLines = source.sheet_view.showGridLines
    target.freeze_panes = source.freeze_panes
    target.column_dimensions["A"].width = 28

    for column_index in range(1, source.max_column + 1):
        letter = openpyxl.utils.get_column_letter(column_index)
        target_letter = openpyxl.utils.get_column_letter(column_index + 1)
        target.column_dimensions[target_letter].width = source.column_dimensions[letter].width
        target.column_dimensions[target_letter].hidden = source.column_dimensions[letter].hidden

    rows_to_copy = [1, *selected_rows]
    for target_row, source_row in enumerate(rows_to_copy, start=1):
        target.row_dimensions[target_row].height = source.row_dimensions[source_row].height

        if source_row == 1:
            copy_cell(source.cell(row=1, column=1), target.cell(row=1, column=1))
            target.cell(row=1, column=1).value = "case_id"
        else:
            target.cell(row=target_row, column=1).value = f"super-carol-{source_row}"

        for column_index in range(1, source.max_column + 1):
            copy_cell(
                source.cell(row=source_row, column=column_index),
                target.cell(row=target_row, column=column_index + 1),
            )


def eligible_row_numbers(source: Worksheet) -> list[int]:
    headers = {
        source.cell(row=1, column=column_index).value: column_index
        for column_index in range(1, source.max_column + 1)
    }
    missing = [column for column in REQUIRED_COLUMNS if column not in headers]
    if missing:
        raise ValueError(f"Colunas essenciais ausentes: {', '.join(missing)}")

    required_indexes = [headers[column] for column in REQUIRED_COLUMNS]
    return [
        row_number
        for row_number in range(2, source.max_row + 1)
        if all(
            has_text(source.cell(row=row_number, column=column).value)
            for column in required_indexes
        )
    ]


def write_metadata(
    workbook: Workbook,
    input_path: Path,
    eligible_count: int,
    selected_rows: list[int],
    size: int,
    seed: int,
) -> None:
    metadata = workbook.create_sheet("metadados")
    metadata.append(["campo", "valor"])
    metadata.append(["arquivo_origem", input_path.name])
    metadata.append(["aba_origem", WORKSHEET_NAME])
    metadata.append(["criterio_elegibilidade", "Pergunta, Resposta e documento_rag preenchidos"])
    metadata.append(["universo_elegivel", eligible_count])
    metadata.append(["tamanho_amostra", size])
    metadata.append(["metodo", "amostragem aleatória simples, sem reposição"])
    metadata.append(["semente", seed])
    metadata.append(["ordem_das_linhas_na_aba", "ordem original da planilha de origem"])
    metadata.append(["identificador_sintetico", "case_id = super-carol-{linha_origem_excel}"])
    metadata.column_dimensions["A"].width = 30
    metadata.column_dimensions["B"].width = 75

    provenance = workbook.create_sheet("proveniencia")
    provenance.append(["ordem_na_amostra", "linha_origem_excel", "case_id_experimental"])
    for order, row_number in enumerate(selected_rows, start=1):
        provenance.append([order, row_number, f"super-carol-{row_number}"])
    provenance.column_dimensions["A"].width = 20
    provenance.column_dimensions["B"].width = 22
    provenance.column_dimensions["C"].width = 30


def main() -> None:
    args = parse_args()
    input_path = args.input.resolve()
    output_path = args.output.resolve()

    if input_path == output_path:
        raise ValueError("A entrada e a saída devem ter caminhos distintos.")
    if args.size < 1:
        raise ValueError("--size deve ser maior que zero.")
    if output_path.exists() and not args.force:
        raise FileExistsError(
            f"O destino já existe: {output_path}. Use --force para sobrescrevê-lo."
        )

    source_workbook = openpyxl.load_workbook(input_path, data_only=False)
    if WORKSHEET_NAME not in source_workbook.sheetnames:
        raise ValueError(f"A aba {WORKSHEET_NAME!r} não existe no arquivo de origem.")

    source_sheet = source_workbook[WORKSHEET_NAME]
    eligible_rows = eligible_row_numbers(source_sheet)
    if args.size > len(eligible_rows):
        raise ValueError(
            "A amostra solicitada "
            f"({args.size}) é maior que o universo elegível ({len(eligible_rows)})."
        )

    selected_rows = sorted(random.Random(args.seed).sample(eligible_rows, args.size))

    output_workbook = Workbook()
    sample_sheet = output_workbook.active
    sample_sheet.title = WORKSHEET_NAME
    copy_selected_rows(source_sheet, sample_sheet, selected_rows)
    write_metadata(
        output_workbook,
        input_path=input_path,
        eligible_count=len(eligible_rows),
        selected_rows=selected_rows,
        size=args.size,
        seed=args.seed,
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_workbook.save(output_path)

    print(f"Amostra criada: {output_path}")
    print(f"Aba de origem: {WORKSHEET_NAME}")
    print(f"Universo elegível: {len(eligible_rows)}")
    print(f"Casos selecionados: {len(selected_rows)}")
    print(f"Semente: {args.seed}")


if __name__ == "__main__":
    main()
