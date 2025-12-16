"""Exogenous factors generator for demand forecasting."""

from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from demand_ts_generators.base import BaseGenerator


class ExogenousFactorsGenerator(BaseGenerator):
    """
    Generator for exogenous factors that can affect demand.

    This generator creates time series for external factors such as:
    - Promotions and marketing campaigns
    - Holidays and special events
    - Weather conditions
    - Economic indicators
    - Competitor activity

    Parameters
    ----------
    seed : Optional[int], default=None
        Random seed for reproducibility
    length : int, default=100
        Length of the time series
    freq : str, default='D'
        Frequency of the time series (e.g., 'D' for daily, 'H' for hourly)
    factor_types : Optional[List[str]], default=None
        List of factor types to generate. If None, generates common factors:
        ['promotion', 'holiday', 'temperature', 'economic_index']

    Examples
    --------
    >>> generator = ExogenousFactorsGenerator(seed=42, length=365, freq='D')
    >>> factors = generator.generate()
    >>> print(factors.columns)  # ['promotion', 'holiday', 'temperature', 'economic_index']

    >>> # Generate specific factors
    >>> generator = ExogenousFactorsGenerator(
    ...     seed=42,
    ...     length=365,
    ...     factor_types=['promotion', 'weather_impact']
    ... )
    >>> factors = generator.generate()
    """

    def __init__(
        self,
        seed: Optional[int] = None,
        length: int = 100,
        freq: str = "D",
        factor_types: Optional[List[str]] = None,
    ) -> None:
        """Initialize the exogenous factors generator."""
        super().__init__(seed)
        self.length = length
        self.freq = freq
        self.factor_types = factor_types or [
            "promotion",
            "holiday",
            "temperature",
            "economic_index",
        ]

    def generate(self, **kwargs: Any) -> pd.DataFrame:
        """
        Generate exogenous factors time series.

        Parameters
        ----------
        **kwargs : Any
            Additional parameters for generation:
            - promotion_probability : float, probability of promotion (default: 0.1)
            - holiday_probability : float, probability of holiday (default: 0.05)
            - temp_mean : float, mean temperature (default: 15.0)
            - temp_std : float, temperature standard deviation (default: 10.0)
            - econ_trend : float, economic index trend (default: 0.001)

        Returns
        -------
        pd.DataFrame
            DataFrame with datetime index and columns for each factor type
        """
        dates = pd.date_range(start="2020-01-01", periods=self.length, freq=self.freq)
        data = {}

        # Extract parameters
        promotion_prob = kwargs.get("promotion_probability", 0.1)
        holiday_prob = kwargs.get("holiday_probability", 0.05)
        temp_mean = kwargs.get("temp_mean", 15.0)
        temp_std = kwargs.get("temp_std", 10.0)
        econ_trend = kwargs.get("econ_trend", 0.001)

        for factor_type in self.factor_types:
            if factor_type == "promotion":
                # Binary indicator for promotions (store as float for downstream consistency)
                data[factor_type] = self.random_state.binomial(
                    1, promotion_prob, self.length
                ).astype(float)

            elif factor_type == "holiday":
                # Binary indicator for holidays (store as float for downstream consistency)
                data[factor_type] = self.random_state.binomial(
                    1, holiday_prob, self.length
                ).astype(float)

            elif factor_type == "temperature":
                # Temperature with seasonal pattern
                days_per_year = 365.25
                time_idx = np.arange(self.length)
                seasonal = 10 * np.sin(2 * np.pi * time_idx / days_per_year)
                noise = self.random_state.normal(0, temp_std, self.length)
                data[factor_type] = temp_mean + seasonal + noise

            elif factor_type == "economic_index":
                # Economic index with trend and noise
                economic_index_baseline = 100
                trend = econ_trend * np.arange(self.length)
                noise = self.random_state.normal(0, 0.02, self.length)
                data[factor_type] = economic_index_baseline + trend + np.cumsum(noise)

            elif factor_type == "weather_impact":
                # Weather impact score (0-1 scale)
                data[factor_type] = self.random_state.beta(2, 5, self.length)

            elif factor_type == "competitor_activity":
                # Competitor activity level (0-1 scale)
                data[factor_type] = self.random_state.beta(3, 3, self.length)

            elif factor_type == "social_media_buzz":
                # Social media activity (positive values with occasional spikes)
                base = self.random_state.exponential(10, self.length)
                spikes = self.random_state.binomial(
                    1, 0.05, self.length
                ) * self.random_state.exponential(50, self.length)
                data[factor_type] = base + spikes

            else:
                # Default: generate random continuous factor
                data[factor_type] = self.random_state.randn(self.length)

        return pd.DataFrame(data, index=dates)

    def get_config(self) -> Dict[str, Any]:
        """
        Get the configuration of the generator.

        Returns
        -------
        Dict[str, Any]
            Configuration dictionary
        """
        config = super().get_config()
        config.update(
            {
                "length": self.length,
                "freq": self.freq,
                "factor_types": self.factor_types,
            }
        )
        return config
