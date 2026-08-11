"""
Query Generator Service
Auto-generates validation queries from uploaded DataFrames

This is an ADDITIONAL feature - does not modify existing validation logic
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional


class QueryGenerator:
    """
    Generates aggregation queries automatically from DataFrame structure

    Features:
    - Auto-detects numeric columns for aggregation
    - Generates SUM, AVG, COUNT, MIN, MAX queries
    - Returns human-readable SQL-like syntax
    - User can edit and customize the generated query
    """

    def __init__(self):
        self.max_columns = 10  # Limit to avoid overly large queries

    def generate_aggregation_query(self, df: pd.DataFrame) -> str:
        """
        Auto-generate aggregation query from DataFrame

        Args:
            df: Source or target DataFrame

        Returns:
            SQL-like query string that can be displayed/edited by user

        Example:
            SELECT
              COUNT(*) as row_count,
              SUM(Sales) as sum_sales,
              AVG(Sales) as avg_sales,
              MIN(Sales) as min_sales,
              MAX(Sales) as max_sales
            FROM data
        """
        # Validate DataFrame is not empty
        if df is None or len(df) == 0:
            return "SELECT\n  COUNT(*) as row_count\nFROM data"

        query_parts = ["SELECT"]

        # Always include row count
        query_parts.append("\n  COUNT(*) as row_count")

        # Get numeric columns for aggregation
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

        # If no numeric columns, return COUNT only
        if not numeric_cols:
            query_parts.append("FROM data")
            return "\n".join(query_parts)

        # Limit to first N columns to keep query manageable
        numeric_cols = numeric_cols[:self.max_columns]

        # Generate aggregation functions for each numeric column
        for i, col in enumerate(numeric_cols):
            safe_col_name = self._sanitize_column_name(col)

            # Add multiple aggregation functions (comma-prefixed as they follow row_count)
            query_parts.append(f",\n  SUM({col}) as sum_{safe_col_name}")
            query_parts.append(f",\n  AVG({col}) as avg_{safe_col_name}")
            query_parts.append(f",\n  MIN({col}) as min_{safe_col_name}")
            query_parts.append(f",\n  MAX({col}) as max_{safe_col_name}")

        query_parts.append("\nFROM data")

        # Join with empty string since commas are already in the parts
        return "".join(query_parts)

    def generate_query_suggestions(self, df: pd.DataFrame) -> List[Dict[str, str]]:
        """
        Generate multiple query template suggestions for user to choose from

        NEW FEATURE - Provides query options for autocomplete/suggestions

        Args:
            df: DataFrame to analyze

        Returns:
            List of query suggestion dictionaries with name, description, and query

        Example:
            [
                {
                    "name": "Row Count Only",
                    "description": "Simple row count validation",
                    "query": "SELECT COUNT(*) as row_count FROM data"
                },
                ...
            ]
        """
        suggestions = []
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()

        # 1. Row Count Only
        suggestions.append({
            "name": "Row Count Only",
            "description": "Validate number of rows match",
            "query": "SELECT\n  COUNT(*) as row_count\nFROM data"
        })

        if numeric_cols:
            # 2. Basic Totals (SUM only)
            query_parts = ["SELECT", "  COUNT(*) as row_count,"]
            for i, col in enumerate(numeric_cols[:5]):
                safe_name = self._sanitize_column_name(col)
                comma = "" if i == len(numeric_cols[:5]) - 1 else ","
                query_parts.append(f"  SUM({col}) as sum_{safe_name}{comma}")
            query_parts.append("FROM data")

            suggestions.append({
                "name": "Basic Totals",
                "description": "Row count + SUM of all numeric columns",
                "query": "\n".join(query_parts)
            })

            # 3. Comprehensive Aggregations (default - what generate_aggregation_query returns)
            suggestions.append({
                "name": "Comprehensive Validation",
                "description": "COUNT, SUM, AVG, MIN, MAX for all numeric columns",
                "query": self.generate_aggregation_query(df)
            })

            # 4. Statistical Summary (AVG and standard-like checks)
            if len(numeric_cols) > 0:
                col = numeric_cols[0]
                safe_name = self._sanitize_column_name(col)
                suggestions.append({
                    "name": "Statistical Summary",
                    "description": f"Detailed stats for {col}",
                    "query": f"""SELECT
  COUNT(*) as row_count,
  SUM({col}) as sum_{safe_name},
  AVG({col}) as avg_{safe_name},
  MIN({col}) as min_{safe_name},
  MAX({col}) as max_{safe_name}
