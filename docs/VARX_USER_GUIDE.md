# MultiSeriesInteractionGenerator - User Guide

## Overview

The `MultiSeriesInteractionGenerator` implements a **VARX (Vector Autoregressive with eXogenous variables)** model with explicit interaction effects, designed specifically for explainability analysis using SHAP interaction values (ShapIQ).

## Mathematical Model

The generator implements the following model:

$$
Y_t = c + \sum_{\ell=1}^{p} \Phi_{\ell} Y_{t-\ell} + \sum_{r=0}^{s} B_r X_{t-r} + \text{interactions} + \varepsilon_t
$$

Where:
- $Y_t \in \mathbb{R}^k$ = demand vector for $k$ products at time $t$
- $c \in \mathbb{R}^k$ = constant vector (intercept)
- $\Phi_{\ell} \in \mathbb{R}^{k \times k}$ = AR coefficient matrices (lag effects)
- $B_r \in \mathbb{R}^{k \times m}$ = exogenous coefficient matrices
- $X_t \in \mathbb{R}^m$ = exogenous variables (holidays, temperature, etc.)
- $\varepsilon_t \sim \mathcal{N}(0, \Sigma)$ = noise

## Key Features

### 1. **Autoregressive Effects**
Each product's demand depends on its own past values (diagonal of $\Phi$ matrices).

### 2. **Cross-Series Effects**
Products can influence each other bidirectionally (off-diagonal of $\Phi$ matrices).

### 3. **Exogenous Variables**
External factors like holidays, temperature, or economic indicators affect demand.

### 4. **Explicit Interaction Effects**
Non-additive effects that are critical for SHAP interaction analysis:
- **Multiplicative**: $Y_i(t) += \alpha \cdot H(t) \cdot Y_j(t-\ell)$
- **Threshold**: Effect activates only when condition is met
- **Saturating**: Non-linear saturation effects

### 5. **Ground Truth Metadata**
All injected effects are recorded for post-hoc evaluation and validation.

## Usage Examples

### Basic Usage

```python
from demand_ts_generators.multi_series_interaction import MultiSeriesInteractionGenerator

# Initialize generator for 3 products with 2 AR lags
generator = MultiSeriesInteractionGenerator(
    n_series=3,
    ar_order=2,
    exog_order=1,
    seed=42
)

# Generate 2 years of daily data
data = generator.generate(
    n_steps=365 * 2,
    freq="D",
    start_date="2023-01-01"
)

print(data.head())
```

### Custom Coefficient Configuration

```python
import numpy as np

# Define custom AR matrices
phi1 = np.array([
    [0.5, 0.1, 0.0],   # Series 0: strong self-lag, weak influence from series 1
    [0.2, 0.4, 0.15],  # Series 1: influenced by all series
    [0.0, 0.1, 0.6]    # Series 2: strong self-lag, weak influence from series 1
])

phi2 = np.array([
    [0.2, 0.0, 0.0],
    [0.1, 0.2, 0.0],
    [0.0, 0.0, 0.3]
])

# Configure generator
generator.configure_coefficients(
    phi_matrices=[phi1, phi2],
    ensure_stationarity=True
)
```

### Adding Interaction Effects

```python
# Interaction 1: Series 1 spikes on holidays when Series 0 was high
generator.add_interaction_effect(
    series_i=1,           # Target series
    series_j=0,           # Source series
    lag=1,                # Use 1-day lag
    exog_index=0,         # Holiday indicator
    strength=0.5,         # Interaction strength
    interaction_type="multiplicative"
)

# Interaction 2: Temperature effect depends on previous demand
generator.add_interaction_effect(
    series_i=2,
    series_j=1,
    lag=1,
    exog_index=1,         # Temperature
    strength=0.02,
    interaction_type="multiplicative"
)
```

### Custom Exogenous Variables

```python
import pandas as pd

# Create custom exogenous data
dates = pd.date_range("2023-01-01", periods=365, freq="D")
exog = pd.DataFrame({
    "holiday": [1 if d.weekday() >= 5 else 0 for d in dates],
    "temperature": 15 + 10 * np.sin(2 * np.pi * np.arange(365) / 365)
}, index=dates)

# Generate with custom exogenous data
data = generator.generate(n_steps=365, exog_data=exog)
```

### Accessing Ground Truth

```python
# Get comprehensive ground truth summary
summary = generator.get_ground_truth_summary()

print("AR Effects:", summary["ar_effects"])
print("Cross-Series Effects:", summary["cross_series_effects"])
print("Exogenous Effects:", summary["exogenous_effects"])
print("Interactions:", summary["interactions"])

# Access metadata from generated data
ground_truth = data.attrs["ground_truth"]
phi_matrices = data.attrs["phi_matrices"]
```

## Configuration Parameters

