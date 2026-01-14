# Smart Comments App - Makefile for common tasks

.PHONY: help setup run test clean docker-up docker-down docker-reset migrate sample-data

help: ## Show this help message
	@echo "Smart Comments App - Available commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Docker Commands
docker-up: ## Start all services with Docker Compose
	docker-compose up -d
	@echo "✅ Services started! Waiting for database..."
	@sleep 5
	@echo "Running migrations..."
	docker-compose exec backend python manage.py migrate
	@echo "✨ Done! Access at http://localhost:3000"

docker-down: ## Stop all Docker services
	docker-compose down

docker-reset: ## Reset all Docker containers and volumes
	docker-compose down -v
	docker-compose up -d
	@sleep 5
	docker-compose exec backend python manage.py migrate

docker-logs: ## View Docker logs
	docker-compose logs -f

# Database Commands
migrate: ## Run database migrations
	cd backend && python manage.py migrate

makemigrations: ## Create new migrations
	cd backend && python manage.py makemigrations

sample-data: ## Create sample blog posts and comments
	cd backend && python init_sample_data.py

# Development Commands
start-local: ## Start local development servers (without Docker)
	./start-local.sh

run-backend: ## Run Django development server only
	cd backend && source venv/bin/activate && python manage.py runserver

run-frontend: ## Run React development server only
	cd frontend && npm run dev

# Testing Commands
test-backend: ## Run backend tests
	cd backend && pytest --cov=apps --cov-report=term-missing

test-backend-verbose: ## Run backend tests with verbose output
	cd backend && pytest -vv

test-frontend: ## Run frontend checks (lint + type-check)
	cd frontend && npm run lint && npm run type-check

test-all: test-backend test-frontend ## Run all tests

# Code Quality
lint-backend: ## Run backend linter
	cd backend && black . && isort .

lint-frontend: ## Run frontend linter
	cd frontend && npm run lint:fix

format: lint-backend lint-frontend ## Format all code

# Setup Commands
setup-backend: ## Setup backend (install dependencies)
	cd backend && pip install -r requirements/base.txt

setup-frontend: ## Setup frontend (install dependencies)
	cd frontend && npm install

setup: setup-backend setup-frontend ## Setup both backend and frontend

# Cleanup Commands
clean-backend: ## Clean backend cache and bytecode
	find backend -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find backend -type f -name "*.pyc" -delete
	find backend -type f -name "*.pyo" -delete

clean-frontend: ## Clean frontend build artifacts
	cd frontend && rm -rf dist node_modules/.cache

clean: clean-backend clean-frontend ## Clean all build artifacts

# Database Admin
superuser: ## Create Django superuser
	cd backend && python manage.py createsuperuser

shell: ## Open Django shell
	cd backend && python manage.py shell

dbshell: ## Open database shell
	cd backend && python manage.py dbshell

# Production Build
build-frontend: ## Build frontend for production
	cd frontend && npm run build

build-backend: ## Build backend Docker image
	docker build -t smart-comments-backend:latest ./backend

build: build-backend build-frontend ## Build both backend and frontend

# CI/CD
ci: test-all ## Run CI checks (tests and linting)
	@echo "✅ All CI checks passed!"
