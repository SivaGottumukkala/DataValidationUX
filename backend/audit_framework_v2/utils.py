"""
Utility functions for audit framework
"""

import pandas as pd
from typing import Tuple


def smart_read_excel(filepath: str, sheet_name=0) -> pd.DataFrame:
    """
    Read Excel file with smart header detection.

    Handles files where:
    - Headers are in row 0 (normal)
    - Headers are in row 1 (first row is empty/formatting)
    - Headers are in row 2 (multiple empty rows)
    """
    # Try reading first 5 rows to detect header
    df_preview = pd.read_excel(filepath, sheet_name=sheet_name, header=None, nrows=5)

    # Check each row to find where headers are
    # Look for a row with mostly STRING values (header row)
    for row_idx in range(min(5, len(df_preview))):
        row = df_preview.iloc[row_idx]

        # Count how many values are strings (typical for headers)
        string_count = sum(1 for val in row if isinstance(val, str) and val.strip() != '')

        # Count numeric values (typical for data rows)
        numeric_count = sum(1 for val in row if isinstance(val, (int, float)) and pd.notna(val))

        # Header row should have mostly strings, data rows have mostly numbers
        if string_count > len(row) * 0.5:  # More than 50% are strings
            print(f"[SmartRead] Found headers at row {row_idx} ({string_count} strings, {numeric_count} numbers)")

            # Read with correct header row
            df = pd.read_excel(filepath, sheet_name=sheet_name, header=row_idx)

            # Filter out empty rows from the beginning
            if row_idx > 0:
                # Remove rows that are all NaN or empty
                df = df.dropna(how='all').reset_index(drop=True)

            # Remove leading unnamed columns (column offset issue)
            df = remove_leading_unnamed_columns(df)

            return df

    # Fallback to default (header=0)
    print(f"[SmartRead] Using default header=0")
    df = pd.read_excel(filepath, sheet_name=sheet_name, header=0)

    # Remove leading unnamed columns
    df = remove_leading_unnamed_columns(df)

    return df


def remove_leading_unnamed_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove leading 'Unnamed' columns that are typically empty.

    These columns appear when Excel data starts in column B/C instead of A.
    """
    cols_to_drop = []

    for col in df.columns:
        if str(col).startswith('Unnamed:'):
            # Check if this column is mostly empty
            if df[col].isna().sum() / len(df) > 0.9:  # More than 90% null
                cols_to_drop.append(col)
                print(f"[SmartRead] Removing empty leading column: {col}")
            else:
                # If we hit a non-empty unnamed column, stop
                break
        else:
            # Stop at first named column
            break

    if cols_to_drop:
        df = df.drop(columns=cols_to_drop)

    return df


def smart_read_csv(filepath: str) -> pd.DataFrame:
    """
    Read CSV file with smart header detection.
    """
    # Try different encodings
    encodings = ['utf-8', 'latin-1', 'cp1252']

    for encoding in encodings:
        try:
            # Try reading first 5 rows to detect header
            df_preview = pd.read_csv(filepath, encoding=encoding, header=None, nrows=5)

            # Check each row to find where headers are
            for row_idx in range(min(5, len(df_preview))):
                row = df_preview.iloc[row_idx]

                # Count how many values are strings
                string_count = sum(1 for val in row if isinstance(val, str) and val.strip() != '')
                numeric_count = sum(1 for val in row if isinstance(val, (int, float)) and pd.notna(val))

                # Header row should have mostly strings
                if string_count > len(row) * 0.5:
                    print(f"[SmartRead] Found CSV headers at row {row_idx} with encoding {encoding}")

                    # Read with correct header row and encoding
                    df = pd.read_csv(filepath, encoding=encoding, header=row_idx)

                    # Filter out empty rows
                    if row_idx > 0:
                        df = df.dropna(how='all').reset_index(drop=True)

                    # Remove leading unnamed columns
                    df = remove_leading_unnamed_columns(df)

                    return df

            # If no headers found but read succeeded, use default
            print(f"[SmartRead] Using default CSV read with encoding {encoding}")
            df = pd.read_csv(filepath, encoding=encoding, header=0)
            df = remove_leading_unnamed_columns(df)
            return df

        except UnicodeDecodeError:
            continue

    raise ValueError(f"Could not read CSV file with any common encoding")
