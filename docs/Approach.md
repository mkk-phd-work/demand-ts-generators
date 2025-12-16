# Synthetic Multivariate Time Series Generation for Demand Forecasting

This document describes a **conceptual and mathematical framework** for generating synthetic multivariate time series with **known lag effects, cross-series dependencies, and exogenous drivers**, explicitly designed for **forecasting experiments with tree-based models** and **post-hoc explainability using SHAP interaction values (ShapIQ)**.

---

## 1. Problem Setting and Goals

We aim to generate a dataset consisting of:

- Multiple demand time series (products)
- Long time horizons (years)
- Configurable frequency (daily / weekly)
- Known **ground-truth influence mechanisms**:
  - Autoregressive (own-lag) effects
  - Cross-series effects (bidirectional)
  - Exogenous variables (calendar events, weather)
  - **Explicit interaction effects** (e.g. lag × holiday)

The explicit goal is that **interaction-aware explainability methods** (e.g. ShapIQ) should be able to *recover the injected effects*.

---

## 2. Core Mathematical Model: VARX with Interactions


Let:

- $k$ = number of products (time series)
- $Y_t \in \mathbb{R}^k$ = demand vector at time $t$
- $X_t \in \mathbb{R}^m$ = exogenous covariates at time $t$
- $p$ = autoregressive lag order
- $s$ = exogenous lag order

### 2.1 Vector Autoregression (VAR)


The base model is a **Vector Autoregressive model**:

$$
Y_t = c + \sum_{\ell=1}^{p} \Phi_{\ell} Y_{t-\ell} + \varepsilon_t
$$

where:

- $c \in \mathbb{R}^k$ is a constant vector
- $\Phi_{\ell} \in \mathbb{R}^{k \times k}$ are lag coefficient matrices
- $\varepsilon_t \sim \mathcal{N}(0, \Sigma)$

**Interpretation**:

- Diagonal entries of $\Phi_{\ell}$: own-lag (AR) effects
- Off-diagonal entries of $\Phi_{\ell}$: **cross-series influence**
- Bidirectionality is allowed naturally

📚 Reference:  
- Wikipedia – Vector Autoregression  
  https://en.wikipedia.org/wiki/Vector_autoregression

---

## 3. Exogenous Variables (VARX)


We extend the VAR to a **VARX** model:

$$
Y_t = c + \sum_{\ell=1}^{p} \Phi_{\ell} Y_{t-\ell}
  + \sum_{r=0}^{s} B_r X_{t-r}
  + \varepsilon_t
$$

where:

- $X_t$ includes known or synthetic exogenous factors
- $B_r \in \mathbb{R}^{k \times m}$

### 3.1 Types of Exogenous Variables

**Calendar-based (deterministic)**:
- Holidays
- Promotions
- Weekends


Example:

$$
X_{\text{holiday}}(t) \in \{0,1\}
$$

**Continuous synthetic variables**:
- Temperature
- Economic index
- Demand drivers


Example:

$$
T(t) = a + b \sin\left(\frac{2\pi t}{365}\right) + \eta_t
$$

This supports both **known future covariates** and **uncertain drivers**.

---

## 4. Explicit Interaction Effects (Critical for ShapIQ)


To ensure **non-additive structure**, we explicitly inject interaction terms.

### 4.1 Example: Lag × Holiday Interaction

For product $i$, influenced by product $j$:

$$
Y_i(t) \;+=\; \alpha \cdot H(t) \cdot Y_j(t-\ell)
$$

where:
- $H(t)$ is a holiday indicator
- $\alpha$ controls interaction strength

This creates a **synergistic effect**:
- Lag alone → small effect
- Holiday alone → small effect
- **Lag × Holiday → large effect**

This structure is **invisible to additive explanations** but **detectable by SHAP interaction values**.


📚 Reference:  
- Bordt et al. (2024), *Shapley Interaction Quantification*  
  https://arxiv.org/abs/2410.01649

---

## 5. Noise, Seasonality, and Stability


### 5.1 Noise

Additive noise per series:

$$
\varepsilon_t \sim \mathcal{N}(0, \Sigma)
$$

Allows control over:
- Signal-to-noise ratio
- Forecast difficulty


### 5.2 Seasonality

Seasonality can be introduced via:
- Exogenous sinusoids
- Seasonal dummy variables
- Periodic intercepts

