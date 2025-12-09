"""Example usage of demand-ts-generators library."""

from demand_ts_generators import (
    ExogenousFactorsGenerator,
    HierarchicalGroupedGenerator,
    MultiSeriesDependentGenerator,
    MultiSeriesIndependentGenerator,
    SingleSeriesGenerator,
)


def main() -> None:
    """Demonstrate basic usage of all generators."""
    print("=" * 80)
    print("demand-ts-generators - Example Usage")
    print("=" * 80)

    # Single Series Example
    print("\n1. Single Series Generator")
    print("-" * 40)
    single_gen = SingleSeriesGenerator(seed=42, length=10, freq="D")
    single_data = single_gen.generate()
    print(single_data)
    print(f"Shape: {single_data.shape}")

    # Multi-Series Independent Example
    print("\n2. Multi-Series Independent Generator")
    print("-" * 40)
    multi_indep_gen = MultiSeriesIndependentGenerator(
        seed=42, num_series=3, length=10, freq="D"
    )
    multi_indep_data = multi_indep_gen.generate()
    print(multi_indep_data)
    print(f"Shape: {multi_indep_data.shape}")

    # Multi-Series Dependent Example
    print("\n3. Multi-Series Dependent Generator")
    print("-" * 40)
    dependencies = [("series_0", "series_1")]
    multi_dep_gen = MultiSeriesDependentGenerator(
        seed=42, num_series=3, length=10, dependencies=dependencies
    )
    multi_dep_data = multi_dep_gen.generate()
    print(multi_dep_data)
    print(f"Shape: {multi_dep_data.shape}")

    # Hierarchical Example
    print("\n4. Hierarchical Grouped Generator")
    print("-" * 40)
    hier_gen = HierarchicalGroupedGenerator(
        seed=42,
        hierarchy_levels=["region", "store"],
        num_nodes_per_level=[2, 3],
        length=5,
    )
    hier_data = hier_gen.generate()
    print(hier_data.head(15))
    print(f"Shape: {hier_data.shape}")

    # Exogenous Factors Example
    print("\n5. Exogenous Factors Generator")
    print("-" * 40)
    exog_gen = ExogenousFactorsGenerator(
        seed=42,
        length=10,
        factor_types=["promotion", "holiday", "temperature"],
    )
    exog_data = exog_gen.generate()
    print(exog_data)
    print(f"Shape: {exog_data.shape}")

    # Single Series with Exogenous Factors
    print("\n6. Single Series with Exogenous Factors")
    print("-" * 40)
    exog_gen = ExogenousFactorsGenerator(
        seed=42, length=10, factor_types=["promotion", "temperature"]
    )
    exog_factors = exog_gen.generate()
    
    demand_gen = SingleSeriesGenerator(seed=42, length=10)
    demand_data = demand_gen.generate(
        exogenous_factors=exog_factors,
        exog_weights={"promotion": 2.0, "temperature": 0.5},
        trend=0.1,
        seasonality=True,
    )
    print("Demand with exogenous factors:")
    print(demand_data)
    print(f"Shape: {demand_data.shape}")

    print("\n" + "=" * 80)
    print("All generators working successfully!")
    print("=" * 80)


if __name__ == "__main__":
    main()
