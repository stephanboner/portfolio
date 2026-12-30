.DEFAULT_GOAL := help

.PHONY: help setup env dependencies up down db-init \
        backend test coverage migrate migrate-test \
        migrate-baseline migration-check logs \
        db-up docker-up docker-down docker-build

help:
	@echo "Available commands:"
	@echo "  make setup           Initialize development environment"
	@echo "  make up              Start Docker services"
	@echo "  make down            Stop Docker services"
	@echo "  make backend         Start FastAPI development server"
	@echo "  make test            Run automated tests"
	@echo "  make coverage        Run tests with coverage"
	@echo "  make migrate         Migrate development database"
	@echo "  make migrate-test    Migrate test database"
	@echo "  make logs            Show Docker logs"
	@echo "  make docker-build    Build backend and frontend images"
	@echo "  make docker-up       Build and start the complete stack"
	@echo "  make docker-down     Stop and remove containers"
	@echo "  make content-validate Check YAML and images locally"
	@echo "  make content-preview  Simulate the import and roll back"
	@echo "  make content-apply    Upload images and commit the import"
	@echo "  make production-setup    Create production importer role"
	@echo "  make production-preview  Preview production import"
	@echo "  make production-apply    Publish production content"

setup:
	$(MAKE) env
	$(MAKE) dependencies
	$(MAKE) db-up
	$(MAKE) db-init
	$(MAKE) migrate
	$(MAKE) migrate-test
	$(MAKE) migrate-baseline
	$(MAKE) test

env:
	@test -f .env || cp .env.example .env

dependencies:
	cd backend && uv sync --locked

up:
	docker compose up -d --wait

down:
	docker compose down

db-init:
	docker compose exec -T postgres sh -ec '\
		for db in portfolio portfolio_test portfolio_baseline; do \
			if [ "$$(psql -U "$$POSTGRES_USER" -d postgres -tAc "SELECT 1 FROM pg_database WHERE datname = '\''$$db'\''")" != "1" ]; then \
				createdb -U "$$POSTGRES_USER" "$$db"; \
			fi; \
		done'

backend:
	cd backend && uv run uvicorn portfolio_backend.main:app --reload

test:
	cd backend && POSTGRES_DB=portfolio_test uv run --group content pytest tests/ -v

coverage:
	cd backend && POSTGRES_DB=portfolio_test uv run --group content pytest tests/ --cov=portfolio_backend --cov-report=term-missing

migrate:
	cd backend && POSTGRES_DB=portfolio uv run alembic upgrade head

migrate-test:
	cd backend && POSTGRES_DB=portfolio_test uv run alembic upgrade head

migrate-baseline:
	cd backend && POSTGRES_DB=portfolio_baseline uv run alembic upgrade head

migration-check:
	cd backend && POSTGRES_DB=portfolio uv run alembic check

logs:
	docker compose logs -f

db-up:
	docker compose up -d --wait postgres

docker-up:
	docker compose up -d --build --wait

docker-down:
	docker compose down

docker-build:
	docker compose build backend frontend


CONTENT_DIR ?= examples/content
CONTENT_CLI = uv run --project backend --group content

.PHONY: content-validate content-preview content-apply

content-validate:
	$(CONTENT_CLI) python -m portfolio_backend.content.cli --content-dir "$(CONTENT_DIR)" --validate

content-preview:
	$(CONTENT_CLI) --env-file .env python -m portfolio_backend.content.cli --content-dir "$(CONTENT_DIR)" --preview

content-apply:
	$(CONTENT_CLI) --env-file .env python -m portfolio_backend.content.cli --content-dir "$(CONTENT_DIR)" --apply


include deploy/production.mk
