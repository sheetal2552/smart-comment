.PHONY: help install dev test clean format lint security migrate shell setup docker-build docker-up docker-down

# Colors for output
CYAN := \033[0;36m
GREEN := \033[0;32m
YELLOW := \033[0;33m
NC := \033[0m

help: ## Show this help message
	@echo "$(CYAN)Cortech Talent Backend - Makefile Commands$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(GREEN)%-20s$(NC) %s\n", $$1, $$2}'

install: ## Install all dependencies
	@echo "$(CYAN)Installing dependencies...$(NC)"
	poetry install --with dev

install-prod: ## Install production dependencies only
	@echo "$(CYAN)Installing production dependencies...$(NC)"
	poetry install --only main,prod

setup: ## Run initial setup (install + migrate + superuser)
	@echo "$(CYAN)Running setup...$(NC)"
	./setup.sh

dev: ## Start development server
	@echo "$(CYAN)Starting development server...$(NC)"
	poetry run python manage.py runserver

shell: ## Open Django shell
	@echo "$(CYAN)Opening Django shell...$(NC)"
	poetry run python manage.py shell

dbshell: ## Open database shell
	@echo "$(CYAN)Opening database shell...$(NC)"
	poetry run python manage.py dbshell

# Database commands
migrate: ## Run database migrations
	@echo "$(CYAN)Running migrations...$(NC)"
	poetry run python manage.py migrate

makemigrations: ## Create new migrations
	@echo "$(CYAN)Creating migrations...$(NC)"
	poetry run python manage.py makemigrations

showmigrations: ## Show migration status
	@echo "$(CYAN)Migration status:$(NC)"
	poetry run python manage.py showmigrations

# Testing
test: ## Run tests
	@echo "$(CYAN)Running tests...$(NC)"
	poetry run pytest

test-cov: ## Run tests with coverage
	@echo "$(CYAN)Running tests with coverage...$(NC)"
	poetry run pytest --cov=apps --cov-report=html --cov-report=term-missing

test-watch: ## Run tests in watch mode
	@echo "$(CYAN)Running tests in watch mode...$(NC)"
	poetry run ptw

# Code quality
format: ## Format code with black and isort
	@echo "$(CYAN)Formatting code...$(NC)"
	poetry run black apps/
	poetry run isort apps/

format-check: ## Check code formatting without making changes
	@echo "$(CYAN)Checking code format...$(NC)"
	poetry run black --check apps/
	poetry run isort --check-only apps/

lint: ## Run all linters
	@echo "$(CYAN)Running linters...$(NC)"
	poetry run flake8 apps/
	poetry run pylint apps/
	poetry run mypy apps/

security: ## Run security checks
	@echo "$(CYAN)Running security checks...$(NC)"
	poetry run bandit -r apps/
	poetry run safety check

pre-commit: ## Run all pre-commit hooks
	@echo "$(CYAN)Running pre-commit hooks...$(NC)"
	poetry run pre-commit run --all-files

# Cleaning
clean: ## Clean up temporary files
	@echo "$(CYAN)Cleaning up...$(NC)"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.mo" -delete
	find . -type f -name "*.so" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf htmlcov/
	rm -rf dist/
	rm -rf build/
	rm -f .coverage
	@echo "$(GREEN)Cleanup complete!$(NC)"

clean-all: clean ## Clean everything including virtualenv
	@echo "$(YELLOW)Removing virtual environment...$(NC)"
	poetry env remove python || true

# Docker commands
docker-build: ## Build Docker images
	@echo "$(CYAN)Building Docker images...$(NC)"
	docker-compose build

docker-up: ## Start Docker containers
	@echo "$(CYAN)Starting Docker containers...$(NC)"
	docker-compose up -d

docker-down: ## Stop Docker containers
	@echo "$(CYAN)Stopping Docker containers...$(NC)"
	docker-compose down

docker-logs: ## View Docker logs
	@echo "$(CYAN)Docker logs:$(NC)"
	docker-compose logs -f

docker-shell: ## Open shell in web container
	@echo "$(CYAN)Opening shell in web container...$(NC)"
	docker-compose exec web bash

docker-migrate: ## Run migrations in Docker
	@echo "$(CYAN)Running migrations in Docker...$(NC)"
	docker-compose exec web poetry run python manage.py migrate

docker-test: ## Run tests in Docker
	@echo "$(CYAN)Running tests in Docker...$(NC)"
	docker-compose exec web poetry run pytest

# Dependencies
update: ## Update dependencies
	@echo "$(CYAN)Updating dependencies...$(NC)"
	poetry update

show-outdated: ## Show outdated packages
	@echo "$(CYAN)Checking for outdated packages...$(NC)"
	poetry show --outdated

export-requirements: ## Export requirements.txt for compatibility
	@echo "$(CYAN)Exporting requirements...$(NC)"
	poetry export -f requirements.txt -o requirements.txt --without-hashes
	poetry export -f requirements.txt -o requirements-dev.txt --with dev --without-hashes

# Utility commands
collectstatic: ## Collect static files
	@echo "$(CYAN)Collecting static files...$(NC)"
	poetry run python manage.py collectstatic --noinput

createsuperuser: ## Create Django superuser
	@echo "$(CYAN)Creating superuser...$(NC)"
	poetry run python manage.py createsuperuser

check: ## Run Django system checks
	@echo "$(CYAN)Running system checks...$(NC)"
	poetry run python manage.py check

check-deploy: ## Run deployment checks
	@echo "$(CYAN)Running deployment checks...$(NC)"
	poetry run python manage.py check --deploy

# Full quality check
qa: format lint security test ## Run all quality checks (format, lint, security, test)
	@echo "$(GREEN)All quality checks passed!$(NC)"

# Development workflow
ready: format lint test ## Prepare code for commit (format, lint, test)
	@echo "$(GREEN)Code is ready for commit!$(NC)"