Example:

$$
Y_i(t) += \gamma \sin\left(\frac{2\pi t}{52}\right)
$$

---

## 6. Python Implementation Guidance

### 6.1 High-Level Algorithm

1. Configure:
   - $k, p, s, T$
   - Coefficient matrices $\Phi_{\ell}, B_r$
2. Generate exogenous signals $X_t$
3. Initialize first $p$ observations
4. Iterate forward in time:
   ```python
   for t in range(p, T):
     Y[:, t] = c
     for l in range(1, p+1):
       Y[:, t] += Phi[l-1] @ Y[:, t-l]
     Y[:, t] += B0 @ X[t]
     Y[:, t] += interaction_term(t)
     Y[:, t] += np.random.normal(0, sigma, size=k)

### 6.2 Design Recommendations

- **Use block-structured $\Phi$ matrices** to control which products interact
- **Keep AR roots inside the unit circle** for stability
- **Store ground-truth influence metadata** for later evaluation
- **Generate feature-engineered lags** explicitly for tree models
- **Keep time index abstract** (dates can be added later)

---

## 7. Why This Works for SHAP Interaction Analysis

This framework guarantees:

- Known causal structure
- Known interaction structure
- Known cross-series effects
- Long-term dependencies

As a result:

- *Additive SHAP* &rarr; insufficient
- *SHAP interaction values* &rarr; correctly identify:
  - Lag $\times$ exogenous
  - Cross-series $\times$ lag
  - Event-driven amplification effects

📚 **Reference:**

- Lundberg & Lee (2017), SHAP  
  https://arxiv.org/abs/1705.07874

---

## 8. Summary

This VARX-based generator with explicit interaction terms provides:

- **Full configurability** (series count, horizon, frequency)
- **Ground-truth interpretability**
- **Compatibility with tree-based forecasting models**
- **A principled benchmark for ShapIQ interaction recovery**

It is well suited as the core abstraction for a synthetic data generation library aimed at explainable global forecasting models.


## Synthetic Multivariate Time Series Generation

To create rich synthetic demand data for multiple products, one can use a Vector Autoregressive (VAR) framework with exogenous inputs. In a VAR($p$) model, each series depends on its own past values and those of the other series. For example, with $k$ products (series) one can write for time $t$:

$$
Y_t = c + \sum_{l=1}^p \Phi_l Y_{t-l} + \varepsilon_t,
$$

where $Y_t$ is a $k$-vector of demands, $c$ a constant, each $\Phi_l$ is a $k\times k$ coefficient matrix capturing self- and cross-lag effects, and $\varepsilon_t$ is noise. This is a natural extension of the univariate AR model to multiple series. By allowing off-diagonal entries in the $\Phi_l$ matrices, one encodes bidirectional cross-series influences: e.g. product A’s lagged demand can raise or lower product B’s current demand and vice versa.

### Exogenous Effects (Holidays, Weather, etc.)

Exogenous factors can be included alongside the VAR dynamics (a VARX model). For instance, let $X_t$ be a vector of known external covariates (holiday indicator, temperature, etc.) possibly with lags. In compact form one can write:

$$
Y = \Phi Z + BX + E,
$$

where $Z$ stacks the lagged values of $Y$, $X$ stacks lagged exogenous values, and $\Phi,B$ are coefficient matrices. Concretely, the model may be written as:

$$
Y_t = c + \sum_{l=1}^p \Phi_l Y_{t-l} + \sum_{l=0}^s B_l X_{t-l} + \varepsilon_t.
$$

Here $X_t$ could include, for example, a binary holiday flag (1 on a holiday/weekend, 0 otherwise) and a continuous synthetic temperature. Known calendar events (holidays) can be injected deterministically (e.g. set $X_{\text{holiday}}(t)=1$ on specific dates), while weather-like signals can be generated as smooth periodic functions (e.g. a yearly sine wave plus noise). For daily data, one might include both annual seasonality (e.g. $\propto\sin(2\pi t/365)$ for temperature) and weekly effects (e.g. a 0/1 “weekend” flag).

By construction, this setup makes each product’s demand depend on its own history (autoregressive terms), on other products (cross-lags in $\Phi$), and on external events ($B,X_t$). The number of series $k$, the AR lag order $p$, and the lag range $s$ for exogenous factors are all configurable. One can also include a long-term trend (e.g. slowly changing intercept $c$ or drift) or seasonal intercepts (monthly or weekly dummies) as needed.

### Interaction Effects for Shapley Analysis

To ensure that post hoc explainers like Shapley interaction values (ShapIQ) can recover meaningful combined influences, one should introduce explicit non-additive terms. For example, multiply two factors together rather than add them. A simple approach is to include terms like

$$
Y_i(t) += \alpha H(t) \times Y_j(t-\ell),
$$

where $H(t)$ is a holiday indicator and $Y_j(t-\ell)$ a lagged series of product $j$. This creates a synergy effect: e.g. if $H=1$ (holiday) and $Y_j$ is high, then $Y_i$ gets an extra boost $\alpha$. In general, one can include engineered features such as pairwise products of covariates or nonlinear functions of lags to embed interactions. As illustrated in practice, multiplying trend and seasonality can amplify the effect of each component, and a similar idea applies here. By designing at least some terms multiplicatively (or via thresholds, saturations, etc.), Shapley interaction values will detect that the joint contribution of those features is larger than the sum of individual effects.

#### Summary of model components:

- **Autoregressive (AR) lags:** $Y_{i}(t)$ depends on $Y_{i}(t-1),...,Y_{i}(t-p)$ (own past).
- **Cross-series effects:** $Y_{i}(t)$ depends on $Y_{j}(t-\ell)$ for $j\neq i$ (bidirectional interactions via $\Phi$).
- **Exogenous signals:** known events $H(t)$ (holidays/weekends), synthetic $T(t)$ (temperature), etc., entering linearly or interactively.
- **Noise:** add Gaussian (or other) noise to each series.

### Implementation Tips (Python)

To implement this in Python:

- Use NumPy arrays or pandas DataFrames indexed by time steps. Pre-generate a time grid of length $T$ (e.g. $T\approx365\times$years for daily data).
- Initialize each series with some starting values (e.g. small random or steady-state values for the first $p$ steps).
- Loop forward from $t=p$ to $T-1$, computing each $Y_i(t)$ by applying the model formula. For example:

```python
for t in range(p, T):
    for l in range(1, p+1):
        Y[:,t] += Phi[l-1] @ Y[:,t-l]    # AR and cross terms
    Y[:,t] += B0*H[t] + B1*T[t]          # add exogenous (holiday, temp) 
    Y[:,t] += np.random.normal(0, sigma, size=k)  # add noise
