"""
Example demonstrating VAR process with negative demand values and substitution effects.

This example shows how to use the MultiSeriesDependentGenerator to create time series
with:
1. Lagged temporal dependencies through VAR coefficients
2. Instantaneous substitution effects through negative covariances
3. Handling of negative demand values

"""

import numpy as np
import pandas as pd
from demand_ts_generators import MultiSeriesDependentGenerator

# Example 1: Two substitute products with negative covariance
print("=" * 80)
print("Example 1: Two Substitute Products (e.g., Coca-Cola vs Pepsi)")
print("=" * 80)

generator = MultiSeriesDependentGenerator(
    seed=42,
    num_series=2,
    length=365,
    freq="D",
    series_names=["coca_cola", "pepsi"],
    base_value=100.0,
)

# Define VAR(1) coefficients
# Each product has moderate persistence (0.6 on diagonal)
# Small cross-effects (0.1 off-diagonal)
A1 = np.array([
    [0.6, 0.1],  # Coca-Cola depends on its past (0.6) and Pepsi's past (0.1)
    [0.1, 0.6]   # Pepsi depends on its past (0.6) and Coca-Cola's past (0.1)
])

# Define negative covariance for substitution effect
# When Coca-Cola gets a positive shock, Pepsi tends to get a negative shock
cov_matrix = np.array([
    [10.0, -4.0],  # Negative covariance indicates substitution
    [-4.0, 10.0]
])

data = generator.generate(var_coefs=[A1], error_cov=cov_matrix)

print(f"\nGenerated {len(data)} days of demand data")
print("\nFirst 10 days:")
print(data.head(10))
print("\nLast 10 days:")
print(data.tail(10))
print("\nSummary statistics:")
print(data.describe())
print(f"\nCorrelation between products: {data.corr().iloc[0, 1]:.3f}")
print("(Negative correlation indicates substitution effect)")

# Example 2: Three products with complex dependencies
print("\n" + "=" * 80)
print("Example 2: Three Products with Complex Dependencies")
print("=" * 80)

generator = MultiSeriesDependentGenerator(
    seed=42,
    num_series=3,
    length=200,
    freq="D",
    series_names=["product_a", "product_b", "product_c"],
    base_value=100.0,
)

# Define VAR(1) coefficients with asymmetric dependencies
A1 = np.array([
    [0.5, 0.2, 0.0],  # Product A depends on A and B
    [0.1, 0.5, 0.1],  # Product B depends on all three
    [0.0, 0.1, 0.5]   # Product C depends on B and C
])

# Complex covariance structure:
# - Product A and B are substitutes (negative covariance)
# - Product A and C are complements (positive covariance)
# - Product B and C are independent (zero covariance)
cov_matrix = np.array([
    [10.0, -3.0, 2.0],   # A substitutes B, complements C
    [-3.0, 10.0, 0.0],   # B substitutes A, independent of C
    [2.0, 0.0, 10.0]     # C complements A, independent of B
])

data = generator.generate(var_coefs=[A1], error_cov=cov_matrix)

print(f"\nGenerated {len(data)} days of demand data")
print("\nFirst 5 days:")
print(data.head(5))
print("\nSummary statistics:")
print(data.describe())
print("\nCorrelation matrix:")
print(data.corr())
print("\nInterpretation:")
print("  - Negative correlation between A and B: Substitution effect")
print("  - Positive correlation between A and C: Complementary effect")
print("  - Near-zero correlation between B and C: Independence")

# Example 3: Allowing vs. clipping negative demand values
print("\n" + "=" * 80)
print("Example 3: Handling Negative Demand Values")
print("=" * 80)

generator = MultiSeriesDependentGenerator(
    seed=123,
    num_series=2,
    length=100,
    series_names=["product_x", "product_y"],
    base_value=50.0,  # Lower base value to increase chance of negatives
)

# Strong substitution effect with high variance
A1 = np.array([
    [0.3, 0.4],
    [0.4, 0.3]
])

cov_matrix = np.array([
    [30.0, -20.0],  # Strong negative covariance
    [-20.0, 30.0]
])

# Generate with negative values allowed
data_with_negatives = generator.generate(
    var_coefs=[A1], error_cov=cov_matrix, allow_negative=True
)

# Generate with negative values clipped to zero
generator.set_seed(123)  # Reset seed for fair comparison
data_clipped = generator.generate(
    var_coefs=[A1], error_cov=cov_matrix, allow_negative=False
)

print("\nWith negative values allowed:")
print(f"  Minimum value: {data_with_negatives.min().min():.2f}")
print(f"  Maximum value: {data_with_negatives.max().max():.2f}")
print(f"  Number of negative values: {(data_with_negatives < 0).sum().sum()}")

print("\nWith negative values clipped to zero:")
print(f"  Minimum value: {data_clipped.min().min():.2f}")
print(f"  Maximum value: {data_clipped.max().max():.2f}")
print(f"  Number of zero values: {(data_clipped == 0).sum().sum()}")

print("\nInterpretation:")
print("  - Negative demand can represent returns, cancellations, or net inventory changes")
print("  - Clipping to zero enforces physical non-negativity constraint")
print("  - Choice depends on the specific application and interpretation of 'demand'")

# Example 4: Higher-order VAR process
print("\n" + "=" * 80)
print("Example 4: VAR(2) Process with Two Lags")
print("=" * 80)

generator = MultiSeriesDependentGenerator(
    seed=42,
    num_series=2,
    length=100,
    series_names=["series_1", "series_2"],
)

# Define VAR(2) coefficients
A1 = np.array([
    [0.5, 0.1],
    [0.1, 0.5]
])

A2 = np.array([
    [0.2, 0.05],
    [0.05, 0.2]
])

cov_matrix = np.array([
    [10.0, -2.0],
    [-2.0, 10.0]
])

data = generator.generate(var_coefs=[A1, A2], error_cov=cov_matrix)

print(f"\nGenerated {len(data)} observations")
print("\nFirst 10 observations:")
print(data.head(10))
print("\nSummary statistics:")
print(data.describe())
print("\nNote: VAR(2) captures more complex temporal dynamics with two lags")

print("\n" + "=" * 80)
print("Examples completed successfully!")
print("=" * 80)
