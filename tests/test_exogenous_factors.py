"""Tests for exogenous factors generator."""

import pandas as pd

from demand_ts_generators.exogenous_factors import ExogenousFactorsGenerator


def test_exogenous_factors_initialization() -> None:
    """Test exogenous factors generator initialization."""
    generator = ExogenousFactorsGenerator(seed=42, length=100, freq="D")
    assert generator.seed == 42
    assert generator.length == 100
    assert generator.freq == "D"
    assert generator.factor_types == ["promotion", "holiday", "temperature", "economic_index"]


def test_exogenous_factors_custom_types() -> None:
    """Test initialization with custom factor types."""
    factor_types = ["promotion", "weather_impact", "competitor_activity"]
    generator = ExogenousFactorsGenerator(
        seed=42, length=100, factor_types=factor_types
    )
    assert generator.factor_types == factor_types


def test_exogenous_factors_generate() -> None:
    """Test exogenous factors generation."""
    generator = ExogenousFactorsGenerator(seed=42, length=100, freq="D")
    data = generator.generate()

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 100
    assert list(data.columns) == ["promotion", "holiday", "temperature", "economic_index"]
    assert isinstance(data.index, pd.DatetimeIndex)


def test_exogenous_factors_promotion() -> None:
    """Test promotion factor is binary."""
    generator = ExogenousFactorsGenerator(
        seed=42, length=100, factor_types=["promotion"]
    )
    data = generator.generate()

    assert "promotion" in data.columns
    assert set(data["promotion"].unique()).issubset({0, 1})


def test_exogenous_factors_holiday() -> None:
    """Test holiday factor is binary."""
    generator = ExogenousFactorsGenerator(
        seed=42, length=100, factor_types=["holiday"]
    )
    data = generator.generate()

    assert "holiday" in data.columns
    assert set(data["holiday"].unique()).issubset({0, 1})


def test_exogenous_factors_temperature() -> None:
    """Test temperature factor is continuous."""
    generator = ExogenousFactorsGenerator(
        seed=42, length=365, factor_types=["temperature"]
    )
    data = generator.generate()

    assert "temperature" in data.columns
    # Temperature should vary (not all same value)
    assert data["temperature"].std() > 0


def test_exogenous_factors_economic_index() -> None:
    """Test economic index factor."""
    generator = ExogenousFactorsGenerator(
        seed=42, length=100, factor_types=["economic_index"]
    )
    data = generator.generate()

    assert "economic_index" in data.columns
    # Economic index should be around 100
    assert data["economic_index"].mean() > 95
    assert data["economic_index"].mean() < 105


def test_exogenous_factors_reproducibility() -> None:
    """Test that generation is reproducible with same seed."""
    generator1 = ExogenousFactorsGenerator(seed=42, length=100)
    generator2 = ExogenousFactorsGenerator(seed=42, length=100)

    data1 = generator1.generate()
    data2 = generator2.generate()

    pd.testing.assert_frame_equal(data1, data2)


def test_exogenous_factors_get_config() -> None:
    """Test get_config method."""
    factor_types = ["promotion", "temperature"]
    generator = ExogenousFactorsGenerator(
        seed=42, length=100, freq="H", factor_types=factor_types
    )
    config = generator.get_config()

    assert config["seed"] == 42
    assert config["length"] == 100
    assert config["freq"] == "H"
    assert config["factor_types"] == factor_types


def test_exogenous_factors_with_parameters() -> None:
    """Test generation with custom parameters."""
    generator = ExogenousFactorsGenerator(
        seed=42, length=100, factor_types=["promotion", "temperature"]
    )
    data = generator.generate(
        promotion_probability=0.5,
        temp_mean=25.0,
        temp_std=5.0,
    )

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 100
    assert "promotion" in data.columns
    assert "temperature" in data.columns
    # With high promotion probability, should have more promotions
    assert data["promotion"].sum() > 30


def test_exogenous_factors_all_types() -> None:
    """Test generation of all supported factor types."""
    all_types = [
        "promotion",
        "holiday",
        "temperature",
        "economic_index",
        "weather_impact",
        "competitor_activity",
        "social_media_buzz",
    ]
    generator = ExogenousFactorsGenerator(
        seed=42, length=100, factor_types=all_types
    )
    data = generator.generate()

    assert len(data.columns) == len(all_types)
    for factor_type in all_types:
        assert factor_type in data.columns


# TODO: Add tests for correlation between factors
# TODO: Add tests for custom factor types
# TODO: Add tests for edge cases (e.g., length=1)
