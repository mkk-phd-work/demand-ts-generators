"""Base generator class for time series generation."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

import numpy as np
import pandas as pd


class BaseGenerator(ABC):
    """
    Abstract base class for all time series generators.

    This class defines the common interface and functionality for generating
    synthetic time series data for demand forecasting.

    Parameters
    ----------
    seed : Optional[int], default=None
        Random seed for reproducibility
    """

    def __init__(self, seed: Optional[int] = None) -> None:
        """Initialize the base generator."""
        self.seed = seed
        self.random_state = np.random.RandomState(seed)

    @abstractmethod
    def generate(self, **kwargs: Any) -> pd.DataFrame:
        """
        Generate synthetic time series data.

        Returns
        -------
        pd.DataFrame
            Generated time series data
        """
        pass

    def set_seed(self, seed: int) -> None:
        """
        Set the random seed for the generator.

        Parameters
        ----------
        seed : int
            Random seed value
        """
        self.seed = seed
        self.random_state = np.random.RandomState(seed)

    def get_config(self) -> Dict[str, Any]:
        """
        Get the configuration of the generator.

        Returns
        -------
        Dict[str, Any]
            Configuration dictionary
        """
        return {"seed": self.seed}
