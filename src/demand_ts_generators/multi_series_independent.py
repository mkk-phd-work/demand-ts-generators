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
    ) -> None:
        """Initialize the multi-series independent generator."""
        super().__init__(seed)
        self.num_series = num_series
        self.length = length
        self.freq = freq
        self.series_names = series_names or [f"series_{i}" for i in range(num_series)]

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
        dates = pd.date_range(start="2020-01-01", periods=self.length, freq=self.freq)
        data = {}

        for i, name in enumerate(self.series_names):
            data[name] = self.random_state.randn(self.length)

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
            }
        )
        return config
