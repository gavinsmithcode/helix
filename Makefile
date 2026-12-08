# Helix developer commands. Run `make` or `make help` to list them.

COMPOSE := docker compose --env-file .env -f infra/docker-compose.yml

.DEFAULT_GOAL := help
.PHONY: help setup env install up down restart ps logs nuke \
        lint format typecheck test test-integration check clean

help: ## Show this list
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

# ---------------------------------------------------------------- setup
setup: env install ## First-time setup: .env, Python environment, git hooks

env: ## Create .env from .env.example if it does not exist
	@test -f .env || (cp .env.example .env && echo "Created .env from .env.example")

install: ## Install Python and the dev tools and the git hooks
	uv sync --all-groups
	uv run pre-commit install

# ---------------------------------------------------------------- infrastructure
up: env ## Start Redpanda, Console, TimescaleDB and Redis, and wait until healthy
	$(COMPOSE) up -d --wait
	@echo ""
	@echo "  Redpanda (Kafka) localhost:19092   Console  http://localhost:8080"
	@echo "  TimescaleDB      localhost:5432    Redis    localhost:6379"

down: ## Stop the services (data is kept)
	$(COMPOSE) down

restart: down up ## Restart the services

ps: ## Show service status
	$(COMPOSE) ps

logs: ## Follow service logs (Ctrl+C to stop)
	$(COMPOSE) logs -f

nuke: ## Stop the services AND delete their data
	$(COMPOSE) down -v

# ---------------------------------------------------------------- quality
lint: ## Lint with ruff
	uv run ruff check .

format: ## Format and auto-fix with ruff
	uv run ruff format .
	uv run ruff check --fix .

typecheck: ## Type-check with mypy (strict)
	uv run mypy

test: ## Run unit tests with coverage
	uv run pytest -m "not integration" --cov=helix_core --cov-report=term-missing

test-integration: ## Run integration tests (needs `make up`)
	uv run pytest -m integration

check: lint typecheck test ## Everything CI runs: lint, types, unit tests

clean: ## Remove caches and build artefacts
	rm -rf .pytest_cache .mypy_cache .ruff_cache .coverage htmlcov dist build
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
