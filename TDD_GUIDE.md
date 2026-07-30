# Test-Driven Development (TDD) Guide

**DataValidationUX TDD Practices**

---

## 🎯 What is TDD?

Test-Driven Development is a software development practice where you write tests **before** writing the actual code. It follows a simple three-step cycle:

1. **🔴 RED**: Write a failing test
2. **🟢 GREEN**: Write minimal code to pass the test
3. **🔵 REFACTOR**: Improve the code while keeping tests green

## 🔄 The Red-Green-Refactor Cycle

### 🔴 RED Phase: Write a Failing Test

```python
# tests/unit/test_csv_processor.py

def test_read_csv_returns_dataframe():
    """Test that CSV processor returns a pandas DataFrame"""
    processor = CSVProcessor()
    df = processor.read("tests/fixtures/sample.csv")
    
    assert isinstance(df, pd.DataFrame)
    assert len(df) > 0
```

**Run the test**: `pytest tests/unit/test_csv_processor.py -v`

Expected output:
```
FAILED tests/unit/test_csv_processor.py::test_read_csv_returns_dataframe
ModuleNotFoundError: No module named 'csv_processor'
```

✅ **Good!** The test fails as expected.

### 🟢 GREEN Phase: Make the Test Pass

Write **minimal** code to pass the test:

```python
# app/services/file_processors/csv_processor.py

import pandas as pd

class CSVProcessor:
    def read(self, file_path: str) -> pd.DataFrame:
        """Read CSV file and return DataFrame"""
        return pd.read_csv(file_path)
```

**Run the test again**: `pytest tests/unit/test_csv_processor.py -v`

Expected output:
```
PASSED tests/unit/test_csv_processor.py::test_read_csv_returns_dataframe
```

✅ **Green!** The test passes.

### 🔵 REFACTOR Phase: Improve the Code

Now improve the code while keeping tests green:

```python
# app/services/file_processors/csv_processor.py

import pandas as pd
from typing import Optional

class CSVProcessor:
    """CSV file processor with support for various encodings and delimiters"""
    
    def read(
        self, 
        file_path: str,
        encoding: Optional[str] = None,
        delimiter: str = ","
    ) -> pd.DataFrame:
        """
        Read CSV file and return DataFrame
        
        Args:
            file_path: Path to CSV file
            encoding: File encoding (auto-detected if None)
            delimiter: Column delimiter
            
        Returns:
            pandas DataFrame
        """
        if encoding is None:
            encoding = self._detect_encoding(file_path)
            
        return pd.read_csv(file_path, encoding=encoding, delimiter=delimiter)
    
    def _detect_encoding(self, file_path: str) -> str:
        """Detect file encoding"""
        # Implementation here
        return "utf-8"
```

**Run tests again**: `pytest tests/unit/test_csv_processor.py -v`

Still green? ✅ Great! You've successfully completed one TDD cycle.

---

## 📋 TDD Best Practices

### 1. Write the Simplest Test First

Start with the simplest test case:

```python
# Start with this
def test_csv_processor_exists():
    """Test that CSVProcessor class exists"""
    processor = CSVProcessor()
    assert processor is not None

# Then progress to this
def test_csv_processor_reads_file():
    """Test reading a CSV file"""
    processor = CSVProcessor()
    df = processor.read("test.csv")
    assert df is not None
```

### 2. One Test at a Time

Write one test, make it pass, then write the next test.

**❌ Don't do this:**
```python
# Writing 10 tests at once
def test_1(): ...
def test_2(): ...
def test_3(): ...
# ... then implementing everything
```

**✅ Do this:**
```python
# Write test 1 → implement → pass
def test_read_csv(): ...

# Write test 2 → implement → pass
def test_read_csv_with_encoding(): ...

# Write test 3 → implement → pass
def test_read_csv_with_delimiter(): ...
```

### 3. Test Behavior, Not Implementation

**❌ Bad (testing implementation):**
```python
def test_uses_pandas_read_csv():
    """Test that pandas.read_csv is called"""
    # This tests HOW it works, not WHAT it does
    with patch('pandas.read_csv') as mock:
        processor.read("file.csv")
        assert mock.called
```

**✅ Good (testing behavior):**
```python
def test_reads_csv_file():
    """Test that CSV file is read correctly"""
    # This tests WHAT it does
    df = processor.read("test.csv")
    assert len(df) == 3
    assert "name" in df.columns
```

