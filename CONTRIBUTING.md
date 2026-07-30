# Contributing to DataValidationUX

Thank you for your interest in contributing to DataValidationUX! This document provides guidelines and instructions for contributing to the project.

## 🧪 Test-Driven Development (TDD)

This project follows **strict TDD practices**. All contributions must follow the Red-Green-Refactor cycle.

### The TDD Workflow

1. **🔴 RED**: Write a failing test first
2. **🟢 GREEN**: Write minimal code to make the test pass
3. **🔵 REFACTOR**: Improve the code while keeping tests green

### TDD Rules

- **Never write production code without a failing test first**
- **Write only enough test code to make a test fail**
- **Write only enough production code to pass the failing test**
- **All tests must pass before committing**
- **Minimum 85% code coverage required**

## 📋 Before You Start

1. Read the [WBS_TDD.md](./WBS_TDD.md) to understand the project structure
2. Read the [TDD_GUIDE.md](./TDD_GUIDE.md) for detailed TDD guidelines
3. Setup your development environment (see below)

## 🛠️ Development Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- Git

### Initial Setup

```bash
# Clone the repository
git clone <repository-url>
cd DataValidationUX

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Frontend setup
cd ../frontend
npm install

# Start services with Docker
docker-compose up -d

# Run tests to verify setup
cd ../backend
make test

cd ../frontend
npm test
```

## 🔀 Branching Strategy

We use **Git Flow**:

- `main` - Production-ready code, always stable
- `develop` - Integration branch for features
- `feature/*` - New features (e.g., `feature/csv-processor`)
- `bugfix/*` - Bug fixes
- `hotfix/*` - Urgent production fixes

### Creating a Feature Branch

```bash
git checkout develop
git pull origin develop
git checkout -b feature/your-feature-name
```

## 📝 Commit Message Convention

We follow **Conventional Commits**:

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `test`: Adding or updating tests
- `refactor`: Code refactoring
- `docs`: Documentation changes
- `style`: Code style changes (formatting)
- `perf`: Performance improvements
- `chore`: Maintenance tasks

### Examples

```
feat(csv-processor): add support for gzip compressed files

- Implemented gzip decompression
- Added tests for compressed file handling
- Updated documentation

Closes #123

test(data-validator): add edge case tests for null handling

refactor(oracle-connector): improve connection pooling logic
```

## 🧪 Writing Tests

### Test Structure

Follow the **AAA pattern**:

```python
def test_something():
    # Arrange - Setup test data
    data = {"key": "value"}
    
    # Act - Execute the code under test
    result = function_under_test(data)
    
    # Assert - Verify the outcome
    assert result == expected_value
```

### Test Naming Convention

```python
# Good
def test_csv_processor_reads_file_successfully()
def test_validator_detects_missing_records()
def test_oracle_connector_handles_connection_failure()

# Bad
def test1()
def test_function()
def test_it_works()
```

### Test File Organization

```
tests/
├── unit/
│   └── test_<module_name>.py
├── integration/
│   └── test_<feature_name>.py
├── e2e/
│   └── test_<user_flow>.py
└── fixtures/
    └── sample_data.csv
```

## 📤 Pull Request Process

### Before Submitting PR

1. **Write tests first** (Red phase)
2. **Implement feature** (Green phase)
3. **Refactor code** (Blue phase)
4. **Run all tests**: `make test`
5. **Check coverage**: `make coverage` (must be ≥85%)
6. **Run linting**: `make lint`
7. **Update documentation** if needed

### PR Checklist

- [ ] Tests written before implementation (TDD)
- [ ] All tests pass locally
- [ ] Code coverage ≥85%
- [ ] No linting errors
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] Commit messages follow convention
- [ ] Branch up to date with develop

### Creating a PR

```bash
# Ensure all tests pass
make test

# Push your branch
git push origin feature/your-feature-name
```

Create PR on GitHub/GitLab with:

**Title**: `feat(scope): brief description`

**Description Template**:
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] New feature
- [ ] Bug fix
- [ ] Breaking change
- [ ] Documentation update

## TDD Process Followed
- [x] Tests written first (Red)
- [x] Implementation (Green)
- [x] Refactoring (Blue)

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] E2E tests added/updated
- [ ] All tests pass locally
- [ ] Code coverage ≥85%

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No new warnings
- [ ] CHANGELOG.md updated
```

## 🔍 Code Review Guidelines

### As a Reviewer

- Verify TDD was followed (tests exist and were written first)
- Check test coverage (≥85%)
- Ensure tests are meaningful, not just for coverage
- Verify code is readable and maintainable
- Check for security vulnerabilities
- Ensure documentation is updated

### As an Author

- Respond to all comments
- Make requested changes
- Re-run tests after changes
- Mark conversations as resolved
- Request re-review after updates

## 🚨 Pre-commit Hooks

We use pre-commit hooks to ensure quality:

```bash
# Install pre-commit
pip install pre-commit

# Install hooks
pre-commit install
```

Hooks will automatically:
- Run tests
- Check code formatting
- Run linting
- Check for secrets
- Verify commit message format

## 📊 Code Quality Standards

### Python

- **Style Guide**: PEP 8
- **Formatter**: Black
- **Linter**: Flake8, Pylint
- **Type Checking**: MyPy
- **Docstrings**: Google style

### TypeScript/JavaScript

- **Style Guide**: Airbnb
- **Formatter**: Prettier
- **Linter**: ESLint
- **Type Checking**: TypeScript strict mode

## 🐛 Reporting Bugs

Use GitHub Issues with the bug template:

**Title**: `bug: brief description`

**Content**:
```markdown
## Description
Clear description of the bug

## Steps to Reproduce
1. Step 1
2. Step 2
3. Step 3

## Expected Behavior
What should happen

## Actual Behavior
What actually happens

## Environment
- OS: Windows 11
- Python: 3.11
- Node: 18.0
- Browser: Chrome 120

## Screenshots
If applicable

## Additional Context
Any other relevant information
```

## 💡 Suggesting Features

Use GitHub Issues with the feature template:

**Title**: `feat: brief description`

**Content**:
```markdown
## Problem Statement
What problem does this solve?

## Proposed Solution
How should we solve it?

## Alternatives Considered
What other approaches did you consider?

## Additional Context
Any other relevant information
```

## 📚 Resources

- [WBS_TDD.md](./WBS_TDD.md) - Complete work breakdown
- [TDD_GUIDE.md](./TDD_GUIDE.md) - Detailed TDD guidelines
- [ARCHITECTURE.md](./ARCHITECTURE.md) - System architecture
- [API_DOCUMENTATION.md](./API_DOCUMENTATION.md) - API reference

## 🙏 Thank You!

Your contributions make DataValidationUX better for everyone. Thank you for following our TDD practices and maintaining high code quality!

## 📞 Getting Help

- GitHub Discussions for questions
- Slack channel: #datavalidationux
- Email: dev@datavalidationux.com

---

**Remember: Test First, Code Second, Refactor Third** 🔴 🟢 🔵
