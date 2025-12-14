"""Single series generator for independent time series."""

from typing import Any, Dict, Optional

import numpy as np
import pandas as pd

from demand_ts_generators.base import BaseGenerator


class SingleSeriesGenerator(BaseGenerator):
    """
    Generator for single independent time series.

    This generator creates a single time series with configurable patterns
    such as trend, seasonality, and noise. It can optionally incorporate
    exogenous factors that affect demand.

    Parameters
    ----------
    seed : Optional[int], default=None
        Random seed for reproducibility
    length : int, default=100
        Length of the time series
    freq : str, default='D'
        Frequency of the time series (e.g., 'D' for daily, 'H' for hourly)
    base_value : float, default=100.0
        Base value around which the time series is generated
    start_date : str, default='2020-01-01'
        Start date for the time series in format 'YYYY-MM-DD'

    Examples
    --------
    >>> generator = SingleSeriesGenerator(seed=42, length=365, freq='D')
    >>> data = generator.generate()

    >>> # Generate with exogenous factors
    >>> from demand_ts_generators import ExogenousFactorsGenerator
    >>> exog_gen = ExogenousFactorsGenerator(seed=42, length=365)
    >>> exog_factors = exog_gen.generate()
    >>> generator = SingleSeriesGenerator(seed=42, length=365)
    >>> data = generator.generate(exogenous_factors=exog_factors)
    """

    def __init__(
        self,
        seed: Optional[int] = None,
        length: int = 100,
        freq: str = "D",
        base_value: float = 100.0,
        start_date: str = "2020-01-01",
    ) -> None:
        """Initialize the single series generator."""
        super().__init__(seed)
        self.length = length
        self.freq = freq
        self.base_value = base_value
        self.start_date = start_date

    def generate(self, **kwargs: Any) -> pd.DataFrame:
        """
        Generate a single synthetic time series.

        Parameters
        ----------
        **kwargs : Any
            Additional parameters for generation:
            - exogenous_factors : pd.DataFrame, optional exogenous factors to influence demand
            - exog_weights : dict, optional weights for each exogenous factor (default: 0.3 each)
            - trend : float, optional linear trend coefficient (default: 0.0)
            - seasonality : bool, optional whether to add seasonality (default: False)
            - ar_coefficients : list or array, optional autoregressive coefficients for AR(p) model
              (default: None). If provided, applies AR process: y_t = sum(phi_i * y_{t-i}) + noise
            - allow_negative : bool, optional whether to allow negative demand values (default: True)

        Returns
        -------
        pd.DataFrame
            DataFrame with datetime index and 'value' column
        """
        dates = pd.date_range(start=self.start_date, periods=self.length, freq=self.freq)

        # Start with base value and add random noise
        noise_scale = self.base_value * 0.1
        base_demand = self.base_value + self.random_state.randn(self.length) * noise_scale

        # Add trend if specified
        trend_coef = kwargs.get("trend", 0.0)
        if trend_coef != 0.0:
            trend = trend_coef * np.arange(self.length)
            base_demand += trend

        # Add seasonality if specified
        if kwargs.get("seasonality", False):
            days_per_week = 7
            time_idx = np.arange(self.length)
            seasonal = np.sin(2 * np.pi * time_idx / days_per_week)  # Weekly seasonality
            base_demand += seasonal

        # Incorporate exogenous factors if provided
        exog_factors = kwargs.get("exogenous_factors")
        if exog_factors is not None:
            if len(exog_factors) != self.length:
                raise ValueError(
                    f"Exogenous factors length ({len(exog_factors)}) "
                    f"must match time series length ({self.length})"
                )

            exog_weights = kwargs.get("exog_weights", {})
            default_weight = 0.3

            for col in exog_factors.columns:
                weight = exog_weights.get(col, default_weight)
                base_demand += weight * exog_factors[col].values

        # Apply autoregressive process if specified
        ar_coefficients = kwargs.get("ar_coefficients")
        if ar_coefficients is not None:
            ar_coefficients = np.array(ar_coefficients)
            p = len(ar_coefficients)

            if p == 0:
                raise ValueError("ar_coefficients must not be empty")

            # Create AR process: y_t = sum(phi_i * y_{t-i}) + noise
            ar_series = np.zeros(self.length)

            # Initialize first p values with base_demand values
            for i in range(min(p, self.length)):
                ar_series[i] = base_demand[i]

            # Apply AR process from index p onwards
            for t in range(p, self.length):
                # AR component: sum of phi_i * y_{t-i}
                ar_component = sum(
                    ar_coefficients[i] * ar_series[t - i - 1] for i in range(p)
                )
                # Add current noise/trend/seasonality/exogenous contribution
                ar_series[t] = ar_component + (base_demand[t] - self.base_value)

            base_demand = ar_series

        # Handle negative values if requested
        if not kwargs.get("allow_negative", True):
            base_demand = np.clip(base_demand, 0.0, None)

        return pd.DataFrame({"value": base_demand}, index=dates)

    def get_config(self) -> Dict[str, Any]:
        """
        Get the configuration of the generator.

        Returns
        -------
        Dict[str, Any]
            Configuration dictionary
        """
        config = super().get_config()
        config.update({
            "length": self.length,
            "freq": self.freq,
            "base_value": self.base_value,
            "start_date": self.start_date,
        })
        return config
