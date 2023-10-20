.PHONY: test lint type duplication audit coverage

test:
	pytest

lint:
	ruff check src tests tools
	ruff format --check src tests tools

type:
	mypy

duplication:
	python3 tools/duplication.py

audit:
	pip-audit

coverage:
	pytest --cov=solarline --cov-fail-under=98
