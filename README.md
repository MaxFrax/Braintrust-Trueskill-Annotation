# Braintrust TrueSkill

A TrueSkill implementation for Braintrust.

## Installation

### With uv (recommended)

```bash
# Sync dependencies (creates virtual environment automatically)
uv sync

# Run commands
uv run braintrust-trueskill hello
```

### Traditional pip installation

```bash
pip install -e .
# or for development
pip install -e ".[dev]"
```

### Using the Makefile

```bash
make sync    # Uses uv sync
# or
make install-dev  # Uses pip
```

## Usage

After installation, you can use the CLI:

```bash
# Say hello
braintrust-trueskill hello

# Say hello to someone specific
braintrust-trueskill hello --name "Alice"

# Show version
braintrust-trueskill version
```

## Development

### Project Structure

The project uses a `src/` layout structure:

```
braintrust_trueskill/
├── src/
│   └── braintrust_trueskill/
│       ├── __init__.py
│       └── main.py
├── tests/
│   ├── __init__.py
│   └── test_main.py
├── Makefile
├── pyproject.toml
└── README.md
```

### Development Commands

Use the Makefile for common development tasks:

```bash
# Sync dependencies (recommended)
make sync

# Run tests
make test

# Format code
make format

# Run linting
make lint

# Type checking
make type-check

# Build package
make build

# Clean build artifacts
make clean

# Run the CLI directly
make run
```

### Tools Configuration

- **Ruff**: Code formatting and linting
- **MyPy**: Type checking
- **Pytest**: Testing framework
- **Build**: Package building
- **Twine**: Package publishing

All tools are configured in `pyproject.toml` with sensible defaults.
