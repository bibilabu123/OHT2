"""OHT dispatch scheduling tool.

Edit the CONFIG section and run:
    python main.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from dispatch_rules import SUPPORTED_RULES
from excel_writer import write_schedule_excel
from metrics import build_comparison_table
from ocr_reader import read_table_from_image
from scheduler import run_all_rules, validate_tasks


# =========================
# CONFIG: modify here
# =========================
image_path = "input/photo.jpg"
oht_count = 3
rules = ["EDD", "SPT", "FCFS", "LPT"]
output_path = "output/oht_schedule_result.xlsx"

# Set this to a CSV path when you want to bypass OCR and use corrected data.
# Example: manual_csv_path = "output/ocr_review.csv"
manual_csv_path = ""


def load_tasks() -> pd.DataFrame:
    """Load tasks from OCR image or a manually corrected CSV file."""
    if manual_csv_path:
        print(f"Loading manually corrected data: {manual_csv_path}")
        return pd.read_csv(manual_csv_path)

    print(f"Reading table image by OCR: {image_path}")
    tasks, warnings = read_table_from_image(image_path)
    for warning in warnings:
        print(f"[OCR Review] {warning}")
    return tasks


def main() -> None:
    """Run OCR, scheduling, metric comparison, and Excel export."""
    selected_rules = [rule.upper() for rule in rules]
    invalid_rules = [rule for rule in selected_rules if rule not in SUPPORTED_RULES]
    if invalid_rules:
        raise ValueError(f"Invalid rules: {invalid_rules}. Supported rules: {SUPPORTED_RULES}")

    tasks = validate_tasks(load_tasks())
    schedules = run_all_rules(tasks, oht_count=oht_count, rules=selected_rules)
    comparison_table = build_comparison_table(schedules)
    result_path = write_schedule_excel(schedules, comparison_table, output_path)

    print("Scheduling finished.")
    print(f"Task count: {len(tasks)}")
    print(f"OHT count: {oht_count}")
    print(f"Rules: {', '.join(selected_rules)}")
    print(f"Excel output: {Path(result_path).resolve()}")


if __name__ == "__main__":
    main()
