#!/bin/bash

echo "========================================"
echo "DataValidationUX - Dependency Fix"
echo "========================================"
echo ""

echo "Upgrading pip, setuptools, and wheel..."
python -m pip install --upgrade pip setuptools wheel

echo ""
echo "Uninstalling conflicting packages..."
pip uninstall -y pytest pytest-cov httpx pytest-asyncio

echo ""
echo "Installing compatible versions..."
pip install pytest==9.1.1 pytest-cov==7.1.0 httpx==0.27.2 pytest-asyncio==0.24.0

echo ""
echo "Installing production dependencies..."
pip install -r requirements.txt --upgrade

echo ""
echo "Installing development dependencies..."
pip install -r requirements-dev.txt --upgrade

echo ""
echo "========================================"
echo "Dependency installation complete!"
echo "========================================"
echo ""

echo "Verifying installation..."
python -c "import fastapi; import pytest; import httpx; print('✓ FastAPI version:', fastapi.__version__); print('✓ Pytest version:', pytest.__version__); print('✓ Httpx version:', httpx.__version__)"

echo ""
echo "Running tests..."
python -m pytest tests/unit/test_main.py -v
