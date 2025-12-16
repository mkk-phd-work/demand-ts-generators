# demand-ts-generators: GitHub Copilot Instructions

## Project Overview

This is a Python library for generating synthetic time series data for demand forecasting problems. The library is designed for data scientists, researchers, and machine learning engineers who need realistic synthetic data to test forecasting algorithms, validate models, or explore different demand patterns.

**Key capabilities:**
- Generate single or multiple time series with realistic demand patterns
- Model complex dependencies between series (VAR processes, substitution/complementary effects)
- Support hierarchical aggregation structures (retail hierarchies, geographical hierarchies)
- Add exogenous factors (promotions, holidays, weather, economic indicators)
- Control negative demand scenarios (returns, cancellations, net inventory changes)

**Target audience:** Data scientists working on supply chain optimization, retail forecasting, and inventory management.

## Tech Stack

### Core Dependencies
- **Python 3.10+**: Minimum supported version
- **NumPy >= 1.24.0**: Array operations and random number generation
- **Pandas >= 2.0.0**: Time series data structures and operations
- **Statsmodels >= 0.14.0**: VAR process implementation for multi-series dependencies

### Development Dependencies
- **pytest >= 7.4.0**: Testing framework
- **pytest-cov >= 4.1.0**: Code coverage reporting
- **ruff >= 0.1.0**: Linting and code formatting
- **mypy >= 1.5.0**: Type checking

### Notebooks Dependencies
- **Jupyter/notebook**: Interactive development and examples
- **matplotlib >= 3.7.0**: Plotting and visualization
- **seaborn >= 0.12.0**: Statistical visualizations

### Package Manager
- **uv**: Recommended for fast dependency management and installation

## Coding Guidelines

### Python Code Standards
- **Type hints are mandatory**: All function parameters and return values must have type hints
- **Docstrings required**: All public classes and methods must have Google-style docstrings
- **Line length**: Maximum 100 characters (enforced by ruff)
- **Target version**: Python 3.10+

### Code Quality
- **Tests are required**: New features must include unit tests in `tests/`
- **Type checking**: Code must pass `mypy` without errors
- **Linting**: Code must pass `ruff check` without errors
- **Coverage target**: Aim for >80% test coverage

### Design Principles
- **Inheritance from BaseGenerator**: All generators must inherit from `BaseGenerator`
- **Reproducibility**: Always support seed parameter for deterministic random number generation
- **Pandas DataFrames**: Always return pandas DataFrames with DatetimeIndex for time series
- **Consistent API**: Use consistent parameter names across generators (`length`, `freq`, `seed`, etc.)
- **Immutability**: Generators should not modify their configuration after initialization (except via `set_seed`)

### Mathematical Conventions
- **VAR processes**: Use statsmodels VAR implementation for multi-series dependencies
- **Covariance matrices**: Must be symmetric positive semi-definite
- **Negative demand**: Support via `allow_negative` parameter (default: True for flexibility)
- **Frequency codes**: Use pandas frequency strings ('D', 'W', 'M', 'Q', 'Y')

### Documentation
- Keep `MATHEMATICAL_FORMULATIONS.md` updated with all statistical models used
- Provide working examples in `examples/` directory for new features
- Create Jupyter notebooks in `notebooks/` for complex use cases

## Project Structure

```
demand-ts-generators/
├── src/
│   └── demand_ts_generators/
│       ├── base.py                      # BaseGenerator abstract class
│       ├── single_series.py             # Single independent time series
│       ├── multi_series_independent.py  # Multiple independent series
│       ├── multi_series_dependent.py    # VAR processes with dependencies
│       ├── hierarchical.py              # Hierarchical aggregation structures
│       └── exogenous_factors.py         # External factors generation
│
├── tests/
│   ├── test_base.py                     # Base class tests
│   ├── test_single_series.py            # Single series tests
│   ├── test_multi_series_independent.py # Independent multi-series tests
│   ├── test_multi_series_dependent.py   # Dependent multi-series tests
│   ├── test_hierarchical.py             # Hierarchical tests
│   └── test_exogenous_factors.py        # Exogenous factors tests
│
├── examples/
│   ├── basic_usage.py                   # Simple examples
│   └── var_negative_demand.py           # Advanced VAR examples
│
├── notebooks/
│   ├── 01_getting_started.ipynb         # Introduction
│   ├── 02_advanced_usage.ipynb          # Advanced features
│   ├── 03_autoregressive_processes.ipynb # AR processes
│   ├── 03_m5_style_dataset.ipynb        # M5 competition style data
│   └── 04_multi_series_dependent.ipynb  # VAR processes
│
├── docs/
│   ├── ARCHITECTURE.md                  # System design
│   └── MATHEMATICAL_FORMULATIONS.md     # Statistical models
│
├── output/                              # Generated data examples
├── pyproject.toml                       # Project configuration
└── README.md                            # Main documentation
```

