"""
Multi-Signature Engine

Generates multiple hash signatures per row for O(n) matching:
1. Raw Signature - exact match (preserves everything)
2. Normalized Signature - warning match (case, space, format normalized)
3. Business Key Signature - optional key-based match

This is THE performance critical component.
"""

import hashlib
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import re


class SignatureEngine:
    """
    Generates hash signatures for rows.

    Key insight: Generate signatures ONCE, use MANY times.
    Never recalculate.
    """

    def __init__(self, config):
        self.config = config
        self.hash_algo = config.performance.hash_algorithm.value

    def _hash(self, text: str) -> str:
        """Generate hash from text"""
        if self.hash_algo == "md5":
            return hashlib.md5(text.encode('utf-8', errors='ignore')).hexdigest()
        else:
            return hashlib.sha256(text.encode('utf-8', errors='ignore')).hexdigest()

    def normalize_value(self, value) -> str:
        """
        Normalize a single value for normalized signature.

        This is what makes "John Smith" and "john smith" have the same normalized hash.
        """
        rules = self.config.normalization

        # Handle nulls
        if pd.isna(value) or value is None:
            return ""

        # Convert to string
        val_str = str(value)

        # String normalization
        if rules.lowercase:
            val_str = val_str.lower()

        if rules.trim_whitespace:
            val_str = val_str.strip()

        if rules.collapse_whitespace:
            val_str = ' '.join(val_str.split())

        if rules.remove_special_chars:
            val_str = re.sub(r'[^a-zA-Z0-9\s]', '', val_str)

        # Try numeric normalization
        if rules.normalize_numeric_format:
            try:
                num = float(val_str.replace(',', ''))
                # Round to specified precision
                val_str = str(round(num, rules.numeric_precision))
            except (ValueError, AttributeError):
                pass

        # Try date normalization
        if rules.normalize_dates:
            parsed_date = self._try_parse_date(val_str)
            if parsed_date:
                val_str = parsed_date.strftime(rules.date_format)

        return val_str

    def _try_parse_date(self, value: str) -> Optional[datetime]:
        """Try to parse string as date"""
        date_formats = [
            '%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%Y/%m/%d',
            '%m-%d-%Y', '%d-%m-%Y', '%Y-%m-%d %H:%M:%S',
            '%m/%d/%Y %H:%M:%S', '%d/%m/%Y %H:%M:%S'
        ]

        for fmt in date_formats:
            try:
                return datetime.strptime(value.strip(), fmt)
            except (ValueError, AttributeError):
                continue

        return None

    def generate_raw_signature(
        self,
        row: pd.Series,
        columns: List[str]
    ) -> str:
        """
        Generate RAW signature - preserves everything exactly.

        Used for EXACT matching.
        No normalization whatsoever.
        """
        values = []

        for col in columns:
            if col not in row.index:
                values.append("")
                continue

            val = row[col]

            # Keep exact representation
            if pd.isna(val) or val is None:
                val_str = ""
            else:
                val_str = str(val)

            values.append(val_str)

        signature_string = '|'.join(values)
        return self._hash(signature_string)

    def generate_normalized_signature(
        self,
        row: pd.Series,
        columns: List[str]
    ) -> str:
        """
        Generate NORMALIZED signature.

        Used for WARNING matching.
        Applies all normalization rules.

        "John Smith" → "john smith" (if lowercase=True)
        " 100 " → "100" (if trim=True)
        "100.00" → "100.0" (if numeric_format=True, precision=1)
        """
        values = []

        for col in columns:
            if col not in row.index:
                values.append("")
                continue

            val = row[col]
            normalized = self.normalize_value(val)
            values.append(normalized)

        signature_string = '|'.join(values)
        return self._hash(signature_string)

    def generate_signatures_batch(
        self,
        df: pd.DataFrame,
        columns: List[str],
        signature_types: List[str] = ['raw', 'normalized']
    ) -> pd.DataFrame:
        """
        Generate signatures for ALL rows in dataframe.

        FULLY VECTORIZED using pandas string operations.

        Returns DataFrame with added columns:
        - __raw_sig__
        - __normalized_sig__

        O(n) complexity with vectorized operations.
        """
        result_df = df.copy()

        # Select only columns we need
        compare_df = df[columns].copy()

        if 'raw' in signature_types:
            # VECTORIZED: Convert all columns to string, handle nulls
            str_df = compare_df.fillna('').astype(str)

            # Concatenate all columns with pipe separator (vectorized)
            signature_strings = str_df[columns[0]]
            for col in columns[1:]:
                signature_strings = signature_strings + '|' + str_df[col]

            # Hash all strings (still needs loop but much faster than row iteration)
            if self.hash_algo == "md5":
                raw_sigs = signature_strings.apply(lambda s: hashlib.md5(s.encode('utf-8', errors='ignore')).hexdigest())
            else:
                raw_sigs = signature_strings.apply(lambda s: hashlib.sha256(s.encode('utf-8', errors='ignore')).hexdigest())

            result_df['__raw_sig__'] = raw_sigs

        if 'normalized' in signature_types:
            # VECTORIZED NORMALIZATION
            norm_df = compare_df.copy()
            rules = self.config.normalization

            for col in columns:
                col_data = norm_df[col]

                # Handle nulls
                col_data = col_data.fillna('')

                # Convert to string
                col_data = col_data.astype(str)

                # String normalization (all vectorized)
                if rules.lowercase:
                    col_data = col_data.str.lower()

                if rules.trim_whitespace:
                    col_data = col_data.str.strip()

                if rules.collapse_whitespace:
                    col_data = col_data.str.replace(r'\s+', ' ', regex=True)

                if rules.remove_special_chars:
                    col_data = col_data.str.replace(r'[^a-zA-Z0-9\s]', '', regex=True)

                # Try numeric normalization (vectorized where possible)
                if rules.normalize_numeric_format:
                    # Try to convert to numeric, keep original if fails
                    numeric_col = pd.to_numeric(col_data.str.replace(',', ''), errors='coerce')
                    # Round numeric values
                    numeric_col = numeric_col.round(rules.numeric_precision)
                    # Convert back to string only where numeric conversion succeeded
                    mask = numeric_col.notna()
                    col_data = col_data.copy()
                    col_data[mask] = numeric_col[mask].astype(str)

                norm_df[col] = col_data

            # Concatenate normalized columns (vectorized)
            norm_signature_strings = norm_df[columns[0]]
            for col in columns[1:]:
                norm_signature_strings = norm_signature_strings + '|' + norm_df[col]

            # Hash (apply is fastest for hashing)
            if self.hash_algo == "md5":
                norm_sigs = norm_signature_strings.apply(lambda s: hashlib.md5(s.encode('utf-8', errors='ignore')).hexdigest())
            else:
                norm_sigs = norm_signature_strings.apply(lambda s: hashlib.sha256(s.encode('utf-8', errors='ignore')).hexdigest())

            result_df['__normalized_sig__'] = norm_sigs

        return result_df

    def build_signature_index(
        self,
        df_with_sigs: pd.DataFrame,
        signature_column: str = '__raw_sig__'
    ) -> Dict[str, List[int]]:
        """
        Build O(1) lookup dictionary from signatures to row indices.

        This is how we get O(n) matching instead of O(n²).

        Returns:
            {signature: [row_indices]}

        Handles duplicates naturally - multiple rows can have same signature.
        """
        index = {}

        for idx in df_with_sigs.index:
            sig = df_with_sigs.loc[idx, signature_column]

            if sig not in index:
                index[sig] = []

            index[sig].append(idx)

        return index


