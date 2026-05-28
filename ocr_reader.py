"""OCR reader for table photos.

The module first tries pytesseract. If the OCR result is not table-shaped,
it writes a review CSV template so users can manually confirm or correct data.
"""

from __future__ import annotations

from pathlib import Path
import re

import pandas as pd


EXPECTED_COLUMNS = ["任務", "LOT", "可開始時間", "搬運時間", "需求到達時間"]


def _load_image(image_path: str):
    from PIL import Image

    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")
    return Image.open(path)


def extract_text_with_pytesseract(image_path: str, language: str = "chi_tra+eng") -> str:
    """Extract raw text from an image using pytesseract."""
    import pytesseract

    image = _load_image(image_path)
    return pytesseract.image_to_string(image, lang=language)


def _split_ocr_line(line: str) -> list[str]:
    cleaned = re.sub(r"[|,，]+", " ", line.strip())
    return re.split(r"\s{2,}|\t+|\s+", cleaned)


def parse_ocr_text_to_dataframe(text: str) -> tuple[pd.DataFrame, list[str]]:
    """Parse OCR text into a DataFrame and return review warnings."""
    rows: list[list[str]] = []
    warnings: list[str] = []

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if all(keyword in line for keyword in ["LOT", "時間"]):
            continue

        parts = _split_ocr_line(line)
        if len(parts) < 5:
            warnings.append(f"Skipped incomplete OCR row: {raw_line}")
            continue

        task = parts[0]
        lot = parts[1]
        numbers = []
        for value in parts[2:]:
            match = re.search(r"-?\d+(?:\.\d+)?", value)
            if match:
                numbers.append(match.group())

        if len(numbers) < 3:
            warnings.append(f"Could not parse time fields from OCR row: {raw_line}")
            continue

        rows.append([task, lot, numbers[0], numbers[1], numbers[2]])

    dataframe = pd.DataFrame(rows, columns=EXPECTED_COLUMNS)
    if dataframe.empty:
        warnings.append("OCR did not produce usable task rows.")

    return dataframe, warnings


def read_table_from_image(
    image_path: str,
    review_csv_path: str = "output/ocr_review.csv",
    language: str = "chi_tra+eng",
) -> tuple[pd.DataFrame, list[str]]:
    """Read table data from an image and create a review CSV when needed."""
    text = extract_text_with_pytesseract(image_path, language=language)
    dataframe, warnings = parse_ocr_text_to_dataframe(text)

    if warnings or dataframe.empty:
        review_path = Path(review_csv_path)
        review_path.parent.mkdir(parents=True, exist_ok=True)
        dataframe.to_csv(review_path, index=False, encoding="utf-8-sig")
        warnings.append(f"Please review or edit OCR result here: {review_path}")

    return dataframe, warnings


def read_tasks_from_csv(csv_path: str) -> pd.DataFrame:
    """Load manually corrected OCR data from CSV."""
    return pd.read_csv(csv_path)
