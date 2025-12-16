"""Tests for MultiSeriesInteractionGenerator."""

import numpy as np
import pandas as pd
import pytest

from demand_ts_generators.multi_series_interaction import MultiSeriesInteractionGenerator


class TestMultiSeriesInteractionGenerator:
    """Test suite for VARX generator with interaction effects."""
    
    def test_initialization(self):
        """Test generator initialization."""
        generator = MultiSeriesInteractionGenerator(
            n_series=3,
            ar_order=2,
            exog_order=1,
            seed=42
        )
        assert generator.n_series == 3
        assert generator.ar_order == 2
        assert generator.exog_order == 1
        assert generator.seed == 42
        
    def test_configure_coefficients_defaults(self):
        """Test coefficient configuration with defaults."""
        generator = MultiSeriesInteractionGenerator(n_series=3, seed=42)
        generator.configure_coefficients()
        
        assert generator.intercept is not None
        assert generator.intercept.shape == (3,)
        assert generator.noise_cov is not None
        assert generator.noise_cov.shape == (3, 3)
        assert len(generator.phi_matrices) == generator.ar_order
        assert len(generator.b_matrices) == generator.exog_order + 1
        
    def test_configure_coefficients_custom(self):
        """Test coefficient configuration with custom matrices."""
        generator = MultiSeriesInteractionGenerator(n_series=2, ar_order=1, seed=42)
        
        phi1 = np.array([[0.5, 0.1], [0.2, 0.4]])
        intercept = np.array([1.0, 2.0])
        noise_cov = np.eye(2) * 0.5
        
        generator.configure_coefficients(
            phi_matrices=[phi1],
            intercept=intercept,
            noise_cov=noise_cov
        )
        
        assert np.allclose(generator.phi_matrices[0], phi1)
        assert np.allclose(generator.intercept, intercept)
        assert np.allclose(generator.noise_cov, noise_cov)
        
    def test_stationarity_enforcement(self):
        """Test that stationarity is enforced."""
        generator = MultiSeriesInteractionGenerator(n_series=2, ar_order=1, seed=42)
        
        # Create an unstable matrix (eigenvalues > 1)
        phi1 = np.array([[1.5, 0.2], [0.3, 1.2]])
        
        generator.configure_coefficients(
            phi_matrices=[phi1],
            ensure_stationarity=True
        )
        
        # Check that eigenvalues are now < 1
        eigenvals = np.linalg.eigvals(generator.phi_matrices[0])
        assert np.all(np.abs(eigenvals) < 0.95)
        
    def test_add_interaction_effect(self):
        """Test adding interaction effects."""
        generator = MultiSeriesInteractionGenerator(n_series=3, seed=42)
        
        generator.add_interaction_effect(
            series_i=1,
            series_j=0,
            lag=1,
            exog_index=0,
            strength=0.5,
            interaction_type="multiplicative"
        )
        
        assert len(generator.interaction_functions) == 1
        assert "interaction_1" in generator.ground_truth
        assert generator.ground_truth["interaction_1"]["series_i"] == 1
        assert generator.ground_truth["interaction_1"]["series_j"] == 0
        assert generator.ground_truth["interaction_1"]["lag"] == 1
        assert generator.ground_truth["interaction_1"]["strength"] == 0.5
        
    def test_generate_exogenous(self):
        """Test exogenous variable generation."""
        generator = MultiSeriesInteractionGenerator(n_series=3, seed=42)
        
        exog = generator.generate_exogenous(n_steps=100, freq="D", start_date="2023-01-01")
        
        assert isinstance(exog, pd.DataFrame)
        assert len(exog) == 100
        assert "holiday" in exog.columns
        assert "temperature" in exog.columns
        assert exog.index[0] == pd.Timestamp("2023-01-01")
        
        # Check holiday is binary
        assert set(exog["holiday"].unique()).issubset({0.0, 1.0})
        
        # Check temperature is reasonable
        assert exog["temperature"].min() > -20
        assert exog["temperature"].max() < 50
        
    def test_generate_basic(self):
        """Test basic time series generation."""
        generator = MultiSeriesInteractionGenerator(
            n_series=3,
            ar_order=2,
            exog_order=1,
            seed=42
        )
        
        data = generator.generate(n_steps=200, freq="D", start_date="2023-01-01")
        
        assert isinstance(data, pd.DataFrame)
        assert len(data) == 200
        assert "series_0" in data.columns
        assert "series_1" in data.columns
        assert "series_2" in data.columns
        assert "holiday" in data.columns
        assert "temperature" in data.columns
        
        # Check all demands are non-negative
        for i in range(3):
            assert (data[f"series_{i}"] >= 0).all()
            
    def test_generate_with_custom_exog(self):
        """Test generation with custom exogenous data."""
        generator = MultiSeriesInteractionGenerator(n_series=2, seed=42)
        
        # Create custom exogenous data
        dates = pd.date_range("2023-01-01", periods=100, freq="D")
        exog = pd.DataFrame({
            "holiday": np.random.randint(0, 2, 100),
            "temperature": np.random.randn(100) * 10 + 15
        }, index=dates)
        
        data = generator.generate(n_steps=100, exog_data=exog)
        
        assert len(data) == 100
        assert np.allclose(data["holiday"], exog["holiday"])
        assert np.allclose(data["temperature"], exog["temperature"])
        
    def test_generate_with_interactions(self):
        """Test generation with explicit interaction effects."""
        generator = MultiSeriesInteractionGenerator(n_series=2, ar_order=2, seed=42)
        generator.configure_coefficients()
        
        # Add interaction
        generator.add_interaction_effect(
            series_i=1,
            series_j=0,
            lag=1,
            exog_index=0,
            strength=0.3,
            interaction_type="multiplicative"
        )
        
        data = generator.generate(n_steps=200)
        
        assert len(data) == 200
        assert "ground_truth" in data.attrs
        assert "interaction_1" in data.attrs["ground_truth"]
        
    def test_ground_truth_summary(self):
        """Test ground truth summary generation."""
        generator = MultiSeriesInteractionGenerator(n_series=2, ar_order=2, seed=42)
        generator.configure_coefficients()
        
        generator.add_interaction_effect(
            series_i=1, series_j=0, lag=1, exog_index=0, strength=0.5
        )
        
        summary = generator.get_ground_truth_summary()
        
        assert "ar_effects" in summary
        assert "cross_series_effects" in summary
        assert "exogenous_effects" in summary
        assert "interactions" in summary
        
        assert "lag_1" in summary["ar_effects"]
        assert "lag_2" in summary["ar_effects"]
        assert len(summary["ar_effects"]["lag_1"]) == 2
        
        assert "interaction_1" in summary["interactions"]
        
    def test_reproducibility(self):
        """Test that same seed produces same results."""
        gen1 = MultiSeriesInteractionGenerator(n_series=2, seed=42)
        gen2 = MultiSeriesInteractionGenerator(n_series=2, seed=42)
        
        data1 = gen1.generate(n_steps=100)
        data2 = gen2.generate(n_steps=100)
        
        assert np.allclose(data1["series_0"], data2["series_0"])
        assert np.allclose(data1["series_1"], data2["series_1"])
        
    def test_different_interaction_types(self):
        """Test different interaction types."""
        generator = MultiSeriesInteractionGenerator(n_series=2, seed=42)
        
        # Add multiplicative interaction
        generator.add_interaction_effect(
            series_i=0, series_j=1, lag=1, exog_index=0, 
            strength=0.3, interaction_type="multiplicative"
        )
        
        # Add threshold interaction
        generator.add_interaction_effect(
            series_i=1, series_j=0, lag=1, exog_index=0,
            strength=0.5, interaction_type="threshold"
        )
        
        assert len(generator.interaction_functions) == 2
        
        data = generator.generate(n_steps=100)
        
        # Check both interactions are recorded
        assert "interaction_1" in data.attrs["ground_truth"]
        assert "interaction_2" in data.attrs["ground_truth"]
        assert data.attrs["ground_truth"]["interaction_1"]["type"] == "multiplicative"
        assert data.attrs["ground_truth"]["interaction_2"]["type"] == "threshold"
        
    def test_weekly_frequency(self):
        """Test generation with weekly frequency."""
        generator = MultiSeriesInteractionGenerator(n_series=2, seed=42)
        
        data = generator.generate(n_steps=52, freq="W", start_date="2023-01-01")
        
        assert len(data) == 52
        # Check weekly frequency
        assert data.index[1] - data.index[0] == pd.Timedelta(weeks=1)
