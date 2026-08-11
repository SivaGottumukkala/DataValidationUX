"""
Excel loader with smart header detection.

Automatically detects which row contains column headers.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple


def detect_header_row(file_path: str, sheet_name: str, max_rows_to_check: int = 10) -> int:
    """
    Detect which row contains the column headers.

    Headers are identified by:
    - Row with mostly string values
    - Row with values that look like column names (no numbers/dates)
    - First row with non-null values

    Returns:
        Row index (0-based) where headers are found, or 0 if uncertain
    """
    # Read first few rows without header
    df = pd.read_excel(file_path, sheet_name=sheet_name, header=None, nrows=max_rows_to_check)

    for idx, row in df.iterrows():
        # Count non-null values
        non_null_count = row.notna().sum()

        # Skip completely empty rows
        if non_null_count == 0:
            continue

        # Check if row looks like headers
        # Headers typically have:
        # - Mostly string values
        # - No numeric-only values
        # - Values that look like field names (contain letters)

        string_count = 0
        looks_like_header = True

        for val in row:
            if pd.isna(val):
                continue

            val_str = str(val).strip()

            # Skip empty strings
            if not val_str:
                continue

            # Check if it's a string
            if isinstance(val, str):
                string_count += 1

            # Check if it looks like a column name (has letters)
            if any(c.isalpha() for c in val_str):
                string_count += 1
            else:
                # Pure numbers or dates probably not headers
                looks_like_header = False
                break

        # If we have mostly strings and it looks like a header, this is it
        if looks_like_header and string_count > 0:
            return idx

    # Default to first row
    return 0


def load_excel_sheet(file_path: str, sheet_name: str, auto_detect_header: bool = True) -> pd.DataFrame:
    """
    Load Excel sheet with automatic header detection.

    Args:
        file_path: Path to Excel file
        sheet_name: Name of sheet to load
        auto_detect_header: If True, automatically detect header row

    Returns:
        DataFrame with proper headers
    """
    if auto_detect_header:
        header_row = detect_header_row(file_path, sheet_name)
        if header_row > 0:
            print(f"[INFO] Detected headers in row {header_row + 1} of sheet '{sheet_name}'")
    else:
        header_row = 0

    # Load with detected header row
    df = pd.read_excel(file_path, sheet_name=sheet_name, header=header_row)

    # Remove empty rows (all null)
    df = df.dropna(how='all')

    # Drop unnamed columns (empty columns from Excel)
    # These are typically blank columns that got included
    unnamed_cols = [col for col in df.columns if str(col).startswith('Unnamed:')]
    if unnamed_cols:
        print(f"[INFO] Dropping {len(unnamed_cols)} unnamed/empty column(s) from sheet '{sheet_name}'")
        df = df.drop(columns=unnamed_cols)

    return df
