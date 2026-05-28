"""Excel output utilities."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


def _autosize_columns(worksheet) -> None:
    for column_cells in worksheet.columns:
        max_length = 0
        column_letter = get_column_letter(column_cells[0].column)
        for cell in column_cells:
            value = "" if cell.value is None else str(cell.value)
            max_length = max(max_length, len(value))
        worksheet.column_dimensions[column_letter].width = min(max(max_length + 2, 12), 35)


def _format_worksheet(worksheet) -> None:
    header_fill = PatternFill(fill_type="solid", fgColor="D9EAF7")
    for cell in worksheet[1]:
        cell.font = Font(bold=True)
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    for row in worksheet.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(horizontal="center")

    worksheet.freeze_panes = "A2"
    _autosize_columns(worksheet)


def write_schedule_excel(
    schedules: dict[str, pd.DataFrame],
    comparison_table: pd.DataFrame,
    output_path: str,
) -> Path:
    """Write schedules and comparison metrics to an Excel workbook."""
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for rule, schedule in schedules.items():
            schedule.to_excel(writer, sheet_name=f"{rule}排程結果", index=False)
        comparison_table.to_excel(writer, sheet_name="比較表", index=False)

        for worksheet in writer.book.worksheets:
            _format_worksheet(worksheet)

    return output
