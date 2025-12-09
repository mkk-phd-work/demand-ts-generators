# Jupyter Notebooks

This directory contains Jupyter notebooks demonstrating various features and use cases of the demand-ts-generators library.

## Setup

### Install Notebook Dependencies

To run the notebooks, you'll need to install the notebook dependencies:

```bash
# Using uv
uv sync --extra notebooks

# Or using pip
pip install "demand-ts-generators[notebooks]"
```

This will install:
- Jupyter and notebook servers
- matplotlib and seaborn for visualizations

### Start Jupyter

```bash
# Using uv
uv run jupyter notebook

# Or directly
jupyter notebook
```

## Available Notebooks

### 1. Getting Started (`01_getting_started.ipynb`)

**Topics covered:**
- Installation and basic setup
- Single series generation
- Adding trend and seasonality
- Multiple independent series
- Exogenous factors generation
- Combining demand with exogenous factors
- Impact analysis

**Recommended for:** New users, quick start, understanding basics

### 2. Advanced Usage (`02_advanced_usage.ipynb`)

**Topics covered:**
- Hierarchical grouped time series
- Multi-series with dependencies
- Complex exogenous factor scenarios
- Time series decomposition
- Realistic scenario simulation
- Retail demand modeling

**Recommended for:** Advanced users, complex scenarios, production use cases

## Quick Examples

### Run a Simple Example

```python
from demand_ts_generators import SingleSeriesGenerator
import matplotlib.pyplot as plt

# Generate data
gen = SingleSeriesGenerator(seed=42, length=365, freq='D')
data = gen.generate(trend=0.01, seasonality=True)

# Plot
plt.figure(figsize=(12, 4))
plt.plot(data.index, data['value'])
plt.title('Demand Time Series')
plt.xlabel('Date')
plt.ylabel('Demand')
plt.show()
```

### Use Exogenous Factors

```python
from demand_ts_generators import (
    SingleSeriesGenerator,
    ExogenousFactorsGenerator
)

# Generate exogenous factors
exog_gen = ExogenousFactorsGenerator(seed=42, length=365)
exog_factors = exog_gen.generate()

# Generate demand with exogenous factors
demand_gen = SingleSeriesGenerator(seed=42, length=365)
demand = demand_gen.generate(
    exogenous_factors=exog_factors,
    exog_weights={'promotion': 2.0, 'holiday': 1.5},
    trend=0.005
)
```

## Tips for Using Notebooks

1. **Run cells in order** - Notebooks are designed to be executed sequentially
2. **Experiment with parameters** - Try different seeds, lengths, and factor weights
3. **Visualize your data** - Use matplotlib/seaborn to explore patterns
4. **Save interesting results** - Export data to CSV for further analysis

## Contributing

If you create interesting notebooks demonstrating new use cases, consider contributing them back to the project!

## Troubleshooting

### Kernel Issues

If the kernel fails to start:
```bash
# Reinstall jupyter
uv pip install --force-reinstall jupyter notebook
```

### Import Errors

Make sure the package is installed:
```bash
uv pip install -e .
```

### Visualization Issues

If plots don't display:
```python
%matplotlib inline
import matplotlib.pyplot as plt
```

## Resources

- [Main Documentation](../README.md)
- [Architecture Guide](../docs/ARCHITECTURE.md)
- [Contributing Guide](../CONTRIBUTING.md)
- [Jupyter Documentation](https://jupyter.org/documentation)
