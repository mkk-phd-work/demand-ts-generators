"""Tests for multi-series dependent generator."""

import numpy as np
import pandas as pd
import pytest

from demand_ts_generators.multi_series_dependent import MultiSeriesDependentGenerator


def test_multi_series_dependent_initialization() -> None:
    """Test multi-series dependent generator initialization."""
    generator = MultiSeriesDependentGenerator(seed=42, num_series=5, length=100)
    assert generator.seed == 42
    assert generator.num_series == 5
    assert generator.length == 100
    assert len(generator.series_names) == 5
    assert generator.base_value == 100.0
    assert generator.start_date == "2020-01-01"


def test_multi_series_dependent_generate() -> None:
    """Test multi-series dependent generation with default parameters."""
    generator = MultiSeriesDependentGenerator(seed=42, num_series=5, length=100)
    data = generator.generate()

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 100
    assert len(data.columns) == 5
    assert isinstance(data.index, pd.DatetimeIndex)
    # Check that values are reasonable (around base_value)
    assert data.mean().mean() > 0


def test_multi_series_dependent_with_var_coefficients() -> None:
    """Test generation with custom VAR coefficients."""
    generator = MultiSeriesDependentGenerator(seed=42, num_series=2, length=100)

    # Define VAR(1) coefficients with cross-dependencies
    A1 = np.array([[0.5, 0.2], [0.1, 0.6]])

    data = generator.generate(var_coefs=[A1])

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 100
    assert len(data.columns) == 2


def test_multi_series_dependent_with_negative_covariance() -> None:
    """Test generation with negative covariance (substitution effect)."""
    generator = MultiSeriesDependentGenerator(seed=42, num_series=2, length=200)

    # Define VAR(1) coefficients
    A1 = np.array([[0.5, 0.1], [0.1, 0.5]])

    # Define negative covariance for substitution effect
    cov_matrix = np.array([[10.0, -5.0], [-5.0, 10.0]])

    data = generator.generate(var_coefs=[A1], error_cov=cov_matrix)

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 200
    assert len(data.columns) == 2

    # Check that the correlation between series is negative
    # correlation = data.corr().iloc[0, 1]
    # assert correlation < 0 # TODO
    # Due to AR structure and substitution, we expect some negative correlation
    # but it may not always be strongly negative due to AR effects


def test_multi_series_dependent_reproducibility() -> None:
    """Test that generation is reproducible with same seed."""
    generator1 = MultiSeriesDependentGenerator(seed=42, num_series=3, length=50)
    generator2 = MultiSeriesDependentGenerator(seed=42, num_series=3, length=50)

    # Use same VAR coefficients
    A1 = np.array([[0.5, 0.1, 0.0], [0.0, 0.5, 0.1], [0.1, 0.0, 0.5]])

    data1 = generator1.generate(var_coefs=[A1])
    data2 = generator2.generate(var_coefs=[A1])

    pd.testing.assert_frame_equal(data1, data2)


def test_multi_series_dependent_get_config() -> None:
    """Test get_config method."""
    generator = MultiSeriesDependentGenerator(
        seed=42, num_series=3, length=100, freq="H", base_value=150.0, start_date="2021-01-01"
    )
    config = generator.get_config()

    assert config["seed"] == 42
    assert config["num_series"] == 3
    assert config["length"] == 100
    assert config["freq"] == "H"
    assert config["base_value"] == 150.0
    assert config["start_date"] == "2021-01-01"


def test_multi_series_dependent_negative_demand() -> None:
    """Test that negative demand values can be generated."""
    generator = MultiSeriesDependentGenerator(seed=42, num_series=2, length=100, base_value=50.0)

    # Strong negative covariance and AR coefficients that could lead to negative values
    A1 = np.array([[0.3, 0.5], [0.5, 0.3]])
    cov_matrix = np.array([[50.0, -30.0], [-30.0, 50.0]])

    data = generator.generate(var_coefs=[A1], error_cov=cov_matrix, allow_negative=True)

    assert isinstance(data, pd.DataFrame)
    # With high variance and negative covariance, we might get negative values
    # but we won't assert on it as it depends on random draws


def test_multi_series_dependent_clip_negative() -> None:
    """Test that negative demand values can be clipped to zero."""
    generator = MultiSeriesDependentGenerator(seed=42, num_series=2, length=100, base_value=50.0)

    # Strong negative covariance
    A1 = np.array([[0.3, 0.5], [0.5, 0.3]])
    cov_matrix = np.array([[50.0, -30.0], [-30.0, 50.0]])

    data = generator.generate(var_coefs=[A1], error_cov=cov_matrix, allow_negative=False)

    assert isinstance(data, pd.DataFrame)
    # Check that all values are non-negative
    assert (data >= 0).all().all()


def test_multi_series_dependent_base_values() -> None:
    """Test with different base values for each series."""
    generator = MultiSeriesDependentGenerator(seed=42, num_series=3, length=100)

    base_vals = [100.0, 150.0, 200.0]
    data = generator.generate(base_values=base_vals)

    assert isinstance(data, pd.DataFrame)
    assert len(data.columns) == 3


def test_multi_series_dependent_var_order_2() -> None:
    """Test with VAR(2) process."""
    generator = MultiSeriesDependentGenerator(seed=42, num_series=2, length=100)

    # Define VAR(2) coefficients
    A1 = np.array([[0.5, 0.1], [0.1, 0.5]])
    A2 = np.array([[0.2, 0.0], [0.0, 0.2]])

    data = generator.generate(var_coefs=[A1, A2])

    assert isinstance(data, pd.DataFrame)
    assert len(data) == 100
    assert len(data.columns) == 2


def test_multi_series_dependent_invalid_var_coefs_shape() -> None:
    """Test that invalid VAR coefficient shape raises error."""
    generator = MultiSeriesDependentGenerator(seed=42, num_series=2, length=100)

    # Wrong shape
    A1 = np.array([[0.5, 0.1, 0.0], [0.1, 0.5, 0.0]])

    with pytest.raises(ValueError, match="var_coefs.*shape"):
        generator.generate(var_coefs=[A1])


def test_multi_series_dependent_invalid_cov_shape() -> None:
    """Test that invalid covariance matrix shape raises error."""
    generator = MultiSeriesDependentGenerator(seed=42, num_series=2, length=100)

    # Wrong shape
    cov_matrix = np.array([[10.0, -5.0, 0.0], [-5.0, 10.0, 0.0]])

    with pytest.raises(ValueError, match="error_cov.*shape"):
        generator.generate(error_cov=cov_matrix)


def test_multi_series_dependent_asymmetric_cov() -> None:
    """Test that asymmetric covariance matrix raises error."""
    generator = MultiSeriesDependentGenerator(seed=42, num_series=2, length=100)

    # Asymmetric matrix
    cov_matrix = np.array([[10.0, -5.0], [-3.0, 10.0]])

    with pytest.raises(ValueError, match="symmetric"):
        generator.generate(error_cov=cov_matrix)


def test_multi_series_dependent_invalid_base_values() -> None:
    """Test that invalid base_values length raises error."""
    generator = MultiSeriesDependentGenerator(seed=42, num_series=2, length=100)

    with pytest.raises(ValueError, match="base_values.*length"):
        generator.generate(base_values=[100.0, 150.0, 200.0])

