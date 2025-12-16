# Quick Start Guide

## Installation

```bash
cd demand-ts-generators
uv pip install -e .
```

## Basic Example (2 minutes)

```python
from demand_ts_generators.multi_series_interaction import MultiSeriesInteractionGenerator

# Create generator for 3 products
generator = MultiSeriesInteractionGenerator(
    n_series=3,
    ar_order=2,
    seed=42
)

# Add an interaction: holidays boost demand when previous day was high
generator.add_interaction_effect(
    series_i=1,           # Target: Product 1
    series_j=0,           # Source: Product 0
    lag=1,                # Use yesterday's value
    exog_index=0,         # Holiday indicator
    strength=0.5          # 50% boost
)

# Generate 1 year of daily data
data = generator.generate(n_steps=365)

# Inspect results
print(data.head())
print("\nGround truth:")
print(generator.get_ground_truth_summary())
```

## Output

```
            series_0   series_1  series_2  holiday  temperature
2020-01-01  1.053651   1.002818  1.108590      1.0    11.658811
2020-01-02  0.910153   0.999088  1.047470      0.0     5.835753
...

Ground truth:
{
  "ar_effects": {"lag_1": [0.468, 0.375, 0.562], ...},
  "interactions": {
    "interaction_1": {
      "series_i": 1,
      "series_j": 0,
      "lag": 1,
      "strength": 0.5,
      "type": "multiplicative"
    }
  }
}
```

## Run Example

```bash
uv run python examples/varx_interaction_example.py
```

## Run Tests

```bash
uv run pytest tests/test_multi_series_interaction.py -v
```

## Documentation

- **Full User Guide**: `docs/VARX_USER_GUIDE.md`
- **Implementation Details**: `docs/IMPLEMENTATION_SUMMARY.md`
- **Mathematical Approach**: `docs/Approach.md`