## Key Concepts and Terminology

### Time Series Generation
- **Base value**: Starting/mean value for a time series
- **Frequency**: Time interval between observations (daily, weekly, etc.)
- **Length**: Number of time periods to generate
- **Seed**: Random seed for reproducibility

### Multi-Series Dependencies
- **VAR (Vector Autoregression)**: Models temporal dependencies using lagged values
  - `var_coefs`: List of coefficient matrices for each lag (A1, A2, ...)
  - Diagonal elements: Autocorrelation (own-lag persistence)
  - Off-diagonal: Cross-series temporal influence
  
- **Error Covariance Matrix**: Models instantaneous relationships
  - Positive covariance: Complementary products (coffee + creamer)
  - Negative covariance: Substitute products (Coke vs Pepsi)
  - Zero covariance: Independent products

### Negative Demand
- **Realistic scenarios**: Returns, cancellations, net inventory changes
- **Control via `allow_negative` parameter**:
  - `True`: Allow negative values (default, more realistic)
  - `False`: Clip to zero (enforce physical non-negativity)

### Stability and Stationarity
- VAR processes must be stable (eigenvalues < 1 in absolute value)
- Check via companion matrix eigenvalue analysis

## Available Resources

### Scripts and Tasks
- **uv install**: `uv pip install -e .` - Install package in development mode
- **uv install dev**: `uv pip install -e .[dev]` - Install with dev dependencies
- **uv install notebooks**: `uv pip install -e .[notebooks]` - Install with notebook dependencies
- **uv test**: `uv run pytest` - Run test suite with coverage
- **uv lint**: `uv run ruff check src/ tests/` - Check code style
- **uv type-check**: `uv run mypy src/ tests/` - Run type checking

### Documentation References
- **ARCHITECTURE.md**: System design, generator hierarchy, dependency graphs
- **MATHEMATICAL_FORMULATIONS.md**: Statistical models, VAR equations, covariance structures
- **README.md**: Quick start guide, installation, basic examples
- **notebooks/**: Interactive tutorials with visualizations

### Common Patterns
When adding a new generator:
1. Inherit from `BaseGenerator`
2. Implement `generate(**kwargs) -> pd.DataFrame`
3. Add comprehensive docstrings with parameter descriptions
4. Create unit tests in `tests/test_<generator_name>.py`
5. Add example usage in `examples/`
6. Consider adding a Jupyter notebook for complex scenarios

## Testing Guidelines

### Test Organization
- One test file per generator module
- Use `pytest` fixtures for common setup
- Test both happy path and edge cases
- Include tests for invalid inputs

### Test Coverage Requirements
- All public methods must be tested
- Test random seed reproducibility
- Test parameter validation
- Test mathematical correctness (mean, variance, correlations)
- Test edge cases (negative values, zero variance, etc.)

### Running Tests
```bash
# Run all tests with coverage
uv run pytest

# Run specific test file
uv run pytest tests/test_multi_series_dependent.py

# Run with verbose output
uv run pytest -v

# Check coverage report
uv run pytest --cov-report=html
```

## Common Pitfalls and Workarounds

### VAR Process Stability
- **Issue**: VAR coefficients can lead to explosive/non-stationary processes
- **Solution**: Always check eigenvalues of companion matrix < 1
- **Helper**: Consider adding validation in `generate()` method

### Covariance Matrix Validity
- **Issue**: User-provided covariance matrices may not be valid (not positive semi-definite)
- **Solution**: Validate using `np.linalg.cholesky()` decomposition
- **Workaround**: Document requirement in docstrings

### Negative Demand Handling
- **Issue**: Unexpected negative values in generated data
- **Solution**: Use `allow_negative=False` or document when negative values are expected
- **Context**: Negative demand is valid for net demand (sales - returns)

### Random Seed Behavior
- **Issue**: Results vary across numpy/statsmodels versions
- **Solution**: Document numpy version in test requirements
- **Note**: Always reset seed before `generate()` in tests

## Integration with Related Tools

- **Forecasting libraries**: Data compatible with `prophet`, `statsforecast`, `neuralforecast`
- **Evaluation**: Use with `forecast-evaluation` libraries
- **Visualization**: Designed to work seamlessly with `matplotlib` and `seaborn`
- **Data analysis**: All outputs are pandas DataFrames for easy analysis

## Future Development Areas

- Enhanced seasonality patterns (multiple seasonal components)
- Intermittent demand patterns (Croston, TSB methods)
- Promotional effects and event modeling
- Non-Gaussian error distributions
- Streaming data generation for real-time scenarios
