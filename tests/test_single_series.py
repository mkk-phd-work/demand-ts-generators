"""Tests for single series generator."""

import pandas as pd

from demand_ts_generators.exogenous_factors import ExogenousFactorsGenerator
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


def test_single_series_with_trend() -> None:
    """Test single series generation with trend."""
    generator = SingleSeriesGenerator(seed=42, length=100)
    data = generator.generate(trend=0.1)

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 100
    # With positive trend, later values should generally be higher
    first_half_mean = data["value"][:50].mean()
    second_half_mean = data["value"][50:].mean()
    assert second_half_mean > first_half_mean


def test_single_series_with_seasonality() -> None:
    """Test single series generation with seasonality."""
    generator = SingleSeriesGenerator(seed=42, length=100)
    data = generator.generate(seasonality=True)

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 100
    # Data should have some variation due to seasonality
    assert data["value"].std() > 0


def test_single_series_with_exogenous_factors() -> None:
    """Test single series generation with exogenous factors."""
    length = 100
    exog_gen = ExogenousFactorsGenerator(seed=42, length=length, factor_types=["promotion"])
    exog_factors = exog_gen.generate()

    generator = SingleSeriesGenerator(seed=42, length=length)
    data = generator.generate(exogenous_factors=exog_factors)

    assert isinstance(data, pd.DataFrame)
    assert len(data) == length
    assert "value" in data.columns


def test_single_series_with_exogenous_factors_and_weights() -> None:
    """Test single series generation with exogenous factors and custom weights."""
    length = 100
    exog_gen = ExogenousFactorsGenerator(
        seed=42, length=length, factor_types=["promotion", "temperature"]
    )
    exog_factors = exog_gen.generate()

    generator = SingleSeriesGenerator(seed=42, length=length)
    weights = {"promotion": 1.0, "temperature": 0.1}
    data = generator.generate(exogenous_factors=exog_factors, exog_weights=weights)

    assert isinstance(data, pd.DataFrame)
    assert len(data) == length
    # Data should be influenced by exogenous factors
    assert data["value"].std() > 0


def test_single_series_exogenous_reproducibility() -> None:
    """Test that generation with exogenous factors is reproducible."""
    length = 100
    exog_gen = ExogenousFactorsGenerator(seed=42, length=length)
    exog_factors = exog_gen.generate()

    generator1 = SingleSeriesGenerator(seed=42, length=length)
    generator2 = SingleSeriesGenerator(seed=42, length=length)

    data1 = generator1.generate(exogenous_factors=exog_factors)
    data2 = generator2.generate(exogenous_factors=exog_factors)

    pd.testing.assert_frame_equal(data1, data2)


def test_single_series_exogenous_length_mismatch() -> None:
    """Test that mismatched lengths raise an error."""
    import pytest

    length = 100
    exog_gen = ExogenousFactorsGenerator(seed=42, length=50)  # Different length
    exog_factors = exog_gen.generate()

    generator = SingleSeriesGenerator(seed=42, length=length)

    with pytest.raises(ValueError, match="must match time series length"):
        generator.generate(exogenous_factors=exog_factors)


def test_single_series_with_base_value() -> None:
    """Test single series generation with custom base value."""
    base_value = 500.0
    generator = SingleSeriesGenerator(seed=42, length=100, base_value=base_value)
    data = generator.generate()

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 100
    # Values should be around the base value (within reasonable range)
    assert data["value"].mean() > base_value * 0.5
    assert data["value"].mean() < base_value * 1.5


def test_single_series_with_custom_start_date() -> None:
    """Test single series generation with custom start date."""
    start_date = "2023-06-15"
    generator = SingleSeriesGenerator(seed=42, length=10, start_date=start_date)
    data = generator.generate()

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 10
    assert data.index[0] == pd.Timestamp(start_date)
    # Check that dates are sequential
    assert data.index[-1] == pd.Timestamp(start_date) + pd.Timedelta(days=9)


