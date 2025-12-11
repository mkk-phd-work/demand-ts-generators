"""Tests for hierarchical grouped generator."""

import pandas as pd
import pytest

from demand_ts_generators.hierarchical import HierarchicalGroupedGenerator


def test_hierarchical_generator_initialization() -> None:
    """Test hierarchical generator initialization."""
    generator = HierarchicalGroupedGenerator(
        seed=42,
        hierarchy_levels=["region", "store"],
        num_nodes_per_level=[3, 5],
        length=100,
    )
    assert generator.seed == 42
    assert generator.hierarchy_levels == ["region", "store"]
    assert generator.num_nodes_per_level == [3, 5]
    assert generator.length == 100


def test_hierarchical_generator_default_levels() -> None:
    """Test initialization with default hierarchy levels."""
    generator = HierarchicalGroupedGenerator(seed=42)
    assert generator.hierarchy_levels == ["category", "subcategory", "product"]
    assert generator.num_nodes_per_level == [3, 5, 10]


def test_hierarchical_generator_invalid_config() -> None:
    """Test that mismatched levels and nodes raises error."""
    with pytest.raises(ValueError):
        HierarchicalGroupedGenerator(
            hierarchy_levels=["region", "store"],
            num_nodes_per_level=[3, 5, 10],  # Mismatched length
        )


def test_hierarchical_generator_generate() -> None:
    """Test hierarchical generation."""
    generator = HierarchicalGroupedGenerator(
        seed=42,
        hierarchy_levels=["region", "store"],
        num_nodes_per_level=[2, 3],
        length=50,
    )
    data = generator.generate()

    assert isinstance(data, pd.DataFrame)
    assert "value" in data.columns
    assert "date" in data.columns


def test_hierarchical_generator_reproducibility() -> None:
    """Test that generation is reproducible with same seed."""
    generator1 = HierarchicalGroupedGenerator(
        seed=42,
        hierarchy_levels=["region", "store"],
        num_nodes_per_level=[2, 3],
        length=50,
    )
    generator2 = HierarchicalGroupedGenerator(
        seed=42,
        hierarchy_levels=["region", "store"],
        num_nodes_per_level=[2, 3],
        length=50,
    )

    data1 = generator1.generate()
    data2 = generator2.generate()

    pd.testing.assert_frame_equal(data1, data2)


def test_hierarchical_generator_get_config() -> None:
    """Test get_config method."""
    generator = HierarchicalGroupedGenerator(
        seed=42,
        hierarchy_levels=["region", "store"],
        num_nodes_per_level=[2, 3],
        length=100,
        freq="H",
        aggregation_consistent=False,
    )
    config = generator.get_config()

    assert config["seed"] == 42
    assert config["hierarchy_levels"] == ["region", "store"]
    assert config["num_nodes_per_level"] == [2, 3]
    assert config["length"] == 100
    assert config["freq"] == "H"
    assert config["aggregation_consistent"] is False


def test_hierarchical_generator_with_base_value() -> None:
    """Test hierarchical generation with custom base value."""
    base_value = 500.0
    generator = HierarchicalGroupedGenerator(
        seed=42,
        hierarchy_levels=["region", "store"],
        num_nodes_per_level=[2, 3],
        length=50,
        base_value=base_value,
    )
    data = generator.generate()

    assert isinstance(data, pd.DataFrame)
    assert "value" in data.columns
    # Values should be around the base value
    assert data["value"].mean() > base_value * 0.5
    assert data["value"].mean() < base_value * 1.5


def test_hierarchical_generator_with_custom_start_date() -> None:
    """Test hierarchical generation with custom start date."""
    start_date = "2023-06-15"
    generator = HierarchicalGroupedGenerator(
        seed=42,
        hierarchy_levels=["region", "store"],
        num_nodes_per_level=[2, 3],
        length=10,
        start_date=start_date,
    )
    data = generator.generate()

    assert isinstance(data, pd.DataFrame)
    assert "date" in data.columns
    assert data["date"].min() == pd.Timestamp(start_date)
    assert data["date"].max() == pd.Timestamp(start_date) + pd.Timedelta(days=9)


def test_hierarchical_generator_base_value_in_config() -> None:
    """Test that base_value and start_date are included in config."""
    base_value = 250.0
    start_date = "2022-01-01"
    generator = HierarchicalGroupedGenerator(
        seed=42,
        hierarchy_levels=["region", "store"],
        num_nodes_per_level=[2, 3],
        length=100,
        base_value=base_value,
        start_date=start_date,
    )
    config = generator.get_config()

    assert config["base_value"] == base_value
    assert config["start_date"] == start_date


# TODO: Add tests for aggregation consistency
# TODO: Add tests for proper hierarchy structure
# TODO: Add tests for bottom-up and top-down reconciliation
# TODO: Add tests for different aggregation methods
