"""Hierarchical grouped generator for hierarchical time series data."""

from typing import Any, Dict, List, Optional

import pandas as pd

from demand_ts_generators.base import BaseGenerator


class HierarchicalGroupedGenerator(BaseGenerator):
    """
    Generator for hierarchical grouped time series.

    This generator creates time series organized in a hierarchical structure,
    useful for demand forecasting across product categories, regions, or
    organizational hierarchies.

    Parameters
    ----------
    seed : Optional[int], default=None
        Random seed for reproducibility
    hierarchy_levels : List[str], default=['category', 'subcategory', 'product']
        Names of hierarchy levels from top to bottom
    num_nodes_per_level : Optional[List[int]], default=None
        Number of nodes at each level. If None, uses [3, 5, 10]
    length : int, default=100
        Length of each time series
    freq : str, default='D'
        Frequency of the time series (e.g., 'D' for daily, 'H' for hourly)
    aggregation_consistent : bool, default=True
        Whether to ensure bottom-up aggregation consistency
    base_value : float, default=100.0
        Base value around which the time series are generated
    start_date : str, default='2020-01-01'
        Start date for the time series in format 'YYYY-MM-DD'

    Examples
    --------
    >>> generator = HierarchicalGroupedGenerator(
    ...     seed=42,
    ...     hierarchy_levels=['region', 'store', 'product'],
    ...     num_nodes_per_level=[3, 5, 10],
    ...     length=365
    ... )
    >>> data = generator.generate()
    """

    def __init__(
        self,
        seed: Optional[int] = None,
        hierarchy_levels: Optional[List[str]] = None,
        num_nodes_per_level: Optional[List[int]] = None,
        length: int = 100,
        freq: str = "D",
        aggregation_consistent: bool = True,
        base_value: float = 100.0,
        start_date: str = "2020-01-01",
    ) -> None:
        """Initialize the hierarchical grouped generator."""
        super().__init__(seed)
        self.hierarchy_levels = hierarchy_levels or ["category", "subcategory", "product"]
        self.num_nodes_per_level = num_nodes_per_level or [3, 5, 10]
        self.length = length
        self.freq = freq
        self.aggregation_consistent = aggregation_consistent
        self.base_value = base_value
        self.start_date = start_date

        if len(self.hierarchy_levels) != len(self.num_nodes_per_level):
            raise ValueError(
                "Number of hierarchy levels must match number of nodes per level"
            )

    def generate(self, **kwargs: Any) -> pd.DataFrame:
        """
        Generate hierarchical grouped synthetic time series.

        Parameters
        ----------
        **kwargs : Any
            Additional parameters for generation

        Returns
        -------
        pd.DataFrame
            DataFrame with MultiIndex (datetime, hierarchy levels) and 'value' column
        """
        # TODO: Implement hierarchical time series generation
        # For now, generate simple bottom-level series (implementation stub)
        dates = pd.date_range(start=self.start_date, periods=self.length, freq=self.freq)

        # Generate bottom-level series
        bottom_level_count = self.num_nodes_per_level[-1]
        data = []

        for i in range(bottom_level_count):
            for date in dates:
                # TODO: Implement proper hierarchy structure
                # Each series has base_value with random noise (10% of base_value)
                noise = self.random_state.randn() * (self.base_value * 0.1)
                data.append(
                    {
                        "date": date,
                        "hierarchy_0": f"h0_{i % self.num_nodes_per_level[0]}",
                        "hierarchy_1": f"h1_{i % self.num_nodes_per_level[1]}",
                        "hierarchy_2": f"h2_{i}",
                        "value": self.base_value + noise,
                    }
                )

        df = pd.DataFrame(data)
        # TODO: Implement aggregation consistency if required
        return df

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
                "hierarchy_levels": self.hierarchy_levels,
                "num_nodes_per_level": self.num_nodes_per_level,
                "length": self.length,
                "freq": self.freq,
                "aggregation_consistent": self.aggregation_consistent,
                "base_value": self.base_value,
                "start_date": self.start_date,
            }
        )
        return config