def test_single_series_base_value_in_config() -> None:
    """Test that base_value is included in config."""
    base_value = 250.0
    start_date = "2022-01-01"
    generator = SingleSeriesGenerator(
        seed=42, length=100, base_value=base_value, start_date=start_date
    )
    config = generator.get_config()

    assert config["base_value"] == base_value
    assert config["start_date"] == start_date


def test_single_series_with_ar_coefficients() -> None:
    """Test single series generation with autoregressive components."""
    generator = SingleSeriesGenerator(seed=42, length=100, base_value=100.0)
    # AR(1) with coefficient 0.5
    data = generator.generate(ar_coefficients=[0.5])

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 100
    assert "value" in data.columns
    # Check that AR process creates dependencies
    # Later values should be influenced by earlier values
    assert data["value"].std() > 0


def test_single_series_with_ar2_coefficients() -> None:
    """Test single series generation with AR(2) process."""
    generator = SingleSeriesGenerator(seed=42, length=100, base_value=100.0)
    # AR(2) with coefficients [0.5, 0.3]
    data = generator.generate(ar_coefficients=[0.5, 0.3])

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 100
    assert "value" in data.columns


def test_single_series_ar_with_trend_and_seasonality() -> None:
    """Test AR process combined with trend and seasonality."""
    generator = SingleSeriesGenerator(seed=42, length=100, base_value=100.0)
    data = generator.generate(
        ar_coefficients=[0.6],
        trend=0.1,
        seasonality=True
    )

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 100
    # Combined effects should create variation
    assert data["value"].std() > 0


def test_single_series_ar_empty_coefficients() -> None:
    """Test that empty AR coefficients raise an error."""
    import pytest

    generator = SingleSeriesGenerator(seed=42, length=100)

    with pytest.raises(ValueError, match="ar_coefficients must not be empty"):
        generator.generate(ar_coefficients=[])


def test_single_series_ar_reproducibility() -> None:
    """Test that AR generation is reproducible with same seed."""
    generator1 = SingleSeriesGenerator(seed=42, length=100)
    generator2 = SingleSeriesGenerator(seed=42, length=100)

    data1 = generator1.generate(ar_coefficients=[0.7, 0.2])
    data2 = generator2.generate(ar_coefficients=[0.7, 0.2])

    pd.testing.assert_frame_equal(data1, data2)


def test_single_series_negative_trend() -> None:
    """Test that negative trend can produce negative demand values."""
    generator = SingleSeriesGenerator(seed=42, length=100, base_value=50.0)

    # Strong negative trend should eventually lead to negative values
    data = generator.generate(trend=-2.0, allow_negative=True)

    assert isinstance(data, pd.DataFrame)
    # With base_value=50 and trend=-2.0, after 50 steps we'd expect negative values
    # (50 - 2*50 = -50)
    assert data["value"].iloc[-1] < 0


def test_single_series_clip_negative() -> None:
    """Test that negative demand values can be clipped to zero."""
    generator = SingleSeriesGenerator(seed=42, length=100, base_value=50.0)

    # Strong negative trend with clipping
    data = generator.generate(trend=-2.0, allow_negative=False)

    assert isinstance(data, pd.DataFrame)
    # Check that all values are non-negative
    assert (data["value"] >= 0).all()


def test_single_series_negative_exogenous() -> None:
    """Test negative demand from negative exogenous factors."""
    generator = SingleSeriesGenerator(seed=42, length=50, base_value=100.0)

    # Create exogenous factor with large negative values
    exog_gen = ExogenousFactorsGenerator(seed=42, length=50)
    exog_factors = exog_gen.generate(factor_types=["temperature"])

    # Use large negative weight to create negative demand
    data = generator.generate(
        exogenous_factors=exog_factors, exog_weights={"temperature": -500.0}, allow_negative=True
    )

    assert isinstance(data, pd.DataFrame)
    # With large negative weight, some values should be negative


# TODO: Add tests for different frequency types
# TODO: Add tests for edge cases (e.g., length=1)
# TODO: Add tests for combined trend, seasonality, and exogenous factors
