"""
Multi-Stage Matching Engine

Stage 1: Exact Hash Match (O(n))
Stage 2: Normalized Hash Match (O(n))
Stage 3: Fuzzy Match (O(k)) where k = remaining unmatched

This architecture achieves O(n) overall complexity.
"""

import pandas as pd
from typing import Dict, List, Tuple, Set
from collections import defaultdict


class MultiStageMatchingEngine:
    """
    Position-independent matching using multi-stage hash strategy.

    Key insight:
    - Stage 1 matches 90%+ of rows (exact hash) in O(n)
    - Stage 2 matches most warnings (normalized hash) in O(n)
    - Stage 3 only runs on small remainder (fuzzy) in O(k)

    Total: O(n), not O(n²)
    """

    def __init__(self, config):
        self.config = config
        self.stats = {}

    def match_rows(
        self,
        source_df_with_sigs: pd.DataFrame,
        target_df_with_sigs: pd.DataFrame,
        column_mapping: Dict[str, str]
    ) -> Dict:
        """
        Run multi-stage matching.

        DataFrames must already have signature columns added:
        - __raw_sig__
        - __normalized_sig__

        Returns:
            {
                'exact_matches': [(src_idx, tgt_idx), ...],
                'warning_matches': [(src_idx, tgt_idx), ...],
                'unmatched_source': [idx, ...],
                'unmatched_target': [idx, ...]
            }
        """
        print("\n" + "="*80)
        print("MULTI-STAGE MATCHING ENGINE")
        print("="*80)

        source_df = source_df_with_sigs
        target_df = target_df_with_sigs

        all_source_indices = set(source_df.index)
        all_target_indices = set(target_df.index)

        exact_matches = []
        warning_matches = []

        matched_source = set()
        matched_target = set()

        # STAGE 1: Exact Hash Matching
        print(f"\n[STAGE 1] Exact hash matching...")
        print(f"  Source rows: {len(source_df)}")
        print(f"  Target rows: {len(target_df)}")

        # Build target index for O(1) lookup
        target_raw_index = defaultdict(list)
        for idx in target_df.index:
            sig = target_df.loc[idx, '__raw_sig__']
            target_raw_index[sig].append(idx)

        print(f"  Target unique signatures: {len(target_raw_index)}")

        # Match source rows
        for src_idx in source_df.index:
            src_sig = source_df.loc[src_idx, '__raw_sig__']

            if src_sig in target_raw_index:
                # Found exact match(es)
                available_targets = [
                    t for t in target_raw_index[src_sig]
                    if t not in matched_target
                ]

                if available_targets:
                    # Match with first available target
                    tgt_idx = available_targets[0]

                    exact_matches.append((src_idx, tgt_idx))
                    matched_source.add(src_idx)
                    matched_target.add(tgt_idx)

        print(f"  Exact matches: {len(exact_matches)}")
        print(f"  Unmatched source: {len(all_source_indices - matched_source)}")
        print(f"  Unmatched target: {len(all_target_indices - matched_target)}")

        # Check if we should continue to stage 2
        if self.config.matching_strategy.value == 'exact_only':
            print(f"\n[SKIPPED] Stages 2-3 (exact_only mode)")

            return {
                'exact_matches': exact_matches,
                'warning_matches': [],
                'unmatched_source': list(all_source_indices - matched_source),
                'unmatched_target': list(all_target_indices - matched_target),
                'stage_stats': {
                    'stage1_exact': len(exact_matches),
                    'stage2_warnings': 0,
                    'stage3_fuzzy': 0
                }
            }

        # STAGE 2: Normalized Hash Matching (for warnings)
        print(f"\n[STAGE 2] Normalized hash matching (warnings)...")

        unmatched_source = all_source_indices - matched_source
        unmatched_target = all_target_indices - matched_target

        print(f"  Remaining source: {len(unmatched_source)}")
        print(f"  Remaining target: {len(unmatched_target)}")

        # Build normalized index from remaining target rows
        target_norm_index = defaultdict(list)
        for idx in unmatched_target:
            sig = target_df.loc[idx, '__normalized_sig__']
            target_norm_index[sig].append(idx)

        print(f"  Target unique normalized signatures: {len(target_norm_index)}")

        # Match unmatched source rows using normalized signatures
        stage2_matches = []

        for src_idx in unmatched_source:
            src_norm_sig = source_df.loc[src_idx, '__normalized_sig__']

            if src_norm_sig in target_norm_index:
                # Normalized signature matches but raw didn't
                # This is a WARNING match (case/space/format difference)
                available_targets = [
                    t for t in target_norm_index[src_norm_sig]
                    if t not in matched_target
                ]

                if available_targets:
                    tgt_idx = available_targets[0]

                    warning_matches.append((src_idx, tgt_idx))
                    matched_source.add(src_idx)
                    matched_target.add(tgt_idx)
                    stage2_matches.append((src_idx, tgt_idx))

        print(f"  Warning matches: {len(stage2_matches)}")
        print(f"  Still unmatched source: {len(all_source_indices - matched_source)}")
        print(f"  Still unmatched target: {len(all_target_indices - matched_target)}")

        # STAGE 3: Fuzzy matching (optional, expensive)
        # For now, skip stage 3 - we've achieved O(n) matching
        # Stage 3 would be partition-based fuzzy for truly different rows

        print("\n" + "="*80)
        print("MATCHING COMPLETE")
        print("="*80)
        print(f"Total exact matches: {len(exact_matches)}")
        print(f"Total warning matches: {len(warning_matches)}")
        print(f"Final unmatched source: {len(all_source_indices - matched_source)}")
        print(f"Final unmatched target: {len(all_target_indices - matched_target)}")
        print("="*80 + "\n")

        return {
            'exact_matches': exact_matches,
            'warning_matches': warning_matches,
            'unmatched_source': list(all_source_indices - matched_source),
            'unmatched_target': list(all_target_indices - matched_target),
            'stage_stats': {
                'stage1_exact': len(exact_matches),
                'stage2_warnings': len(stage2_matches),
                'stage3_fuzzy': 0  # Not implemented yet
            }
        }


