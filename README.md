# demand-ts-generators

A Python library for generating synthetic time series data for demand forecasting problems.

[![CI](https://github.com/mkk-phd-work/demand-ts-generators/actions/workflows/ci.yml/badge.svg)](https://github.com/mkk-phd-work/demand-ts-generators/actions/workflows/ci.yml)
[![codecov](https://codecov.io/gh/mkk-phd-work/demand-ts-generators/branch/main/graph/badge.svg)](https://codecov.io/gh/mkk-phd-work/demand-ts-generators)

## Overview

This library provides a set of generators for creating synthetic demand time series data with various patterns and structures:

- **Single Series**: Generate individual time series with customizable patterns
- **Multi-Series Independent**: Generate multiple independent time series
- **Multi-Series Dependent**: Generate time series with dependencies between them
- **Hierarchical Grouped**: Generate hierarchical time series with aggregation relationships
- **Exogenous Factors**: Generate external factors that can affect demand (promotions, holidays, weather, economic indicators)

## Installation

### Using uv (recommended)

```bash
uv pip install demand-ts-generators
```

### Using pip

```bash
pip install demand-ts-generators
```

## Quick Start

### Single Series Generation

```python
from demand_ts_generators import SingleSeriesGenerator

# Create a generator
generator = SingleSeriesGenerator(seed=42, length=365, freq='D')

# Generate data
data = generator.generate()
print(data.head())
```

### Multi-Series Independent Generation

```python
from demand_ts_generators import MultiSeriesIndependentGenerator

# Create a generator for 5 independent series
generator = MultiSeriesIndependentGenerator(
    seed=42,
    num_series=5,
    length=365,
    freq='D'
)

# Generate data
data = generator.generate()
print(data.head())
```

### Multi-Series with Dependencies

```python
from demand_ts_generators import MultiSeriesDependentGenerator

# Define dependencies between series
dependencies = [
    ('series_0', 'series_1'),  # series_1 depends on series_0
    ('series_0', 'series_2'),  # series_2 depends on series_0
]

generator = MultiSeriesDependentGenerator(
    seed=42,
    num_series=5,
    length=365,
    dependencies=dependencies
)

data = generator.generate()
```

### Hierarchical Grouped Series

```python
from demand_ts_generators import HierarchicalGroupedGenerator

# Create hierarchical data (e.g., region -> store -> product)
generator = HierarchicalGroupedGenerator(
    seed=42,
    hierarchy_levels=['region', 'store', 'product'],
    num_nodes_per_level=[3, 5, 10],
    length=365,
    aggregation_consistent=True
)


data = generator.generate()
```

### Exogenous Factors Generation

```python
from demand_ts_generators import ExogenousFactorsGenerator

# Generate exogenous factors that can affect demand
exog_gen = ExogenousFactorsGenerator(
    seed=42,
    length=365,
    factor_types=['promotion', 'holiday', 'temperature', 'economic_index']
)

exog_factors = exog_gen.generate()
print(exog_factors.head())
```

### Single Series with Exogenous Factors

```python
from demand_ts_generators import SingleSeriesGenerator, ExogenousFactorsGenerator

# Generate exogenous factors
exog_gen = ExogenousFactorsGenerator(seed=42, length=365)
exog_factors = exog_gen.generate()

# Generate demand series influenced by exogenous factors
generator = SingleSeriesGenerator(seed=42, length=365)
data = generator.generate(
    exogenous_factors=exog_factors,
    exog_weights={'promotion': 1.5, 'holiday': 1.2, 'temperature': 0.3}
)
```

## Examples

### Python Scripts

See the [examples/](examples/) directory for usage examples:
- `basic_usage.py` - Demonstrates all generator types

Run the examples with:
```bash
uv run python examples/basic_usage.py
```

### Jupyter Notebooks

Interactive notebooks are available in the [notebooks/](notebooks/) directory:
- `01_getting_started.ipynb` - Introduction and basic usage
- `02_advanced_usage.ipynb` - Hierarchical series, dependencies, and scenarios

To use the notebooks:
```bash
# Install notebook dependencies
uv sync --extra notebooks

# Start Jupyter
uv run jupyter notebook
```

See [notebooks/README.md](notebooks/README.md) for more details.

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup and guidelines.

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for details on the library's design and abstractions.

## Inspiration

This library is inspired by [Nike-Inc/timeseries-generator](https://github.com/Nike-Inc/timeseries-generator).

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
