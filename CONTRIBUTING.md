# Contributing to demand-ts-generators

Thank you for your interest in contributing to this project!

## Development Setup

### Prerequisites

- Python 3.9 or higher
- [uv](https://github.com/astral-sh/uv) package manager

### Setting up the Development Environment

1. Clone the repository:

```bash
git clone https://github.com/mkk-phd-work/demand-ts-generators.git
cd demand-ts-generators
```

2. Install uv if you haven't already:

```bash
pip install uv
```

3. Create a virtual environment and install dependencies:

```bash
# Install all dependencies (dev + notebooks)
uv sync --all-extras

# Or install specific groups
uv sync --extra dev        # Development only
uv sync --extra notebooks  # Notebooks only
```

This will install all dependencies including development dependencies (pytest, ruff, mypy, etc.) and notebook dependencies (jupyter, matplotlib, seaborn).

### Working with Notebooks

To run and edit the Jupyter notebooks:

```bash
# Make sure notebook dependencies are installed
uv sync --extra notebooks

# Start Jupyter notebook server
uv run jupyter notebook

# Or start JupyterLab
uv run jupyter lab
```

The notebooks are located in the `notebooks/` directory.

## Building the Project

To build the package:

```bash
uv build
```

This will create wheel and source distributions in the `dist/` directory.

## Running Tests

### Run all tests:

```bash
uv run pytest tests/
```

### Run tests with coverage:

```bash
uv run pytest tests/ --cov=demand_ts_generators --cov-report=term
```

### Run specific test file:

```bash
uv run pytest tests/test_single_series.py -v
```

## Code Quality

### Linting

We use [ruff](https://github.com/astral-sh/ruff) for linting:

```bash
uv run ruff check src/ tests/
```

To automatically fix issues:

```bash
uv run ruff check --fix src/ tests/
```

### Type Checking

We use mypy for type checking:

```bash
uv run mypy src/
```

### Formatting

Ruff also handles formatting:

```bash
uv run ruff format src/ tests/
```

## Project Structure

```
demand-ts-generators/
├── src/
│   └── demand_ts_generators/
│       ├── __init__.py           # Package exports
│       ├── base.py               # Base generator class
│       ├── single_series.py      # Single series generator
│       ├── multi_series_independent.py
│       ├── multi_series_dependent.py
│       └── hierarchical.py       # Hierarchical generator
├── tests/
│   ├── __init__.py
│   ├── test_base.py
│   ├── test_single_series.py
│   ├── test_multi_series_independent.py
│   ├── test_multi_series_dependent.py
│   └── test_hierarchical.py
├── .github/
│   └── workflows/
│       ├── ci.yml                # CI workflow
│       └── release.yml           # Release workflow
├── docs/
│   └── ARCHITECTURE.md           # Architecture documentation
├── pyproject.toml                # Project metadata and dependencies
├── README.md
└── CONTRIBUTING.md
```

## Making Changes

1. Create a new branch for your feature or bugfix:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Make your changes and ensure tests pass:
   ```bash
   uv run pytest tests/
   ```

3. Ensure code quality:
   ```bash
   uv run ruff check src/ tests/
   uv run mypy src/
   ```

4. Commit your changes with a descriptive message:
   ```bash
   git commit -m "Add feature: description"
   ```

5. Push to your fork and create a pull request.

## Adding New Generators

When adding a new generator:

1. Create a new file in `src/demand_ts_generators/`
2. Inherit from `BaseGenerator` 
3. Implement the `generate()` method
4. Add the generator to `__init__.py` exports
5. Create corresponding test file in `tests/`
6. Update documentation in README.md

## Release Process

Releases are automated via GitHub Actions:

1. Update version in `pyproject.toml`
2. Create a new tag: `git tag v0.1.0`
3. Push the tag: `git push origin v0.1.0`
4. GitHub Actions will automatically:
   - Run tests
   - Build the package
   - Create a GitHub release
   - Upload distribution files

## Questions?

Feel free to open an issue for questions or discussions about contributing.