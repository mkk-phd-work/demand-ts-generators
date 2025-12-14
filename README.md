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

### Multi-Series with Dependencies (VAR Process)

```python
import numpy as np
from demand_ts_generators import MultiSeriesDependentGenerator

# Create generator for two substitute products
generator = MultiSeriesDependentGenerator(
    seed=42,
    num_series=2,
    length=365,
    series_names=['coca_cola', 'pepsi']
)

# Define VAR(1) coefficients for lagged temporal dependencies
A1 = np.array([
    [0.6, 0.1],  # Each product depends on its own past and competitor's past
    [0.1, 0.6]
])

# Define negative covariance for instantaneous substitution effect
# Negative off-diagonal elements model competitive behavior
cov_matrix = np.array([
    [10.0, -4.0],  # Negative covariance: when Coke gets a positive shock,
    [-4.0, 10.0]   # Pepsi tends to get a negative shock (substitution)
])

data = generator.generate(var_coefs=[A1], error_cov=cov_matrix)
print(data.head())
```

**Key Features:**
- **VAR Process**: Models both lagged and instantaneous dependencies
- **Negative Covariances**: Captures substitution/cannibalization effects
- **Negative Demand Values**: Supports returns, cancellations, or net inventory changes
- **Flexible Control**: Option to clip negative values if needed

See `examples/var_negative_demand.py` for more detailed examples.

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
- `var_negative_demand.py` - VAR process with negative demand and substitution effects

Run the examples with:
```bash
python examples/basic_usage.py
python examples/var_negative_demand.py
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

## Mathematical Formulations

See [docs/MATHEMATICAL_FORMULATIONS.md](docs/MATHEMATICAL_FORMULATIONS.md) for detailed mathematical descriptions of:
- Single series generation with AR processes
- VAR (Vector Autoregressive) processes for multi-series dependencies
- Error covariance matrices for instantaneous correlations
- Handling negative demand values
- Substitution and cannibalization effects

## Inspiration

This library is inspired by [Nike-Inc/timeseries-generator](https://github.com/Nike-Inc/timeseries-generator).

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
