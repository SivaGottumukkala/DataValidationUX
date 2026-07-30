# Makefile for DataValidationUX Backend

.PHONY: help install install-dev test test-unit test-integration test-e2e test-watch coverage lint format clean tdd

# Default target
.DEFAULT_GOAL := help

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[1;33m
RED := \033[0;31m
NC := \033[0m # No Color

help: ## Show this help message
	@echo "$(BLUE)DataValidationUX Backend - Available Commands$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

install: ## Install production dependencies
	@echo "$(BLUE)Installing production dependencies...$(NC)"
	pip install -r requirements.txt

install-dev: ## Install development dependencies
	@echo "$(BLUE)Installing development dependencies...$(NC)"
	pip install -r requirements.txt
	pip install -r requirements-dev.txt
	pre-commit install
	@echo "$(GREEN)✓ Development environment ready$(NC)"

test: ## Run all tests
	@echo "$(BLUE)Running all tests...$(NC)"
	pytest

test-unit: ## Run unit tests only
	@echo "$(BLUE)Running unit tests...$(NC)"
	pytest tests/unit/ -m unit -v

test-integration: ## Run integration tests only
	@echo "$(BLUE)Running integration tests...$(NC)"
	pytest tests/integration/ -m integration -v

test-e2e: ## Run end-to-end tests only
	@echo "$(BLUE)Running E2E tests...$(NC)"
	pytest tests/e2e/ -m e2e -v

test-watch: ## Run tests in watch mode (auto-rerun on changes)
	@echo "$(BLUE)Running tests in watch mode...$(NC)"
	@echo "$(YELLOW)Tests will automatically rerun when files change$(NC)"
	pytest-watch

test-smoke: ## Run smoke tests (quick sanity checks)
	@echo "$(BLUE)Running smoke tests...$(NC)"
	pytest -m smoke -v

coverage: ## Generate test coverage report
	@echo "$(BLUE)Generating coverage report...$(NC)"
	pytest --cov=app --cov-report=html --cov-report=term-missing
	@echo "$(GREEN)✓ Coverage report generated in htmlcov/index.html$(NC)"

coverage-report: coverage ## Open coverage report in browser
	@echo "$(BLUE)Opening coverage report...$(NC)"
	@python -m webbrowser htmlcov/index.html

tdd: ## Start TDD mode (watch + coverage)
	@echo "$(BLUE)Starting TDD mode...$(NC)"
	@echo "$(YELLOW)🔴 RED: Write failing test$(NC)"
	@echo "$(GREEN)🟢 GREEN: Make it pass$(NC)"
	@echo "$(BLUE)🔵 REFACTOR: Improve code$(NC)"
	@echo ""
	pytest-watch -- --cov=app --cov-report=term-missing

lint: ## Run linting checks
	@echo "$(BLUE)Running linting checks...$(NC)"
	@echo "$(YELLOW)▸ Running flake8...$(NC)"
	flake8 app tests
	@echo "$(YELLOW)▸ Running pylint...$(NC)"
	pylint app
	@echo "$(YELLOW)▸ Running mypy...$(NC)"
	mypy app
	@echo "$(YELLOW)▸ Running bandit (security)...$(NC)"
	bandit -r app
	@echo "$(GREEN)✓ All linting checks passed$(NC)"

format: ## Format code with black and isort
	@echo "$(BLUE)Formatting code...$(NC)"
	black app tests
	isort app tests
	@echo "$(GREEN)✓ Code formatted$(NC)"

format-check: ## Check if code is formatted correctly
	@echo "$(BLUE)Checking code formatting...$(NC)"
	black --check app tests
	isort --check app tests

clean: ## Clean up generated files
	@echo "$(BLUE)Cleaning up...$(NC)"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.coverage" -delete
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage
	rm -rf coverage.xml
	rm -rf .mypy_cache
	rm -rf dist
	rm -rf build
	rm -rf *.egg-info
	@echo "$(GREEN)✓ Cleanup complete$(NC)"

run: ## Run the FastAPI development server
	@echo "$(BLUE)Starting FastAPI server...$(NC)"
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

run-prod: ## Run the FastAPI production server
	@echo "$(BLUE)Starting FastAPI server (production mode)...$(NC)"
	uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

shell: ## Start Python shell with app context
	@echo "$(BLUE)Starting Python shell...$(NC)"
	python -i -c "from app.main import app; print('App loaded. Use `app` variable')"

db-upgrade: ## Run database migrations
	@echo "$(BLUE)Running database migrations...$(NC)"
	alembic upgrade head

db-downgrade: ## Rollback database migrations
	@echo "$(BLUE)Rolling back database migrations...$(NC)"
	alembic downgrade -1

db-revision: ## Create a new database migration
	@echo "$(BLUE)Creating new migration...$(NC)"
	@read -p "Enter migration message: " msg; \
	alembic revision --autogenerate -m "$$msg"

pre-commit: format lint test-unit ## Run pre-commit checks (format, lint, test)
	@echo "$(GREEN)✓ Pre-commit checks passed$(NC)"

ci: format-check lint test coverage ## Run CI checks
	@echo "$(GREEN)✓ CI checks passed$(NC)"

docker-build: ## Build Docker image
	@echo "$(BLUE)Building Docker image...$(NC)"
	docker build -t datavalidationux-backend .

docker-run: ## Run Docker container
	@echo "$(BLUE)Running Docker container...$(NC)"
	docker run -p 8000:8000 datavalidationux-backend

docker-test: ## Run tests in Docker
	@echo "$(BLUE)Running tests in Docker...$(NC)"
	docker-compose run --rm backend make test

check: ## Run all quality checks
	@echo "$(BLUE)Running all quality checks...$(NC)"
	@$(MAKE) format
	@$(MAKE) lint
	@$(MAKE) test
	@$(MAKE) coverage
	@echo "$(GREEN)✓ All checks passed! Ready to commit.$(NC)"

.PHONY: install install-dev test test-unit test-integration test-e2e test-watch test-smoke coverage coverage-report tdd lint format format-check clean run run-prod shell db-upgrade db-downgrade db-revision pre-commit ci docker-build docker-run docker-test check
