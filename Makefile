.PHONY: test lint type duplication audit coverage

test:
	uv run pytest

lint:
	uv run ruff check src tests tools
	uv run ruff format --check src tests tools

type:
	uv run mypy

duplication:
	python3 tools/duplication.py

audit:
	uv run pip-audit

coverage:
	uv run pytest --cov=solarline --cov-fail-under=90
