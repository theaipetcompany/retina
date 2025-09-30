# =============================================================================
# Retina Computer Vision API - Development Makefile
# Provides convenient commands for development workflow
# =============================================================================

.PHONY: help setup build start stop logs test health status cleanup

# Default target
help: ## Show this help message
	@echo "Retina Computer Vision API - Development Commands"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

# Development environment setup
setup: ## Set up development environment
	@echo "Setting up development environment..."
	docker/dev-setup.sh setup

# Build Docker images
build: ## Build Docker images for development
	@echo "Building Docker images..."
	docker/dev-setup.sh build

# Start development environment
start: ## Start development environment
	@echo "Starting development environment..."
	docker/dev-setup.sh start

# Stop development environment
stop: ## Stop development environment
	@echo "Stopping development environment..."
	docker/dev-setup.sh stop

# View logs
logs: ## View application logs
	@echo "Viewing logs..."
	docker/dev-setup.sh logs

# Run tests
test: ## Run tests in container
	@echo "Running tests..."
	docker/dev-setup.sh test

# Health check
health: ## Run health check
	@echo "Running health check..."
	docker/dev-setup.sh health

# Show status
status: ## Show environment status
	@echo "Environment status:"
	docker/dev-setup.sh status

# Clean up
cleanup: ## Clean up containers and volumes
	@echo "Cleaning up..."
	docker/dev-setup.sh cleanup

# Quick development cycle
dev: build start ## Build and start development environment

# Quick test cycle
test-all: test health ## Run tests and health check

# Production deployment (requires .env file)
deploy-prod: ## Deploy to production (requires .env configuration)
	@echo "Deploying to production..."
	docker-compose -f docker-compose.prod.yml --env-file docker/env.production up -d

# Stop production deployment
stop-prod: ## Stop production deployment
	@echo "Stopping production deployment..."
	docker-compose -f docker-compose.prod.yml down

# Development with camera support
dev-camera: ## Start development with camera support
	@echo "Starting development with camera..."
	@CAMERA_DEVICE=/dev/video0 docker-compose -f docker-compose.dev.yml up -d

# Install dependencies locally (for development outside Docker)
install-local: ## Install Python dependencies locally
	@echo "Installing Python dependencies locally..."
	pip install -r requirements.txt

# Run locally (requires local installation)
run-local: ## Run server locally (requires local setup)
	@echo "Running server locally..."
	python run_server.py

# Run tests locally
test-local: ## Run tests locally
	@echo "Running tests locally..."
	pytest

# Format code (requires black installation)
format: ## Format Python code with black
	@echo "Formatting code..."
	black .

# Lint code (requires flake8 installation)
lint: ## Lint Python code with flake8
	@echo "Linting code..."
	flake8 .

# Type check (requires mypy installation)
type-check: ## Type check with mypy
	@echo "Type checking..."
	mypy .

# Code quality check
quality: lint type-check ## Run linting and type checking

# Full development cycle
full-dev: setup build start ## Complete development setup and start
