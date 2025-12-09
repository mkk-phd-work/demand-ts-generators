"""Single series generator for independent time series."""

from typing import Any, Dict, Optional

import pandas as pd

from demand_ts_generators.base import BaseGenerator


class SingleSeriesGenerator(BaseGenerator):
    """
    Generator for single independent time series.

    This generator creates a single time series with configurable patterns
    such as trend, seasonality, and noise.

    Parameters
    ----------
    seed : Optional[int], default=None
        Random seed for reproducibility
    length : int, default=100
        Length of the time series
    freq : str, default='D'
        Frequency of the time series (e.g., 'D' for daily, 'H' for hourly)

    Examples
    --------
    >>> generator = SingleSeriesGenerator(seed=42, length=365, freq='D')
    >>> data = generator.generate()
    """

    def __init__(
        self,
        seed: Optional[int] = None,
        length: int = 100,
        freq: str = "D",
    ) -> None:
        """Initialize the single series generator."""
        super().__init__(seed)
        self.length = length
        self.freq = freq

    def generate(self, **kwargs: Any) -> pd.DataFrame:
        """
        Generate a single synthetic time series.

        Parameters
        ----------
        **kwargs : Any
            Additional parameters for generation (e.g., trend, seasonality)

        Returns
        -------
        pd.DataFrame
            DataFrame with datetime index and 'value' column
        """
        # TODO: Implement time series generation with trend, seasonality, and noise
        dates = pd.date_range(start="2020-01-01", periods=self.length, freq=self.freq)
        values = self.random_state.randn(self.length)

        return pd.DataFrame({"value": values}, index=dates)

    def get_config(self) -> Dict[str, Any]:
        """
        Get the configuration of the generator.

        Returns
        -------
        Dict[str, Any]
            Configuration dictionary
        """
        config = super().get_config()
        config.update({"length": self.length, "freq": self.freq})
        return config
