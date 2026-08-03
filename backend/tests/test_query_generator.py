"""
Unit tests for Query Generator

Tests the new query generation feature WITHOUT touching existing validation
"""

import pytest
import pandas as pd
import numpy as np
from app.services.query_generator import QueryGenerator, query_generator


class TestQueryGenerator:
    """Test query generation functionality"""

    def setup_method(self):
        """Setup test data"""
        self.generator = QueryGenerator()

        # Sample DataFrame
        self.df = pd.DataFrame({
            'OrderID': [1, 2, 3, 4, 5],
            'Sales': [100.0, 200.0, 150.0, 300.0, 250.0],
            'Quantity': [10, 20, 15, 30, 25],
            'Region': ['East', 'West', 'East', 'North', 'South']
        })

    def test_generate_aggregation_query(self):
        """Test that query is generated correctly"""
        query = self.generator.generate_aggregation_query(self.df)

        # Check query contains expected parts
        assert 'SELECT' in query
        assert 'COUNT(*)' in query
        assert 'SUM(Sales)' in query
        assert 'AVG(Sales)' in query
        assert 'MIN(Sales)' in query
        assert 'MAX(Sales)' in query
        assert 'FROM data' in query

    def test_execute_query_count(self):
        """Test COUNT(*) execution"""
        query = "SELECT COUNT(*) as row_count FROM data"
        results = self.generator.execute_query(self.df, query)

        assert results['row_count'] == 5

    def test_execute_query_sum(self):
        """Test SUM execution"""
        query = "SELECT SUM(Sales) as total_sales FROM data"
        results = self.generator.execute_query(self.df, query)

        assert results['total_sales'] == 1000.0

    def test_execute_query_avg(self):
        """Test AVG execution"""
        query = "SELECT AVG(Quantity) as avg_qty FROM data"
        results = self.generator.execute_query(self.df, query)

        assert results['avg_qty'] == 20.0

    def test_execute_query_min_max(self):
        """Test MIN and MAX execution"""
        query = """
        SELECT
          MIN(Sales) as min_sales,
          MAX(Sales) as max_sales
        FROM data
        """
        results = self.generator.execute_query(self.df, query)

        assert results['min_sales'] == 100.0
        assert results['max_sales'] == 300.0

    def test_execute_query_multiple_aggregations(self):
        """Test multiple aggregations in one query"""
        query = """
        SELECT
          COUNT(*) as row_count,
          SUM(Sales) as sum_sales,
          AVG(Sales) as avg_sales
        FROM data
        """
        results = self.generator.execute_query(self.df, query)

        assert results['row_count'] == 5
        assert results['sum_sales'] == 1000.0
        assert results['avg_sales'] == 200.0

    def test_compare_query_results_match(self):
        """Test comparison when results match"""
        source_results = {
            'row_count': 5,
            'sum_sales': 1000.0
        }
        target_results = {
            'row_count': 5,
            'sum_sales': 1000.0
        }

        comparison = self.generator.compare_query_results(
            source_results,
            target_results
        )

        assert comparison['total_checks'] == 2
        assert comparison['passed'] == 2
        assert comparison['failed'] == 0
        assert comparison['match_percentage'] == 100.0

    def test_compare_query_results_mismatch(self):
        """Test comparison when results don't match"""
        source_results = {
            'row_count': 5,
            'sum_sales': 1000.0
        }
        target_results = {
            'row_count': 5,
            'sum_sales': 900.0  # Different!
        }

        comparison = self.generator.compare_query_results(
            source_results,
            target_results,
            tolerance=1.0  # 1% tolerance
        )

        assert comparison['total_checks'] == 2
        assert comparison['passed'] == 1  # row_count matches
        assert comparison['failed'] == 1  # sum_sales doesn't match
        assert comparison['match_percentage'] == 50.0

    def test_compare_query_results_within_tolerance(self):
        """Test comparison with values within tolerance"""
        source_results = {
            'sum_sales': 1000.0
        }
        target_results = {
            'sum_sales': 1005.0  # 0.5% difference
        }

        comparison = self.generator.compare_query_results(
            source_results,
            target_results,
            tolerance=1.0  # 1% tolerance - should pass
        )

        assert comparison['passed'] == 1
        assert comparison['failed'] == 0

    def test_sanitize_column_name(self):
        """Test column name sanitization"""
        assert self.generator._sanitize_column_name('Sales Total') == 'sales_total'
        assert self.generator._sanitize_column_name('Net-Profit') == 'net_profit'
        assert self.generator._sanitize_column_name('Qty#123') == 'qty123'

    def test_values_match_exact(self):
        """Test exact value matching"""
        assert self.generator._values_match(100, 100, tolerance=0.01)
        assert self.generator._values_match(100.0, 100.0, tolerance=0.01)
        assert not self.generator._values_match(100, 110, tolerance=0.01)

    def test_values_match_within_tolerance(self):
        """Test value matching with tolerance"""
        # 1% tolerance
        assert self.generator._values_match(1000, 1005, tolerance=1.0)  # 0.5% diff
        assert not self.generator._values_match(1000, 1020, tolerance=1.0)  # 2% diff

    def test_calculate_variance(self):
        """Test variance calculation"""
        variance = self.generator._calculate_variance(1000, 1100)
        assert variance == 10.0  # 10% difference

        variance = self.generator._calculate_variance(1000, 1000)
        assert variance == 0.0

    def test_empty_dataframe(self):
        """Test query generation on empty DataFrame"""
        empty_df = pd.DataFrame()
        query = self.generator.generate_aggregation_query(empty_df)

        # Should still generate valid query structure
        assert 'SELECT' in query
        assert 'COUNT(*)' in query

    def test_non_numeric_dataframe(self):
        """Test query generation with no numeric columns"""
        text_df = pd.DataFrame({
            'Name': ['Alice', 'Bob', 'Charlie'],
            'City': ['NYC', 'LA', 'Chicago']
        })

        query = self.generator.generate_aggregation_query(text_df)

        # Should generate query with just COUNT
        assert 'SELECT' in query
        assert 'COUNT(*)' in query
        # Should not have SUM/AVG of text columns
        assert 'SUM(Name)' not in query


# Integration test with real validation flow
class TestQueryGeneratorIntegration:
    """Integration tests with actual DataFrames"""

    def test_end_to_end_workflow(self):
        """Test complete workflow: generate → execute → compare"""
        # Create source and target DataFrames
        source_df = pd.DataFrame({
            'ID': [1, 2, 3, 4, 5],
            'Amount': [100, 200, 300, 400, 500]
        })

        target_df = pd.DataFrame({
            'ID': [1, 2, 3, 4, 5],
            'Amount': [100, 200, 300, 400, 500]  # Identical
        })

        generator = QueryGenerator()

        # Step 1: Generate query
        query = generator.generate_aggregation_query(source_df)
        assert 'SUM(Amount)' in query

        # Step 2: Execute on both
        source_results = generator.execute_query(source_df, query)
        target_results = generator.execute_query(target_df, query)

        # Step 3: Compare
        comparison = generator.compare_query_results(
            source_results,
            target_results
        )

        # Should match perfectly
        assert comparison['match_percentage'] == 100.0
        assert comparison['failed'] == 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
