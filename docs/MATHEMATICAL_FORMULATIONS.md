# Mathematical Formulations

This document describes the mathematical formulations used in the demand time series generators.

## Table of Contents

1. [Single Series Generator](#single-series-generator)
2. [Components](#components)
3. [Multi-Series Generators](#multi-series-generators)
4. [Hierarchical Generators](#hierarchical-generators)

---

## Single Series Generator

The `SingleSeriesGenerator` creates a time series using a combination of base value, trend, seasonality, noise, and optional exogenous factors.

### Basic Formulation

The generated demand at time $t$ is computed as:

$$
D_t = B + N_t + T_t + S_t + E_t
$$

where:
- $D_t$ = Demand at time $t$
- $B$ = Base value (default: 100.0)
- $N_t$ = Noise component at time $t$
- $T_t$ = Trend component at time $t$
- $S_t$ = Seasonality component at time $t$
- $E_t$ = Exogenous factors component at time $t$

When autoregressive components are included, the formulation becomes:

$$
D_t = \sum_{i=1}^{p} \phi_i D_{t-i} + (B + N_t + T_t + S_t + E_t - B)
$$

where:
- $\phi_i$ = Autoregressive coefficient for lag $i$
- $p$ = Order of the AR process
- The base value $B$ is subtracted from the innovation term to center the AR dynamics

### Time Index

The time series starts at a specified `start_date` and extends for `length` periods with frequency `freq`:

$$
\text{dates} = \{t_0, t_1, t_2, \ldots, t_{n-1}\}
$$

where $n$ is the length of the series, and $t_i = \text{start\_date} + i \times \text{freq}$.

---

## Components

### 1. Base Value and Noise Component

The base value provides a meaningful baseline around which the demand fluctuates.

$$
N_t = B + \epsilon_t \cdot (0.1 \times B)
$$

where:
- $B$ = Base value parameter (configurable, default: 100.0)
- $\epsilon_t \sim \mathcal{N}(0, 1)$ = Standard normal random variable (white noise)
- The noise magnitude is proportional to the base value (10% standard deviation)

**Properties:**
- Mean: $\mathbb{E}[B + N_t] = B$
- Variance: $\text{Var}(N_t) = (0.1 \times B)^2$
- This ensures realistic variability proportional to the demand level

### 2. Trend Component

A linear trend can be added to model growth or decline over time:

$$
T_t = \alpha \cdot t
$$

where:
- $\alpha$ = Trend coefficient (configurable via `trend` parameter)
- $t$ = Time index (0, 1, 2, ..., n-1)
- $\alpha > 0$ indicates growth
- $\alpha < 0$ indicates decline
- $\alpha = 0$ indicates no trend (default)

**Example:**
- For a series of length 100 with $\alpha = 0.1$:
  - At $t=0$: $T_0 = 0$
  - At $t=50$: $T_{50} = 5$
  - At $t=99$: $T_{99} = 9.9$

### 3. Seasonality Component

Weekly seasonality is modeled using a sinusoidal function:

$$
S_t = A \sin\left(\frac{2\pi t}{p}\right)
$$

where:
- $A$ = Amplitude of seasonal variation (currently fixed at 1.0)
- $p$ = Period of seasonality (default: 7 days for weekly pattern)
- $t$ = Time index

**Properties:**
- Period: Completes one full cycle every $p$ time units
- Range: $[-A, A]$
- Enabled via `seasonality=True` parameter

**Note:** The current implementation uses fixed amplitude. Future versions may support configurable amplitude and multiple seasonal periods.

### 4. Exogenous Factors Component

External factors can influence demand through weighted contributions:

$$
E_t = \sum_{i=1}^{m} w_i \cdot X_{i,t}
$$

where:
- $m$ = Number of exogenous factors
- $X_{i,t}$ = Value of exogenous factor $i$ at time $t$
- $w_i$ = Weight for exogenous factor $i$ (default: 0.3)

**Exogenous Factor Types:**

1. **Binary Indicators** (0 or 1):
   - Promotions: $X_{\text{promo},t} \in \{0, 1\}$
   - Holidays: $X_{\text{holiday},t} \in \{0, 1\}$

2. **Continuous Factors** (real-valued):
   - Temperature: $X_{\text{temp},t} \in \mathbb{R}$
   - Economic indicators: $X_{\text{econ},t} \in \mathbb{R}$
   - Weather impact: $X_{\text{weather},t} \in [0, 1]$
   - Competitor activity: $X_{\text{comp},t} \in [0, 1]$
   - Social media buzz: $X_{\text{social},t} \in [0, 1]$

**Weight Configuration:**
- Custom weights can be specified via `exog_weights` dictionary
- Higher weights indicate stronger influence on demand
- Example: `exog_weights={'promotion': 1.5, 'holiday': 1.2, 'temperature': 0.5}`

### 5. Autoregressive Component

An autoregressive (AR) process of order $p$ can be applied to create temporal dependencies:

$$
D_t = \sum_{i=1}^{p} \phi_i D_{t-i} + \eta_t
$$

where:
- $\phi_i$ = Autoregressive coefficient for lag $i$
- $p$ = Order of the AR process (number of lags)
- $\eta_t$ = Innovation term at time $t$
- $D_{t-i}$ = Previous values of the series

**Innovation Term:**

The innovation term $\eta_t$ incorporates all other components:

$$
\eta_t = N_t + T_t + S_t + E_t
$$

where the base value $B$ is already included in the initial values.

**Properties:**

For an AR(1) process with $\phi_1 = \phi$:
- **Stationarity**: Process is stationary if $|\phi| < 1$
- **Mean**: $\mathbb{E}[D_t] \approx B$ (for stationary process)
- **Autocorrelation**: $\rho_k = \phi^k$ at lag $k$
- **Variance**: Increases with $\phi$, bounded when $|\phi| < 1$

For higher-order AR(p) processes:
- Stationarity requires roots of characteristic polynomial outside unit circle
- More complex autocorrelation structures

**Implementation Details:**

1. Initialize first $p$ values with base demand: $D_0, D_1, \ldots, D_{p-1}$
2. For $t \geq p$:
   $$
   D_t = \sum_{i=1}^{p} \phi_i D_{t-i} + (N_t + T_t + S_t + E_t)
   $$

**Example Usage:**

```python
# AR(1) process with phi = 0.7
data = generator.generate(ar_coefficients=[0.7])

# AR(2) process with phi_1 = 0.6, phi_2 = 0.3
data = generator.generate(ar_coefficients=[0.6, 0.3])

# AR process with trend and seasonality
data = generator.generate(
    ar_coefficients=[0.5],
    trend=0.1,
    seasonality=True
)
```

**Common AR Patterns:**

- **$\phi = 0.3$ to $0.5$**: Weak persistence (short memory)
- **$\phi = 0.6$ to $0.8$**: Moderate persistence (medium memory)
- **$\phi = 0.9$**: Strong persistence (long memory, near unit root)
- **$\phi > 1$**: Explosive process (non-stationary, unbounded growth)
- **$\phi < 0$**: Oscillating pattern (negative autocorrelation)

### Complete Single Series Formula

Combining all components without AR:

$$
D_t = B + \epsilon_t \cdot (0.1 \times B) + \alpha \cdot t + A \sin\left(\frac{2\pi t}{p}\right) + \sum_{i=1}^{m} w_i \cdot X_{i,t}
$$

With autoregressive component AR(p):

$$
D_t = \sum_{i=1}^{p} \phi_i D_{t-i} + \epsilon_t \cdot (0.1 \times B) + \alpha \cdot t + A \sin\left(\frac{2\pi t}{p}\right) + \sum_{i=1}^{m} w_i \cdot X_{i,t}
$$

**Example without AR:**
- Base value: $B = 100$
- Trend: $\alpha = 0.1$
- Seasonality: $A = 1$, $p = 7$
- Exogenous: 2 factors with weights $[0.5, 0.3]$

At $t = 14$:
$$
D_{14} = 100 + \epsilon_{14} \cdot 10 + 0.1 \cdot 14 + \sin\left(\frac{2\pi \cdot 14}{7}\right) + 0.5 \cdot X_{1,14} + 0.3 \cdot X_{2,14}
$$
$$
D_{14} = 100 + 10\epsilon_{14} + 1.4 + 0 + 0.5 X_{1,14} + 0.3 X_{2,14}
$$

**Example with AR(1):**
- AR coefficient: $\phi = 0.7$
- Other parameters same as above

At $t = 14$:
$$
D_{14} = 0.7 \cdot D_{13} + 10\epsilon_{14} + 1.4 + 0 + 0.5 X_{1,14} + 0.3 X_{2,14}
$$

---

## Multi-Series Generators

### Multi-Series Independent Generator

Generates $k$ independent time series, each following the single series formulation:

$$
D_{i,t} = B + \epsilon_{i,t} \cdot (0.1 \times B) + T_{i,t} + S_{i,t} + E_{i,t}
$$

where:
- $i \in \{1, 2, \ldots, k\}$ = Series index
- $\epsilon_{i,t}$ are independent random variables
- Each series shares the same base value $B$ but has independent noise

**Independence Property:**
$$
\text{Cov}(D_{i,t}, D_{j,t}) = 0 \quad \text{for all } i \neq j
$$

**Use Cases:**
- Multiple products with independent demand patterns
- Different geographic locations without shared factors
- Portfolio of unrelated items

### Multi-Series Dependent Generator

Generates time series with dependencies between them (to be fully implemented).

**Planned Formulation:**

$$
D_{i,t} = B_i + \epsilon_{i,t} + T_{i,t} + S_{i,t} + \sum_{j \in \text{parents}(i)} \rho_{ij} \cdot D_{j,t-\tau_{ij}}
$$

where:
- $\rho_{ij}$ = Dependency strength from series $j$ to series $i$
- $\tau_{ij}$ = Lag between series $j$ and series $i$
- $\text{parents}(i)$ = Set of series that influence series $i$

---

## Hierarchical Generators

The `HierarchicalGroupedGenerator` creates time series organized in a hierarchical structure with multiple levels.

### Hierarchy Structure

A hierarchy with $L$ levels is defined by:
- $\mathcal{H} = \{H_0, H_1, \ldots, H_{L-1}\}$ = Hierarchy levels
- $n_\ell$ = Number of nodes at level $\ell$

**Example:** Region → Store → Product
- Level 0 (Region): $n_0 = 3$ regions
- Level 1 (Store): $n_1 = 5$ stores per region
- Level 2 (Product): $n_2 = 10$ products per store

### Bottom-Level Generation

The current implementation generates bottom-level (most granular) time series:

$$
D_{h,t} = B + \epsilon_{h,t} \cdot (0.1 \times B)
$$

where:
- $h$ = Hierarchical node identifier (e.g., region_i, store_j, product_k)
- $\epsilon_{h,t} \sim \mathcal{N}(0, 1)$ = Independent noise for each node

### Aggregation Relationships

For hierarchical consistency, aggregated values should satisfy:

$$
D_{\text{parent},t} = \sum_{\text{child} \in \text{children(parent)}} D_{\text{child},t}
$$

**Example:**
$$
D_{\text{Region}_i,t} = \sum_{j=1}^{5} D_{\text{Store}_{ij},t} = \sum_{j=1}^{5} \sum_{k=1}^{10} D_{\text{Product}_{ijk},t}
$$

### Data Structure

The generated DataFrame contains:
- `date`: Time index $t$
- `hierarchy_0`, `hierarchy_1`, ..., `hierarchy_L-1`: Node identifiers at each level
- `value`: Demand value $D_{h,t}$

**Properties:**
- Each bottom-level node has its own time series
- Total number of bottom-level series = $\prod_{\ell=0}^{L-1} n_\ell$ (if fully expanded)
- Current implementation: $n_{L-1}$ bottom-level series

---

## Parameters and Configuration

### Common Parameters

| Parameter | Symbol | Default | Description |
|-----------|--------|---------|-------------|
| `base_value` | $B$ | 100.0 | Base demand level |
| `start_date` | $t_0$ | "2020-01-01" | Series start date |
| `length` | $n$ | 100 | Number of time periods |
| `freq` | - | "D" | Time frequency (D=daily, H=hourly, etc.) |
| `seed` | - | None | Random seed for reproducibility |

### Single Series Specific

| Parameter | Symbol | Default | Description |
|-----------|--------|---------|-------------|
| `trend` | $\alpha$ | 0.0 | Linear trend coefficient |
| `seasonality` | - | False | Enable weekly seasonality |
| `exogenous_factors` | $X$ | None | External factors DataFrame |
| `exog_weights` | $w$ | 0.3 each | Weights for exogenous factors |
| `ar_coefficients` | $[\phi_1, \phi_2, \ldots, \phi_p]$ | None | Autoregressive coefficients for AR(p) model |

### Multi-Series Specific

| Parameter | Symbol | Default | Description |
|-----------|--------|---------|-------------|
| `num_series` | $k$ | 10 | Number of series to generate |
| `series_names` | - | Auto | Names for each series |

### Hierarchical Specific

| Parameter | Symbol | Default | Description |
|-----------|--------|---------|-------------|
| `hierarchy_levels` | $\mathcal{H}$ | ["category", "subcategory", "product"] | Level names |
| `num_nodes_per_level` | $[n_0, n_1, \ldots]$ | [3, 5, 10] | Nodes at each level |
| `aggregation_consistent` | - | True | Ensure bottom-up consistency |

---

## Statistical Properties

### Expected Value

For a single series with all components:

$$
\mathbb{E}[D_t] = B + \alpha \cdot t + \mathbb{E}[S_t] + \sum_{i=1}^{m} w_i \cdot \mathbb{E}[X_{i,t}]
$$

Note: $\mathbb{E}[N_t] = 0$ and $\mathbb{E}[S_t] = 0$ for symmetric seasonality.

### Variance

$$
\text{Var}(D_t) = (0.1 \times B)^2 + \sum_{i=1}^{m} w_i^2 \cdot \text{Var}(X_{i,t})
$$

assuming independence between noise and exogenous factors.

### Reproducibility

Given the same seed value, all random components are deterministic:
- $\epsilon_t$ values are reproducible
- Exogenous factor generation is reproducible
- All series maintain identical values across runs with the same seed

---

## Future Enhancements

### Planned Extensions

1. **Non-linear Trends**
   $$
   T_t = \alpha_1 t + \alpha_2 t^2 + \ldots
   $$

2. **Multiple Seasonal Periods**
   $$
   S_t = \sum_{j=1}^{s} A_j \sin\left(\frac{2\pi t}{p_j} + \phi_j\right)
   $$

3. **Configurable Noise Distribution**
   - Gamma distribution for positive-only demand
   - Poisson for count data
   - Negative binomial for overdispersed counts

4. **Intermittent Demand Patterns**
   $$
   D_t = I_t \cdot (B + N_t + T_t + S_t + E_t)
   $$
   where $I_t \in \{0, 1\}$ indicates demand occurrence

---

## References

1. Hyndman, R.J., & Athanasopoulos, G. (2021). *Forecasting: Principles and Practice*, 3rd edition, OTexts: Melbourne, Australia.
2. Box, G. E. P., Jenkins, G. M., Reinsel, G. C., & Ljung, G. M. (2015). *Time Series Analysis: Forecasting and Control*, 5th edition.
3. Athanasopoulos, G., Hyndman, R. J., Kourentzes, N., & Petropoulos, F. (2017). Forecasting with temporal hierarchies. *European Journal of Operational Research*, 262(1), 60-74.
4. Nike Inc. (2020). *timeseries-generator*. GitHub repository: https://github.com/Nike-Inc/timeseries-generator

---

## Notation Summary

| Symbol | Description |
|--------|-------------|
| $D_t$ | Demand at time $t$ |
| $B$ | Base value |
| $t$ | Time index |
| $n$ | Length of series |
| $\alpha$ | Trend coefficient |
| $A$ | Seasonal amplitude |
| $p$ | Seasonal period (also AR order) |
| $\epsilon_t$ | White noise |
| $\phi_i$ | Autoregressive coefficient for lag $i$ |
| $X_{i,t}$ | Exogenous factor $i$ at time $t$ |
| $w_i$ | Weight for exogenous factor $i$ |
| $m$ | Number of exogenous factors |
| $k$ | Number of series |
| $L$ | Number of hierarchy levels |
| $n_\ell$ | Nodes at level $\ell$ |
| $\mathcal{H}$ | Set of hierarchy levels |
| $\mathcal{N}(\mu, \sigma^2)$ | Normal distribution |
