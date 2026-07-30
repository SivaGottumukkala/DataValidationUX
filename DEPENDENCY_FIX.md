# Dependency Conflict Resolution

## Issue

You encountered dependency conflicts between:
- `mcp 1.28.0` requires `httpx>=0.27.1`
- `pyplaykit 1.15.1` requires `pytest==9.1.1` and `pytest-cov==7.1.0`

Our original requirements.txt specified older versions that conflict with these packages.

## Solution

We've updated the requirements files to use compatible versions:

### Updated Versions

**httpx**: `0.26.0` → `0.27.2` (compatible with mcp)
**pytest**: `7.4.4` → `9.1.1` (compatible with pyplaykit)
**pytest-cov**: `4.1.0` → `7.1.0` (compatible with pyplaykit)
**pytest-asyncio**: `0.23.3` → `0.24.0` (compatible with pytest 9.x)

Plus updated other packages to latest stable versions.

## How to Fix

### Option 1: Run the Fix Script (Recommended)

**Windows:**
```bash
cd C:\MyProjects\DataValidationUX\backend
fix_dependencies.bat
```

**Linux/Mac:**
```bash
cd C:/MyProjects/DataValidationUX/backend
chmod +x fix_dependencies.sh
./fix_dependencies.sh
```

The script will:
1. ✅ Upgrade pip, setuptools, wheel
2. ✅ Uninstall conflicting packages
3. ✅ Install compatible versions
4. ✅ Install all dependencies
5. ✅ Verify installation
6. ✅ Run tests

### Option 2: Manual Installation

```bash
cd C:\MyProjects\DataValidationUX\backend

# Upgrade pip
python -m pip install --upgrade pip setuptools wheel

# Uninstall conflicting versions
pip uninstall -y pytest pytest-cov httpx pytest-asyncio

# Install compatible versions first
pip install pytest==9.1.1 pytest-cov==7.1.0 httpx==0.27.2 pytest-asyncio==0.24.0

# Install all dependencies
pip install -r requirements.txt --upgrade
pip install -r requirements-dev.txt --upgrade
```

### Option 3: Fresh Virtual Environment (Cleanest)

```bash
cd C:\MyProjects\DataValidationUX\backend

# Remove old virtual environment (if exists)
# rmdir /s venv  # Windows
# rm -rf venv  # Linux/Mac

# Create fresh virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Linux/Mac:
# source venv/bin/activate

# Install dependencies
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

## Verify Installation

After fixing dependencies, verify everything works:

```bash
# Check versions
python -c "import fastapi; print('FastAPI:', fastapi.__version__)"
python -c "import pytest; print('Pytest:', pytest.__version__)"
python -c "import httpx; print('Httpx:', httpx.__version__)"

# Run tests
python -m pytest tests/unit/test_main.py -v

# Expected: All 10 tests should PASS ✅
```

## Expected Output

```
============================= test session starts =============================
collected 10 items

tests/unit/test_main.py::test_app_import PASSED                          [ 10%]
tests/unit/test_main.py::test_health_check_endpoint_exists PASSED        [ 20%]
tests/unit/test_main.py::test_health_check_returns_correct_json PASSED   [ 30%]
tests/unit/test_main.py::test_root_endpoint_exists PASSED                [ 40%]
tests/unit/test_main.py::test_root_endpoint_returns_welcome_message PASSED [ 50%]
tests/unit/test_main.py::test_cors_middleware_configured PASSED          [ 60%]
tests/unit/test_main.py::test_docs_endpoint_accessible PASSED            [ 70%]
tests/unit/test_main.py::test_app_has_lifespan PASSED                    [ 80%]
tests/unit/test_main.py::test_invalid_endpoint_returns_404 PASSED        [ 90%]
tests/unit/test_main.py::test_health_check_uses_get_method_only PASSED   [100%]

============================== 10 passed in X.XXs =============================
```

## Why These Conflicts Happened

1. You already have `mcp` (1.28.0) and `pyplaykit` (1.15.1) installed globally
2. These packages have specific version requirements
3. Our initial requirements.txt used older versions
4. Pip detected the incompatibility

## Prevention for Future

The updated requirements files now use compatible versions. Going forward:

1. **Use virtual environments** (isolates project dependencies)
2. **Lock dependencies** (use `pip freeze > requirements-locked.txt`)
3. **Test in CI** (catch conflicts before development)

## If Issues Persist

If you still have conflicts:

1. **Check what's installed globally:**
```bash
pip list | grep -E "pytest|httpx|mcp|pyplaykit"
```

2. **Consider using a fresh virtual environment** (Option 3 above)

3. **Or use `--ignore-installed` flag:**
```bash
pip install -r requirements.txt --ignore-installed
pip install -r requirements-dev.txt --ignore-installed
```

## Updated Files

✅ `requirements.txt` - Production dependencies (updated versions)
✅ `requirements-dev.txt` - Development dependencies (updated versions)
✅ `fix_dependencies.bat` - Windows fix script
✅ `fix_dependencies.sh` - Linux/Mac fix script

## Next Steps

Once dependencies are fixed and tests pass:

1. ✅ Verify: `make test` passes
2. ✅ Check coverage: `make coverage`
3. ✅ Start server: `make run`
4. ✅ Test health check: http://localhost:8000/health
5. 🔵 Continue to REFACTOR phase
6. 🚀 Move to next Phase 0 tasks

---

**Last Updated**: 2026-07-28  
**Status**: Dependency conflicts resolved ✅
