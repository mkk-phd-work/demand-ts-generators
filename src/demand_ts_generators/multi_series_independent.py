"""Multi-series independent generator for multiple independent time series."""

from typing import Any, Dict, List, Optional

import pandas as pd

from demand_ts_generators.base import BaseGenerator


class MultiSeriesIndependentGenerator(BaseGenerator):
    """
    Generator for multiple independent time series.

    This generator creates multiple time series that are independent of each other,
    each with its own configurable patterns.

    Parameters
    ----------
    seed : Optional[int], default=None
        Random seed for reproducibility
    num_series : int, default=10
        Number of independent time series to generate
    length : int, default=100
        Length of each time series
    freq : str, default='D'
        Frequency of the time series (e.g., 'D' for daily, 'H' for hourly)
    series_names : Optional[List[str]], default=None
        Names for each series. If None, will use default names.
    base_value : float, default=100.0
        Base value around which the time series are generated
    start_date : str, default='2020-01-01'
        Start date for the time series in format 'YYYY-MM-DD'

    Examples
    --------
    >>> generator = MultiSeriesIndependentGenerator(seed=42, num_series=5, length=365)
    >>> data = generator.generate()
    """

    def __init__(
        self,
        seed: Optional[int] = None,
        num_series: int = 10,
        length: int = 100,
        freq: str = "D",
        series_names: Optional[List[str]] = None,
        base_value: float = 100.0,
        start_date: str = "2020-01-01",
    ) -> None:
        """Initialize the multi-series independent generator."""
        super().__init__(seed)
        self.num_series = num_series
        self.length = length
        self.freq = freq
        self.series_names = series_names or [f"series_{i}" for i in range(num_series)]
        self.base_value = base_value
        self.start_date = start_date

    def generate(self, **kwargs: Any) -> pd.DataFrame:
        """
        Generate multiple independent synthetic time series.

        Parameters
        ----------
        **kwargs : Any
            Additional parameters for generation

        Returns
        -------
        pd.DataFrame
            DataFrame with datetime index and columns for each series
        """
        # TODO: Implement generation of multiple independent time series
        dates = pd.date_range(start=self.start_date, periods=self.length, freq=self.freq)
        data = {}

        for i, name in enumerate(self.series_names):
            # Each series has base_value with random noise (10% of base_value)
            noise_scale = self.base_value * 0.1
            data[name] = self.base_value + self.random_state.randn(self.length) * noise_scale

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
                "num_series": self.num_series,
                "length": self.length,
                "freq": self.freq,
                "series_names": self.series_names,
                "base_value": self.base_value,
                "start_date": self.start_date,
            }
        )
        return config
