"""Example usage of demand-ts-generators library."""

from demand_ts_generators import (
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

    print("\n" + "=" * 80)
    print("All generators working successfully!")
    print("=" * 80)


if __name__ == "__main__":
    main()