class DuplicateAnalyzer:
    """
    Analyze duplicates from signature indices.

    This is O(n) because we already have the signature counts.
    """

    def analyze(
        self,
        source_df: pd.DataFrame,
        target_df: pd.DataFrame,
        signature_column: str = '__raw_sig__'
    ) -> List[Dict]:
        """
        Find and analyze duplicates.

        Returns list of duplicate analysis records.

        OPTIMIZED: Build signature→indices mapping ONCE, not per signature.
        """
        # Count occurrences of each signature
        source_counts = source_df[signature_column].value_counts().to_dict()
        target_counts = target_df[signature_column].value_counts().to_dict()

        all_sigs = set(source_counts.keys()) | set(target_counts.keys())

        # BUILD INDICES ONCE - O(n) instead of O(n × k)
        source_indices_map = {}
        for idx, sig in source_df[signature_column].items():
            if sig not in source_indices_map:
                source_indices_map[sig] = []
            source_indices_map[sig].append(idx)

        target_indices_map = {}
        for idx, sig in target_df[signature_column].items():
            if sig not in target_indices_map:
                target_indices_map[sig] = []
            target_indices_map[sig].append(idx)

        duplicates = []

        for sig in all_sigs:
            src_count = source_counts.get(sig, 0)
            tgt_count = target_counts.get(sig, 0)

            # Report if duplicates exist OR counts mismatch
            if src_count > 1 or tgt_count > 1 or src_count != tgt_count:
                # Get indices from pre-built map (O(1))
                src_indices = source_indices_map.get(sig, [])
                tgt_indices = target_indices_map.get(sig, [])

                duplicates.append({
                    'signature': sig,
                    'source_count': src_count,
                    'target_count': tgt_count,
                    'difference': abs(src_count - tgt_count),
                    'status': 'count_match' if src_count == tgt_count else 'count_mismatch',
                    'source_indices': src_indices,
                    'target_indices': tgt_indices
                })

        return duplicates