```

Be sure to seed the random generator for reproducibility. You can also vectorize the computation by stacking lagged data matrices (though a loop is easiest conceptually). For large $k$ or $T$, consider libraries like statsmodels: its VARProcess object can simulate a VAR with given coefficients, or you can fit a toy VAR model with known parameters and call `simulate_var()`.

- **Feature scaling:** If using models like Random Forest/XGBoost, you may standardize or normalize the series. But when generating, ensure numerical stability (e.g. keep AR roots inside unit circle if stationarity is desired).
- **Seasonality/exogenous generation:** Create arrays for $H(t)$ and $T(t)$ ahead of time. For holidays, set specific indices to 1. For a temperature-like series, use a sinusoid plus small noise:

```python
days = np.arange(T)
temp = 10 + 15*np.sin(2*np.pi*days/365) + np.random.normal(0, 2, size=T)
```

By configuring the number of series $k$, the orders $p,s$, and the coefficient matrices ($\Phi_l$, $B_l$), one can flexibly generate multivariate time series of arbitrary length and complexity. The result will be synthetic demand curves that exhibit specified own-lag trends, cross-product influences, seasonal patterns, and event-driven spikes. Such datasets – with known causal and interaction structure – are ideal for training forecasting models (e.g. Random Forest, Gradient Boosting) and then verifying that post-hoc explainers (like shapley interaction values) recover the injected patterns.

#### Sources

- Vector autoregression (VAR) is a standard multivariate time-series model: https://faculty.washington.edu/ezivot/econ584/notes/varModels.pdf
- A VAR with exogenous inputs (VARX) augments this with external factors: https://arxiv.org/pdf/1711.03623
- Shapley interaction values quantify the joint effect of feature pairs, so adding multiplicative terms (interactions) in the data makes them detectable: https://arxiv.org/abs/2410.01649, https://ydata.ai/resources/simple-synthetic-time-series-data.html