### 4. Use the AAA Pattern

**Arrange - Act - Assert**

```python
def test_data_validator_finds_missing_records():
    # Arrange - Setup test data
    source = pd.DataFrame({"id": [1, 2, 3]})
    target = pd.DataFrame({"id": [1, 2]})
    validator = DataValidator()
    
    # Act - Execute the code under test
    result = validator.find_missing_records(source, target, key_column="id")
    
    # Assert - Verify the outcome
    assert result["missing_count"] == 1
    assert result["missing_ids"] == [3]
```

### 5. Test Names Should Be Descriptive

**❌ Bad:**
```python
def test_validator():
def test_1():
def test_function():
```

**✅ Good:**
```python
def test_data_validator_detects_missing_records():
def test_csv_processor_handles_gzip_compression():
def test_oracle_connector_retries_on_connection_failure():
```

### 6. Keep Tests Independent

Each test should be able to run independently:

**❌ Bad (tests depend on each other):**
```python
user_id = None

def test_create_user():
    global user_id
    user_id = create_user("test")

def test_get_user():
    # Depends on test_create_user running first
    user = get_user(user_id)
    assert user is not None
```

**✅ Good (independent tests):**
```python
def test_create_user():
    user_id = create_user("test")
    assert user_id is not None

def test_get_user():
    # Create its own test data
    user_id = create_user("test")
    user = get_user(user_id)
    assert user is not None
```

### 7. Use Fixtures for Common Setup

```python
# conftest.py
import pytest

@pytest.fixture
def sample_dataframe():
    """Fixture providing a sample DataFrame"""
    return pd.DataFrame({
        "id": [1, 2, 3],
        "name": ["Alice", "Bob", "Charlie"]
    })

@pytest.fixture
def csv_processor():
    """Fixture providing a CSVProcessor instance"""
    return CSVProcessor()

# test_csv_processor.py
def test_read_csv(csv_processor, tmp_path):
    """Test reading CSV file"""
    # Use fixtures
    file_path = tmp_path / "test.csv"
    file_path.write_text("id,name\n1,Alice")
    
    df = csv_processor.read(str(file_path))
    assert len(df) == 1
```

---

## 🧪 Testing Patterns

### Unit Testing

Test individual functions/methods in isolation:

```python
def test_calculate_match_rate():
    """Test KPI calculation logic"""
    calculator = KPICalculator()
    
    result = calculator.calculate_match_rate(
        total_records=100,
        matched_records=95
    )
    
    assert result == 95.0
```

### Integration Testing

Test multiple components working together:

```python
@pytest.mark.integration
async def test_oracle_connector_fetches_data():
    """Test Oracle connector with real database"""
    connector = OracleConnector(test_config)
    
    await connector.connect()
    data = await connector.execute_query("SELECT * FROM test_table")
    await connector.disconnect()
    
    assert len(data) > 0
```

### End-to-End Testing

Test complete user workflows:

```python
# tests/e2e/test_validation_workflow.py
def test_complete_validation_workflow(browser):
    """Test complete validation workflow"""
    # Login
    browser.goto("/login")
    browser.fill("#username", "testuser")
    browser.fill("#password", "password")
    browser.click("#login-button")
    
    # Create validation
    browser.goto("/validations/new")
    browser.upload_file("#source-file", "source.csv")
    browser.upload_file("#target-file", "target.csv")
    browser.click("#submit-button")
    
    # Verify results page
    browser.wait_for_selector("#validation-results")
    assert "Validation Complete" in browser.text_content("#status")
```

---

## 🎭 Mocking and Stubbing

### When to Mock

Mock external dependencies:

```python
@patch('app.genai.claude_client.Anthropic')
def test_root_cause_analyzer_calls_claude_api(mock_anthropic):
    """Test that Claude API is called correctly"""
    # Setup mock
    mock_anthropic.return_value.messages.create.return_value = MockResponse(
        content="Analysis result"
    )
    
    analyzer = RootCauseAnalyzer()
    result = analyzer.analyze(validation_result)
    
    # Verify API was called
    assert mock_anthropic.return_value.messages.create.called
    assert result is not None
```

### When NOT to Mock

Don't mock the code you're testing:

**❌ Bad:**
```python
def test_csv_processor():
    with patch.object(CSVProcessor, 'read') as mock_read:
        mock_read.return_value = pd.DataFrame()
        # This doesn't test anything!
```