FROM data"""
                })

            # 5. Custom Template (empty for user to fill)
            suggestions.append({
                "name": "Custom Query",
                "description": "Start from scratch",
                "query": "SELECT\n  -- Add your aggregations here\n  COUNT(*) as row_count\nFROM data"
            })

        return suggestions

    def execute_query(self, df: pd.DataFrame, query: str) -> Dict[str, Any]:
        """
        Execute a custom query on DataFrame

        This parses the query and executes the aggregations

        Args:
            df: DataFrame to query
            query: SQL-like query string (user can have edited this)

        Returns:
            Dictionary with query results

        Example:
            {
                "row_count": 10000,
                "sum_sales": 1234567.89,
                "avg_sales": 123.46,
                "min_sales": 10.00,
                "max_sales": 5000.00
            }
        """
        results = {}

        try:
            # Parse the query to extract aggregation functions
            aggregations = self._parse_query(query)

            # Execute each aggregation
            for agg in aggregations:
                func = agg['function'].upper()
                column = agg['column']
                alias = agg['alias']

                if func == 'COUNT' and column == '*':
                    results[alias] = len(df)
                elif column in df.columns:
                    if func == 'SUM':
                        results[alias] = float(df[column].sum())
                    elif func == 'AVG':
                        results[alias] = float(df[column].mean())
                    elif func == 'MIN':
                        results[alias] = float(df[column].min())
                    elif func == 'MAX':
                        results[alias] = float(df[column].max())
                    elif func == 'COUNT':
                        results[alias] = int(df[column].count())
                else:
                    results[alias] = None

        except Exception as e:
            # If query parsing fails, return error
            results['_error'] = str(e)

        return results

    def compare_query_results(
        self,
        source_results: Dict[str, Any],
        target_results: Dict[str, Any],
        tolerance: float = 0.01
    ) -> Dict[str, Any]:
        """
        Compare query results from source and target

        Args:
            source_results: Results from source DataFrame
            target_results: Results from target DataFrame
            tolerance: Variance tolerance (default 1%)

        Returns:
            Comparison report with matches and mismatches
        """
        comparison = {
            "total_checks": 0,
            "passed": 0,
            "failed": 0,
            "details": []
        }

        # Compare each metric
        for key in source_results.keys():
            if key.startswith('_'):
                continue

            comparison["total_checks"] += 1

            source_val = source_results.get(key)
            target_val = target_results.get(key)

            # Check if values match
            match = self._values_match(source_val, target_val, tolerance)

            if match:
                comparison["passed"] += 1
                status = "PASS"
            else:
                comparison["failed"] += 1
                status = "FAIL"

            comparison["details"].append({
                "metric": key,
                "source_value": source_val,
                "target_value": target_val,
                "status": status,
                "variance": self._calculate_variance(source_val, target_val)
            })

        comparison["match_percentage"] = (
            (comparison["passed"] / comparison["total_checks"] * 100)
            if comparison["total_checks"] > 0 else 0
        )

        return comparison

    def _sanitize_column_name(self, col_name: str) -> str:
        """Convert column name to safe identifier"""
        # Remove spaces, special chars
        safe = str(col_name).replace(' ', '_').replace('-', '_')
        # Remove non-alphanumeric
        safe = ''.join(c for c in safe if c.isalnum() or c == '_')
        return safe.lower()

    def _parse_query(self, query: str) -> List[Dict[str, str]]:
        """
        Parse SQL-like query to extract aggregation functions

        Simplified parser - looks for patterns like:
        SUM(column_name) as alias
        AVG(column_name) as alias
        COUNT(*) as alias
        """
        import re

        aggregations = []

        # Pattern: FUNCTION(column) as alias
        pattern = r'(SUM|AVG|MIN|MAX|COUNT)\s*\(\s*([^\)]+)\s*\)\s+as\s+(\w+)'

        matches = re.findall(pattern, query, re.IGNORECASE)

        for match in matches:
            aggregations.append({
                'function': match[0].upper(),
                'column': match[1].strip(),
                'alias': match[2].strip()
            })

        return aggregations

    def _values_match(
        self,
        val1: Any,
        val2: Any,
        tolerance: float
    ) -> bool:
        """Check if two values match within tolerance"""
        if val1 is None or val2 is None:
            return val1 == val2

        # For numeric values, use tolerance
        if isinstance(val1, (int, float)) and isinstance(val2, (int, float)):
            if val1 == 0 and val2 == 0:
                return True
            if val1 == 0 or val2 == 0:
                return abs(val1 - val2) < 0.01

            variance_pct = abs(val1 - val2) / abs(val1) * 100
            return variance_pct <= tolerance

        # For other types, exact match
        return val1 == val2

    def _calculate_variance(self, val1: Any, val2: Any) -> Optional[float]:
        """Calculate percentage variance between two values"""
        if val1 is None or val2 is None:
            return None

        if isinstance(val1, (int, float)) and isinstance(val2, (int, float)):
            if val1 == 0:
                return None
            return abs(val1 - val2) / abs(val1) * 100

        return None


# Global instance
query_generator = QueryGenerator()
