# Include from the repository root Makefile.
.PHONY: production-setup production-preview production-apply

production-setup:
	uv run --project backend --group content python deploy/production.py setup

production-preview:
	uv run --project backend --group content python deploy/production.py preview

production-apply:
	uv run --project backend --group content --env-file .env python deploy/production.py apply
