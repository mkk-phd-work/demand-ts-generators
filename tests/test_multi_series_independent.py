"""Tests for multi-series independent generator."""

import pandas as pd

from demand_ts_generators.multi_series_independent import MultiSeriesIndependentGenerator


def test_multi_series_independent_initialization() -> None:
    """Test multi-series independent generator initialization."""
    generator = MultiSeriesIndependentGenerator(seed=42, num_series=5, length=100)
    assert generator.seed == 42
    assert generator.num_series == 5
    assert generator.length == 100
    assert len(generator.series_names) == 5


def test_multi_series_independent_custom_names() -> None:
    """Test initialization with custom series names."""
    names = ["sales_a", "sales_b", "sales_c"]
    generator = MultiSeriesIndependentGenerator(
        seed=42, num_series=3, series_names=names
    )
    assert generator.series_names == names


def test_multi_series_independent_generate() -> None:
    """Test multi-series generation."""
    generator = MultiSeriesIndependentGenerator(seed=42, num_series=5, length=100)
    data = generator.generate()

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 100
    assert len(data.columns) == 5
    assert isinstance(data.index, pd.DatetimeIndex)


def test_multi_series_independent_reproducibility() -> None:
    """Test that generation is reproducible with same seed."""
    generator1 = MultiSeriesIndependentGenerator(seed=42, num_series=3, length=50)
    generator2 = MultiSeriesIndependentGenerator(seed=42, num_series=3, length=50)

    data1 = generator1.generate()
    data2 = generator2.generate()

    pd.testing.assert_frame_equal(data1, data2)


def test_multi_series_independent_get_config() -> None:
    """Test get_config method."""
    generator = MultiSeriesIndependentGenerator(
        seed=42, num_series=5, length=100, freq="H"
    )
    config = generator.get_config()

    assert config["seed"] == 42
    assert config["num_series"] == 5
    assert config["length"] == 100
    assert config["freq"] == "H"


def test_multi_series_independent_with_base_value() -> None:
    """Test multi-series generation with custom base value."""
    base_value = 500.0
    generator = MultiSeriesIndependentGenerator(
        seed=42, num_series=3, length=100, base_value=base_value
    )
    data = generator.generate()

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 100
    assert len(data.columns) == 3
    # Each series should have values around the base value
    for col in data.columns:
        assert data[col].mean() > base_value * 0.5
        assert data[col].mean() < base_value * 1.5


def test_multi_series_independent_with_custom_start_date() -> None:
    """Test multi-series generation with custom start date."""
    start_date = "2023-06-15"
    generator = MultiSeriesIndependentGenerator(
        seed=42, num_series=3, length=10, start_date=start_date
    )
    data = generator.generate()

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 10
    assert data.index[0] == pd.Timestamp(start_date)
    assert data.index[-1] == pd.Timestamp(start_date) + pd.Timedelta(days=9)


def test_multi_series_independent_base_value_in_config() -> None:
    """Test that base_value and start_date are included in config."""
    base_value = 250.0
    start_date = "2022-01-01"
    generator = MultiSeriesIndependentGenerator(
        seed=42, num_series=3, length=100, base_value=base_value, start_date=start_date
    )
    config = generator.get_config()

    assert config["base_value"] == base_value
    assert config["start_date"] == start_date


# TODO: Add tests for series independence verification
# TODO: Add tests for different patterns per series
# TODO: Add tests for varying lengths per series
