"""
Difference detection and classification.

Analyzes comparison results and classifies differences by type and severity.
"""

from typing import List, Dict, Any
from collections import defaultdict, Counter


class DifferenceDetector:
    """
    Analyze and classify differences between datasets.
    """

    def analyze_differences(
        self,
        comparison_results: List[Dict]
    ) -> Dict:
        """
        Analyze comparison results and generate statistics.

        Args:
            comparison_results: List of row comparison results

        Returns:
            {
                'total_compared': int,
                'identical_rows': int,
                'rows_with_differences': int,
                'total_cell_differences': int,
                'differences_by_column': {col: count},
                'differences_by_type': {type: count},
                'most_different_rows': [(src_idx, tgt_idx, diff_count), ...],
                'most_problematic_columns': [(col, diff_count), ...]
            }
        """

        total_compared = len(comparison_results)
        identical_rows = sum(1 for r in comparison_results if r['is_identical'])
        rows_with_diffs = total_compared - identical_rows

        # Collect all differences
        all_differences = []
        for result in comparison_results:
            all_differences.extend(result.get('differences', []))

        total_cell_diffs = len(all_differences)

        # Count by column
        diffs_by_column = Counter()
        for diff in all_differences:
            diffs_by_column[diff['column']] += 1

        # Count by type
        diffs_by_type = Counter()
        for diff in all_differences:
            diffs_by_type[diff['difference_type']] += 1

        # Find most different rows
        row_diff_counts = []
        for result in comparison_results:
            if not result['is_identical']:
                row_diff_counts.append((
                    result['source_index'],
                    result['target_index'],
                    len(result['differences'])
                ))

        most_different_rows = sorted(
            row_diff_counts,
            key=lambda x: x[2],
            reverse=True
        )[:10]  # Top 10

        # Find most problematic columns
        most_problematic_columns = diffs_by_column.most_common(10)

        return {
            'total_compared': total_compared,
            'identical_rows': identical_rows,
            'rows_with_differences': rows_with_diffs,
            'total_cell_differences': total_cell_diffs,
            'differences_by_column': dict(diffs_by_column),
            'differences_by_type': dict(diffs_by_type),
            'most_different_rows': most_different_rows,
            'most_problematic_columns': most_problematic_columns
        }

    def categorize_row_difference(
        self,
        row_comparison: Dict
    ) -> str:
        """
        Categorize a row difference by severity.

        Returns:
            'identical' | 'minor' | 'moderate' | 'major'
        """

        if row_comparison['is_identical']:
            return 'identical'

        similarity = row_comparison['similarity']

        if similarity >= 0.9:
            return 'minor'  # ≥90% similar
        elif similarity >= 0.7:
            return 'moderate'  # 70-90% similar
        else:
            return 'major'  # <70% similar

    def group_similar_differences(
        self,
        differences: List[Dict]
    ) -> List[Dict]:
        """
        Group differences with similar patterns.

        Useful for identifying systematic issues (e.g., all blank→0 conversions)

        Returns:
            [
                {
                    'pattern': str,
                    'count': int,
                    'columns': [str],
                    'examples': [diff, ...]
                },
                ...
            ]
        """

        patterns = defaultdict(lambda: {'count': 0, 'columns': set(), 'examples': []})

        for diff in differences:
            src_val = diff['source_value']
            tgt_val = diff['target_value']
            diff_type = diff['difference_type']

            # Create pattern key
            if diff_type == 'null_mismatch':
                if src_val is None or (isinstance(src_val, str) and src_val == ''):
                    pattern = 'blank_to_value'
                else:
                    pattern = 'value_to_blank'
            elif diff_type == 'type':
                pattern = f'type_mismatch_{type(src_val).__name__}_to_{type(tgt_val).__name__}'
            elif diff_type == 'value':
                # Check if it's a blank→0 pattern
                if (src_val == '' or src_val is None) and tgt_val == 0:
                    pattern = 'blank_to_zero'
                elif src_val == 0 and (tgt_val == '' or tgt_val is None):
                    pattern = 'zero_to_blank'
                else:
                    pattern = 'value_difference'
            else:
                pattern = 'unknown'

            patterns[pattern]['count'] += 1
            patterns[pattern]['columns'].add(diff['column'])
            if len(patterns[pattern]['examples']) < 5:
                patterns[pattern]['examples'].append(diff)

        # Convert to list
        result = []
        for pattern_name, data in patterns.items():
            result.append({
                'pattern': pattern_name,
                'count': data['count'],
                'columns': sorted(list(data['columns'])),
                'examples': data['examples']
            })

        # Sort by count
        result.sort(key=lambda x: x['count'], reverse=True)

        return result

    def generate_summary(
        self,
        analysis: Dict,
        patterns: List[Dict]
    ) -> str:
        """
        Generate human-readable summary of differences.

        Returns:
            Multi-line string summary
        """

        lines = []

        lines.append("=" * 80)
        lines.append("VALIDATION SUMMARY")
        lines.append("=" * 80)
        lines.append("")

        # Overall stats
        total = analysis['total_compared']
        identical = analysis['identical_rows']
        different = analysis['rows_with_differences']
        pct_identical = (identical / total * 100) if total > 0 else 0

        lines.append(f"Total Rows Compared: {total}")
        lines.append(f"  Identical: {identical} ({pct_identical:.1f}%)")
        lines.append(f"  With Differences: {different} ({100-pct_identical:.1f}%)")
        lines.append("")

        # Cell-level stats
        total_cells = analysis['total_cell_differences']
        lines.append(f"Total Cell Differences: {total_cells}")
        lines.append("")

        # Top problematic columns
        if analysis['most_problematic_columns']:
            lines.append("Most Problematic Columns:")
            for col, count in analysis['most_problematic_columns'][:5]:
                lines.append(f"  {col}: {count} differences")
            lines.append("")

        # Difference types
        if analysis['differences_by_type']:
            lines.append("Differences by Type:")
            for dtype, count in sorted(
                analysis['differences_by_type'].items(),
                key=lambda x: x[1],
                reverse=True
            ):
                lines.append(f"  {dtype}: {count}")
            lines.append("")

        # Patterns
        if patterns:
            lines.append("Common Patterns:")
            for pattern in patterns[:5]:
                cols = ', '.join(pattern['columns'][:3])
                if len(pattern['columns']) > 3:
                    cols += f" (+{len(pattern['columns'])-3} more)"
                lines.append(f"  {pattern['pattern']}: {pattern['count']} occurrences in {cols}")
            lines.append("")

        # Most different rows
        if analysis['most_different_rows']:
            lines.append("Most Different Rows (Source Index → Target Index: Differences):")
            for src_idx, tgt_idx, diff_count in analysis['most_different_rows'][:5]:
                lines.append(f"  Row {src_idx} → {tgt_idx}: {diff_count} differences")
            lines.append("")

        lines.append("=" * 80)

        return '\n'.join(lines)