**✅ Good:**
```python
def test_csv_processor(tmp_path):
    # Test the actual implementation
    file_path = tmp_path / "test.csv"
    file_path.write_text("col1,col2\n1,2")
    
    processor = CSVProcessor()
    df = processor.read(str(file_path))
    
    assert len(df) == 1
```

---

## 🚀 Running Tests

### Run All Tests
```bash
pytest
```

### Run Specific Test File
```bash
pytest tests/unit/test_csv_processor.py
```

### Run Specific Test
```bash
pytest tests/unit/test_csv_processor.py::test_read_csv
```

### Run with Verbose Output
```bash
pytest -v
```

### Run with Coverage
```bash
pytest --cov=app --cov-report=html
```

### Run Only Unit Tests
```bash
pytest tests/unit/
```

### Run Only Integration Tests
```bash
pytest tests/integration/ -m integration
```

### Watch Mode (Auto-rerun on changes)
```bash
pytest-watch
```

---

## 📊 Code Coverage

### Measuring Coverage

```bash
# Run tests with coverage
pytest --cov=app --cov-report=term-missing

# Generate HTML report
pytest --cov=app --cov-report=html

# Open report
open htmlcov/index.html
```

### Coverage Targets

- **Minimum Overall**: 85%
- **Unit Tests**: 90%+
- **Critical Modules**: 95%+

### What to Cover

✅ **Do cover:**
- Business logic
- Validation rules
- Data transformations
- Error handling
- Edge cases

❌ **Don't obsess over:**
- Simple getters/setters
- Configuration files
- Third-party library code

---

## 🎯 Common TDD Mistakes

### ❌ Mistake 1: Writing Tests After Code

**Wrong:**
```python
# Write implementation first
def validate_data(data):
    # ... implementation
    
# Then write tests
def test_validate_data():
    assert validate_data(...) == ...
```

**Right:**
```python
# Write test first
def test_validate_data():
    validator = DataValidator()
    result = validator.validate(data)
    assert result["status"] == "PASS"

# Then implement
def validate_data(data):
    # Implementation
```

### ❌ Mistake 2: Testing Too Much in One Test

**Wrong:**
```python
def test_everything():
    # Test connection
    # Test query
    # Test validation
    # Test reporting
    # ... 100 assertions
```

**Right:**
```python
def test_connection():
    # Test only connection
    
def test_query_execution():
    # Test only query
    
def test_validation_logic():
    # Test only validation
```

### ❌ Mistake 3: Making Tests Depend on External State

**Wrong:**
```python
def test_get_user():
    # Assumes database has specific user
    user = get_user(123)
    assert user.name == "Alice"
```

**Right:**
```python
def test_get_user(db_session):
    # Create test data
    test_user = User(id=123, name="Alice")
    db_session.add(test_user)
    db_session.commit()
    
    user = get_user(123)
    assert user.name == "Alice"
```

### ❌ Mistake 4: Not Testing Edge Cases

**Missing:**
```python
def test_divide():
    assert divide(10, 2) == 5
```

**Complete:**
```python
def test_divide():
    assert divide(10, 2) == 5

def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        divide(10, 0)

def test_divide_negative_numbers():
    assert divide(-10, 2) == -5

def test_divide_floats():
    assert divide(10.5, 2) == 5.25
```

---

## 🏆 TDD Success Metrics

Track these metrics for the project:

1. **Test-First Adherence**: >90% of code written after tests
2. **Code Coverage**: >85% overall
3. **Test Execution Time**: <5 seconds for unit tests
4. **Bug Detection**: >80% of bugs caught by automated tests
5. **Regression Rate**: Zero regressions in tested code

---

## 📚 Additional Resources

- [Kent Beck - Test Driven Development: By Example](https://www.amazon.com/Test-Driven-Development-Kent-Beck/dp/0321146530)
- [Martin Fowler - TDD](https://martinfowler.com/bliki/TestDrivenDevelopment.html)
- [pytest Documentation](https://docs.pytest.org/)
- [React Testing Library](https://testing-library.com/react)

---

## 🤝 Getting Help

- Ask in #tdd-help Slack channel
- Review [CONTRIBUTING.md](./CONTRIBUTING.md)
- Pair programming sessions available

---

**Remember: Red → Green → Refactor** 🔴 🟢 🔵

**Write the test, watch it fail, make it pass, make it better!**
