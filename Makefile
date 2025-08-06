.PHONY: help install install-dev test lint format type-check clean run sync

# Default target
help:
	@echo "Available commands:"
	@echo "  sync         Sync dependencies (uv sync)"
	@echo "  install      Install the package"
	@echo "  install-dev  Install in development mode with dev dependencies"
	@echo "  test         Run tests"
	@echo "  lint         Run linting (ruff)"
	@echo "  format       Format code (ruff)"
	@echo "  type-check   Run type checking (mypy)"
	@echo "  clean        Clean build artifacts"
	@echo "  run          Run the CLI application"

# Dependency management
sync:
	uv sync

# Installation (fallback for non-uv environments)
install:
	uv pip install .

install-dev:
	uv pip install -e ".[dev]"

# Testing
test:
	uv run --extra dev pytest tests/ -v

# Code quality
lint:
	uv run --extra dev ruff check src/ tests/

format:
	uv run --extra dev ruff format src/ tests/
	uv run --extra dev ruff check --fix src/ tests/

type-check:
	uv run --extra dev mypy src/

# Cleanup
clean:
	rm -rf .uv_cache/
	find . -type d -name __pycache__ -delete
	find . -type f -name "*.pyc" -delete

# Development
run:
	uv run -m src.braintrust_trueskill.main

# Quick development setup
setup: sync
	@echo "Development environment setup complete!"
	@echo "Run 'make run' to test the CLI"