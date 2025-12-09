"""Tests for multi-series dependent generator."""

import pandas as pd

from demand_ts_generators.multi_series_dependent import MultiSeriesDependentGenerator


def test_multi_series_dependent_initialization() -> None:
    """Test multi-series dependent generator initialization."""
    generator = MultiSeriesDependentGenerator(seed=42, num_series=5, length=100)
    assert generator.seed == 42
    assert generator.num_series == 5
    assert generator.length == 100
    assert len(generator.series_names) == 5
    assert generator.dependencies == []


def test_multi_series_dependent_with_dependencies() -> None:
    """Test initialization with dependencies."""
    deps = [("series_0", "series_1"), ("series_0", "series_2")]
    generator = MultiSeriesDependentGenerator(
        seed=42, num_series=3, dependencies=deps
    )
    assert generator.dependencies == deps


def test_multi_series_dependent_generate() -> None:
    """Test multi-series dependent generation."""
    generator = MultiSeriesDependentGenerator(seed=42, num_series=5, length=100)
    data = generator.generate()

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 100
    assert len(data.columns) == 5
    assert isinstance(data.index, pd.DatetimeIndex)


def test_multi_series_dependent_reproducibility() -> None:
    """Test that generation is reproducible with same seed."""
    deps = [("series_0", "series_1")]
    generator1 = MultiSeriesDependentGenerator(
        seed=42, num_series=3, length=50, dependencies=deps
    )
    generator2 = MultiSeriesDependentGenerator(
        seed=42, num_series=3, length=50, dependencies=deps
    )

    data1 = generator1.generate()
    data2 = generator2.generate()

    pd.testing.assert_frame_equal(data1, data2)


def test_multi_series_dependent_get_config() -> None:
    """Test get_config method."""
    deps = [("series_0", "series_1")]
    generator = MultiSeriesDependentGenerator(
        seed=42, num_series=3, length=100, freq="H", dependencies=deps
    )
    config = generator.get_config()

    assert config["seed"] == 42
    assert config["num_series"] == 3
    assert config["length"] == 100
    assert config["freq"] == "H"
    assert config["dependencies"] == deps


# TODO: Add tests to verify dependencies are correctly applied
# TODO: Add tests for different dependency strengths
# TODO: Add tests for circular dependency detection
# TODO: Add tests for lagged dependencies