class ColumnMapper:
    """
    Fuzzy column name mapping.

    Maps source columns to target columns using similarity matching.
    """

    def __init__(self, config):
        self.config = config

    def normalize_column_name(self, name: str) -> str:
        """Normalize column name for matching"""
        rules = self.config.column_mapping

        normalized = str(name).strip() if rules.trim_spaces else str(name)

        if rules.ignore_case:
            normalized = normalized.lower()

        if rules.remove_underscores:
            normalized = normalized.replace('_', ' ')

        if rules.remove_special_chars:
            normalized = ''.join(c if c.isalnum() or c.isspace() else ' ' for c in normalized)

        # Collapse spaces
        normalized = ' '.join(normalized.split())

        return normalized

    def calculate_similarity(self, name1: str, name2: str) -> float:
        """Calculate similarity score (0.0 to 1.0)"""
        from difflib import SequenceMatcher

        norm1 = self.normalize_column_name(name1)
        norm2 = self.normalize_column_name(name2)

        return SequenceMatcher(None, norm1, norm2).ratio()

    def map_columns(
        self,
        source_cols: List[str],
        target_cols: List[str]
    ) -> Dict:
        """
        Map source to target columns.

        Returns:
            {
                'mapping': {src: tgt},
                'unmapped_source': [cols],
                'unmapped_target': [cols],
                'details': [...]
            }
        """
        mapping = {}
        used_target = set()
        details = []

        # Phase 1: Exact matches
        for src in source_cols:
            if src in target_cols:
                mapping[src] = src
                used_target.add(src)
                details.append({
                    'source': src,
                    'target': src,
                    'score': 1.0,
                    'status': 'exact'
                })

        # Phase 2: Fuzzy matches
        unmapped_src = [c for c in source_cols if c not in mapping]
        available_tgt = [c for c in target_cols if c not in used_target]

        for src in unmapped_src:
            best_match = None
            best_score = 0.0

            for tgt in available_tgt:
                score = self.calculate_similarity(src, tgt)

                if score > best_score and score >= self.config.column_mapping.similarity_threshold:
                    best_score = score
                    best_match = tgt

            if best_match:
                mapping[src] = best_match
                used_target.add(best_match)
                available_tgt.remove(best_match)

                details.append({
                    'source': src,
                    'target': best_match,
                    'score': best_score,
                    'status': 'fuzzy'
                })

        # Unmapped
        final_unmapped_src = [c for c in source_cols if c not in mapping]
        final_unmapped_tgt = [c for c in target_cols if c not in used_target]

        return {
            'mapping': mapping,
            'unmapped_source': final_unmapped_src,
            'unmapped_target': final_unmapped_tgt,
            'details': details
        }