### Generator Initialization

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `n_series` | int | - | Number of time series (products) |
| `ar_order` | int | 2 | Autoregressive lag order (p) |
| `exog_order` | int | 1 | Exogenous variable lag order (s) |
| `seed` | int | None | Random seed for reproducibility |

### Coefficient Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `phi_matrices` | List[NDArray] | None | AR coefficient matrices (auto-generated if None) |
| `b_matrices` | List[NDArray] | None | Exogenous coefficient matrices (auto-generated if None) |
| `intercept` | NDArray | None | Constant vector (zeros if None) |
| `noise_cov` | NDArray | None | Noise covariance matrix (identity if None) |
| `ensure_stationarity` | bool | True | Scale matrices to ensure stability |

### Interaction Effects

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `series_i` | int | - | Target series index |
| `series_j` | int | - | Source series index |
| `lag` | int | - | Lag for source series |
| `exog_index` | int | - | Index of exogenous variable |
| `strength` | float | - | Interaction strength (α) |
| `interaction_type` | str | "multiplicative" | Type: "multiplicative", "threshold", "saturating" |

### Generation

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `n_steps` | int | - | Number of time steps to generate |
| `exog_data` | DataFrame | None | Custom exogenous data (auto-generated if None) |
| `freq` | str | "D" | Frequency: "D" (daily), "W" (weekly) |
| `start_date` | str | None | Start date (YYYY-MM-DD) |
| `return_metadata` | bool | True | Include ground truth in DataFrame.attrs |

## Output Format

The `generate()` method returns a pandas DataFrame with:

### Columns
- `series_0`, `series_1`, ..., `series_k`: Generated demand values
- `holiday`: Holiday indicator (0/1)
- `temperature`: Synthetic temperature values
- Additional exogenous variables if provided

### Attributes (metadata)
- `ground_truth`: Dict of interaction effects
- `phi_matrices`: AR coefficient matrices
- `b_matrices`: Exogenous coefficient matrices
- `n_series`, `ar_order`, `exog_order`: Configuration

## Use Cases

### 1. **Forecasting Model Evaluation**
Generate synthetic data with known structure to test forecasting models:
```python
# Generate training data
train_data = generator.generate(n_steps=365 * 2)

# Train your forecasting model
model.fit(train_data)

# Validate against known ground truth
validate_predictions(model, generator.get_ground_truth_summary())
```

### 2. **SHAP Interaction Analysis**
Create data to verify that SHAP interaction values recover injected effects:
```python
import shap

# Generate data with known interactions
data = generator.generate(n_steps=1000)

# Train model and compute SHAP interactions
model.fit(data)
shap_values = shap.TreeExplainer(model).shap_interaction_values(data)

# Compare with ground truth
compare_with_ground_truth(shap_values, generator.get_ground_truth_summary())
```

### 3. **Cross-Series Dependency Studies**
Analyze how product dependencies affect forecast accuracy:
```python
# Configure strong cross-series effects
phi1[0, 1] = 0.4  # Series 1 strongly affects Series 0
generator.configure_coefficients(phi_matrices=[phi1])

# Study impact on forecasting
analyze_cross_effects(generator)
```

## Best Practices

1. **Ensure Stationarity**: Keep `ensure_stationarity=True` to prevent explosive growth
2. **Use Realistic Coefficients**: Keep AR coefficients between -0.8 and 0.8
3. **Start Simple**: Begin with 2-3 series and add complexity gradually
4. **Validate Interactions**: Check that interaction effects are visible in generated data
5. **Document Ground Truth**: Always save ground truth metadata for later analysis
6. **Set Seeds**: Use fixed seeds for reproducible experiments

## References

- **Vector Autoregression (VAR)**: [Wikipedia](https://en.wikipedia.org/wiki/Vector_autoregression)
- **SHAP Values**: Lundberg & Lee (2017), [arXiv:1705.07874](https://arxiv.org/abs/1705.07874)
- **SHAP Interaction Values**: Bordt et al. (2024), [arXiv:2410.01649](https://arxiv.org/abs/2410.01649)

## Troubleshooting

### Issue: Series growing exponentially
**Solution**: Enable `ensure_stationarity=True` or reduce AR coefficients

### Issue: No visible interaction effects
**Solution**: Increase interaction `strength` parameter or check that exogenous variables vary sufficiently

### Issue: All values become zero
**Solution**: Check that intercepts are positive and noise covariance is appropriate

### Issue: Import errors
**Solution**: Ensure package is installed with `uv pip install -e .`

## Testing

Run the comprehensive test suite:
```bash
uv run pytest tests/test_multi_series_interaction.py -v
```

The test suite covers:
- Initialization and configuration
- Stationarity enforcement
- Interaction effect injection
- Exogenous variable generation
- Reproducibility
- Multiple interaction types
- Different frequencies (daily, weekly)
