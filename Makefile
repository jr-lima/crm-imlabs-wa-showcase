.PHONY: help install check-connections daily-report list-stages find-lead sync-leads process-tags test lint typecheck clean

help:
	@echo "CRM iLabs + WhatsApp - Available commands:"
	@echo "  make install           - Install dependencies"
	@echo "  make check-connections - Test CRM and Evolution API connections"
	@echo "  make daily-report      - Generate daily report"
	@echo "  make list-stages       - List CRM pipeline stages"
	@echo "  make find-lead PHONE=84999999999 - Find lead by phone"
	@echo "  make sync-leads        - Sync leads CRM to WhatsApp"
	@echo "  make process-tags      - Process lead classification tags"
	@echo "  make test              - Run tests"
	@echo "  make lint              - Run ruff linter"
	@echo "  make typecheck         - Run mypy type checker"
	@echo "  make clean             - Remove cache and build artifacts"

install:
	pip install -r requirements.txt

check-connections:
	python -m scripts.workflows check-connections

daily-report:
	python -m scripts.workflows daily-report

list-stages:
	python -m scripts.workflows list-stages

find-lead:
	python -m scripts.workflows find-lead --phone=$(PHONE)

sync-leads:
	python -m scripts.sync_engine sync-leads

process-tags:
	python -m scripts.sync_engine process-tags

test:
	pytest -v

lint:
	ruff check scripts/

typecheck:
	mypy scripts/

clean:
	rm -rf __pycache__ .pytest_cache .coverage htmlcov dist build *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
