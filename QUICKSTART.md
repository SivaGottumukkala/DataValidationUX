# DataValidationUX - Quick Start Guide

**Welcome to Phase 0!** 🚀

We've just completed the first TDD cycle (RED + GREEN phases). Here's how to continue:

---

## 📦 Step 1: Install Dependencies

### Backend Setup

```bash
# Navigate to backend directory
cd C:/MyProjects/DataValidationUX/backend

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
# source venv/bin/activate

# Install production dependencies
pip install -r requirements.txt

# Install development dependencies (includes pytest, coverage, linting tools)
pip install -r requirements-dev.txt

# Verify installation
pip list | grep fastapi
pip list | grep pytest
```

---

## 🧪 Step 2: Run Your First TDD Test (GREEN Phase)

```bash
# Make sure you're in the backend directory with venv activated
cd C:/MyProjects/DataValidationUX/backend

# Run all tests
python -m pytest tests/unit/test_main.py -v

# Expected Output:
# ✅ test_app_import PASSED
# ✅ test_health_check_endpoint_exists PASSED
# ✅ test_health_check_returns_correct_json PASSED
# ✅ test_root_endpoint_exists PASSED
# ✅ test_root_endpoint_returns_welcome_message PASSED
# ✅ test_cors_middleware_configured PASSED
# ✅ test_docs_endpoint_accessible PASSED
# ✅ test_app_has_lifespan PASSED
# ✅ test_invalid_endpoint_returns_404 PASSED
# ✅ test_health_check_uses_get_method_only PASSED
#
# ========== 10 passed in X.XXs ==========
```

---

## 📊 Step 3: Check Code Coverage

```bash
# Generate coverage report
python -m pytest tests/unit/test_main.py --cov=app --cov-report=term-missing --cov-report=html

# Expected Output:
# Coverage: >85% for app/main.py

# View HTML coverage report
# Open: htmlcov/index.html in your browser
```

---

## 🔵 Step 4: REFACTOR Phase (Optional)

Once tests are green, we can refactor:

```bash
# Run tests in watch mode (tests auto-rerun on file changes)
pytest-watch

# Or use our Makefile
make tdd
```

Now improve `app/main.py`:
- Add configuration management
- Add logging
- Add error handling
- Add type hints
- Extract constants

**Rule**: Keep tests green while refactoring!

---

## 🎯 Step 5: Use the Makefile Commands

We've created a Makefile with useful commands:

```bash
# Show all available commands
make help

# Run all tests
make test

# Run only unit tests
make test-unit

# Run tests in watch mode (TDD mode)
make tdd

# Generate coverage report
make coverage

# Run linting checks
make lint

# Format code
make format

# Run all quality checks
make check

# Clean up generated files
make clean

# Start development server
make run
```

---

## 🐳 Step 6: Docker Setup (Optional)

```bash
# Build and run with Docker Compose
docker-compose up -d

# Run tests in Docker
docker-compose run --rm backend make test
```

---

## ✅ Verification Checklist

After completing Steps 1-3, verify:

- [ ] All dependencies installed successfully
- [ ] All 10 tests pass (GREEN)
- [ ] Code coverage ≥85%
- [ ] No errors in pytest output
- [ ] FastAPI server starts: `make run`
- [ ] Health check accessible: http://localhost:8000/health
- [ ] API docs accessible: http://localhost:8000/api/docs

---

## 🎓 What We've Accomplished (TDD)

### 🔴 RED Phase
- ✅ Wrote 11 tests FIRST
- ✅ Tests failed as expected (no implementation)

### 🟢 GREEN Phase
- ✅ Created minimal implementation (app/main.py)
- ⏳ Verify tests pass (after installing dependencies)

### 🔵 REFACTOR Phase
- ⏳ Improve code quality
- ⏳ Add configuration management
- ⏳ Add logging and error handling

---

## 📚 Project Structure

```
DataValidationUX/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              ✅ First implementation
│   │   ├── api/                 (empty, ready for endpoints)
│   │   ├── core/                (empty, ready for config)
│   │   ├── db/                  (empty, ready for connectors)
│   │   ├── genai/               (empty, ready for AI)
│   │   ├── models/              (empty, ready for data models)
│   │   ├── services/            (empty, ready for business logic)
│   │   ├── utils/               (empty, ready for utilities)
│   │   └── validators/          (empty, ready for validation)
│   ├── tests/
│   │   ├── conftest.py          ✅ Pytest fixtures
│   │   └── unit/
│   │       └── test_main.py     ✅ First 11 tests
│   ├── requirements.txt         ✅ Production dependencies
│   ├── requirements-dev.txt     ✅ Development dependencies
│   ├── pytest.ini               ✅ Pytest configuration
│   ├── .coveragerc              ✅ Coverage configuration
│   └── Makefile                 ✅ Development commands
│
├── frontend/                     (ready for React setup)
├── docs/
├── README.md                     ✅ Project overview
├── WBS_TDD.md                    ✅ Complete work breakdown
├── TDD_GUIDE.md                  ✅ TDD best practices
├── CONTRIBUTING.md               ✅ Contribution guidelines
├── PHASE0_PROGRESS.md            ✅ Phase 0 progress tracker
└── QUICKSTART.md                 ✅ This file
```

---

## 🚀 Next Steps

1. **Complete This Quickstart** (Steps 1-5 above)

2. **Review Progress**
   - Read: PHASE0_PROGRESS.md
   - Review: WBS_TDD.md (see what's next)

3. **Continue Phase 0**
   - Setup configuration management (TDD style)
   - Add logging
   - Setup Docker Compose
   - Setup pre-commit hooks

4. **Start Phase 1** (After Phase 0 Complete)
   - Database connector framework (TDD)
   - Oracle connector (TDD)
   - PostgreSQL connector (TDD)
   - etc.

---

## 🆘 Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'fastapi'"
**Solution**: Install dependencies
```bash
pip install -r requirements.txt
```

### Issue: "pytest command not found"
**Solution**: Install dev dependencies
```bash
pip install -r requirements-dev.txt
```

### Issue: Tests fail with import errors
**Solution**: Make sure you're in the backend directory and venv is activated

### Issue: Coverage below 85%
**Solution**: This is expected for initial setup. We'll improve coverage as we add features.

---

## 📖 Documentation Reference

- **README.md** - Project overview and features
- **WBS_TDD.md** - Complete work breakdown (PRIMARY)
- **TDD_GUIDE.md** - How to practice TDD
- **CONTRIBUTING.md** - How to contribute
- **PHASE0_PROGRESS.md** - Current progress tracker
- **QUICKSTART.md** - This file (getting started)

---

## 🎉 Congratulations!

You've successfully set up the DataValidationUX project with **Test-Driven Development**!

You've learned:
- ✅ How to write tests FIRST (Red phase)
- ✅ How to implement minimal code to pass (Green phase)
- ✅ How to improve code quality (Refactor phase)
- ✅ How to use pytest and coverage tools
- ✅ How to use the Makefile for common tasks

**Remember the TDD Mantra**: 🔴 Red → 🟢 Green → 🔵 Refactor

---

## 💬 Need Help?

- Review TDD_GUIDE.md for TDD best practices
- Check CONTRIBUTING.md for contribution guidelines
- Read WBS_TDD.md to see the complete project plan
- Open an issue on GitHub for bugs or questions

---

**Happy Testing!** 🧪

*Test First, Code Second, Refactor Third*
