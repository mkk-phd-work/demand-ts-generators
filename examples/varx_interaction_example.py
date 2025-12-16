"""
Example: Generating multivariate time series with VARX and interaction effects.

This example demonstrates how to use MultiSeriesInteractionGenerator to create
synthetic demand data with known ground-truth effects for explainability analysis.
"""

import numpy as np
import matplotlib.pyplot as plt
from demand_ts_generators.multi_series_interaction import MultiSeriesInteractionGenerator


def main():
    # Initialize generator for 3 products with 2 AR lags
    generator = MultiSeriesInteractionGenerator(
        n_series=3,
        ar_order=2,
        exog_order=1,
        seed=42
    )
    
    # Configure coefficients (optional - random if not specified)
    # Here we explicitly set up cross-series effects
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
    
    generator.configure_coefficients(
        phi_matrices=[phi1, phi2],
        ensure_stationarity=True
    )
    
    # Add explicit interaction effects
    # Interaction 1: Series 1 demand spikes on holidays when Series 0 was high
    generator.add_interaction_effect(
        series_i=1,
        series_j=0,
        lag=1,
        exog_index=0,  # holiday indicator
        strength=0.5,
        interaction_type="multiplicative"
    )
    
    # Interaction 2: Series 2 responds to temperature when Series 1 was high
    generator.add_interaction_effect(
        series_i=2,
        series_j=1,
        lag=1,
        exog_index=1,  # temperature
        strength=0.02,
        interaction_type="multiplicative"
    )
    
    # Generate 2 years of daily data
    n_steps = 365 * 2
    data = generator.generate(
        n_steps=n_steps,
        freq="D",
        start_date="2023-01-01"
    )
    
    print("Generated data shape:", data.shape)
    print("\nFirst few rows:")
    print(data.head())
    
    print("\n" + "="*60)
    print("Ground Truth Summary:")
    print("="*60)
    summary = generator.get_ground_truth_summary()
    
    print("\nAR Effects (diagonal of Φ matrices):")
    for lag, effects in summary["ar_effects"].items():
        print(f"  {lag}: {[f'{e:.3f}' for e in effects]}")
    
    print("\nCross-Series Effects:")
    for lag, matrix in summary["cross_series_effects"].items():
        print(f"  {lag}:")
        for i, row in enumerate(matrix):
            print(f"    Series {i}: {[f'{v:.3f}' for v in row]}")
    
    print("\nInteraction Effects:")
    for name, effect in summary["interactions"].items():
        print(f"  {name}:")
        print(f"    Series {effect['series_i']} ← Series {effect['series_j']}(t-{effect['lag']}) × Exog[{effect['exog_index']}]")
        print(f"    Strength: {effect['strength']:.3f}, Type: {effect['type']}")
    
    # Plot the generated series
    fig, axes = plt.subplots(5, 1, figsize=(12, 10), sharex=True)
    
    # Plot each series
    for i in range(3):
        axes[i].plot(data.index, data[f'series_{i}'], label=f'Series {i}')
        axes[i].set_ylabel('Demand')
        axes[i].legend()
        axes[i].grid(True, alpha=0.3)
    
    # Plot exogenous variables
    axes[3].plot(data.index, data['holiday'], label='Holiday', color='orange')
    axes[3].set_ylabel('Holiday')
    axes[3].legend()
    axes[3].grid(True, alpha=0.3)
    
    axes[4].plot(data.index, data['temperature'], label='Temperature', color='red')
    axes[4].set_ylabel('Temperature')
    axes[4].set_xlabel('Date')
    axes[4].legend()
    axes[4].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('varx_interaction_example.png', dpi=150, bbox_inches='tight')
    print("\nPlot saved as 'varx_interaction_example.png'")
    
    # Save data to CSV
    data.to_csv('varx_synthetic_data.csv')
    print("Data saved as 'varx_synthetic_data.csv'")


if __name__ == "__main__":
    main()
