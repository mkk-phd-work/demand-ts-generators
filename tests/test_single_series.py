"""Tests for single series generator."""

import pandas as pd

from demand_ts_generators.single_series import SingleSeriesGenerator


def test_single_series_generator_initialization() -> None:
    """Test single series generator initialization."""
    generator = SingleSeriesGenerator(seed=42, length=100, freq="D")
    assert generator.seed == 42
    assert generator.length == 100
    assert generator.freq == "D"


def test_single_series_generator_generate() -> None:
    """Test single series generation."""
    generator = SingleSeriesGenerator(seed=42, length=100, freq="D")
    data = generator.generate()

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 100
    assert "value" in data.columns
    assert isinstance(data.index, pd.DatetimeIndex)


def test_single_series_generator_reproducibility() -> None:
    """Test that generation is reproducible with same seed."""
    generator1 = SingleSeriesGenerator(seed=42, length=100)
    generator2 = SingleSeriesGenerator(seed=42, length=100)

    data1 = generator1.generate()
    data2 = generator2.generate()

    pd.testing.assert_frame_equal(data1, data2)


def test_single_series_generator_get_config() -> None:
    """Test get_config method."""
    generator = SingleSeriesGenerator(seed=42, length=100, freq="H")
    config = generator.get_config()

    assert config["seed"] == 42
    assert config["length"] == 100
    assert config["freq"] == "H"


# TODO: Add tests for trend, seasonality, and noise parameters once implemented
# TODO: Add tests for different frequency types
# TODO: Add tests for edge cases (e.g., length=1, negative values)
