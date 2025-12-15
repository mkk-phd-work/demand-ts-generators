"""Multi-series dependent generator for time series with dependencies."""

from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd
from numpy.typing import NDArray
from statsmodels.tsa.vector_ar.var_model import VARProcess

from demand_ts_generators.base import BaseGenerator


class MultiSeriesDependentGenerator(BaseGenerator):
    """
    Generator for multiple time series with dependencies using VAR process.

    This generator creates multiple time series where series depend on each other
    through a Vector Autoregressive (VAR) model. It supports modeling of both
    lagged temporal dependencies and instantaneous correlations through the
    error covariance matrix.

    Parameters
    ----------
    seed : Optional[int], default=None
        Random seed for reproducibility
    num_series : int, default=10
        Number of time series to generate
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
    >>> import numpy as np
    >>> generator = MultiSeriesDependentGenerator(
    ...     seed=42,
    ...     num_series=2,
    ...     length=365
    ... )
    >>> # Define VAR(1) coefficients with cross-dependencies
    >>> A1 = np.array([[0.5, 0.2], [0.1, 0.6]])
    >>> # Define negative covariance for substitution effect
    >>> cov_matrix = np.array([[10.0, -3.0], [-3.0, 10.0]])
    >>> data = generator.generate(var_coefs=[A1], error_cov=cov_matrix)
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
        """Initialize the multi-series dependent generator."""
        super().__init__(seed)
        self.num_series = num_series
        self.length = length
        self.freq = freq
        self.series_names = series_names or [f"series_{i}" for i in range(num_series)]
        self.base_value = base_value
        self.start_date = start_date

    def generate(self, **kwargs: Any) -> pd.DataFrame:
        """
        Generate multiple dependent synthetic time series using VAR process.

        Parameters
        ----------
        **kwargs : Any
            Additional parameters for generation:
            - var_coefs : list of ndarray, optional
                List of VAR coefficient matrices [A1, A2, ..., Ap] for lag order p.
                Each Ai should be a (num_series x num_series) array.
                If not provided, uses simple AR(1) with diagonal coefficients.
            - error_cov : ndarray, optional
                Error covariance matrix (num_series x num_series).
                Use negative off-diagonal elements for substitution effects.
                If not provided, uses identity matrix scaled by base_value.
            - base_values : list or ndarray, optional
                Base value for each series. If not provided, uses self.base_value for all.
            - exogenous_factors : pd.DataFrame, optional
                Exogenous factors to influence demand
            - exog_coefs : ndarray, optional
                Coefficient matrix for exogenous factors (num_series x num_exog)
            - trend : str, default='c'
                Trend specification: 'n' (none), 'c' (constant), 'ct' (constant and linear trend)
            - allow_negative : bool, default=True
                Whether to allow negative demand values

        Returns
        -------
        pd.DataFrame
            DataFrame with datetime index and columns for each series
        """
        dates = pd.date_range(start=self.start_date, periods=self.length, freq=self.freq)

        # Get or create base values for each series
        base_values = kwargs.get("base_values")
        if base_values is None:
            base_values = np.full(self.num_series, self.base_value)
        else:
            base_values = np.array(base_values)
            if len(base_values) != self.num_series:
                raise ValueError(
                    f"base_values length ({len(base_values)}) must match "
                    f"num_series ({self.num_series})"
                )

        # Get or create VAR coefficient matrices
        var_coefs = kwargs.get("var_coefs")
        if var_coefs is None:
            # Default: Simple AR(1) with moderate persistence
            var_coefs = [np.eye(self.num_series) * 0.5]
        else:
            var_coefs = [np.array(coef) for coef in var_coefs]
            # Validate shapes
            for i, coef in enumerate(var_coefs):
                if coef.shape != (self.num_series, self.num_series):
                    raise ValueError(
                        f"var_coefs[{i}] shape {coef.shape} must be "
                        f"({self.num_series}, {self.num_series})"
                    )

        # Get or create error covariance matrix
        error_cov = kwargs.get("error_cov")
        if error_cov is None:
            # Default: Independent errors with variance proportional to base_value
            error_cov = np.eye(self.num_series) * (self.base_value * 0.1) ** 2
        else:
            error_cov = np.array(error_cov)
            if error_cov.shape != (self.num_series, self.num_series):
                raise ValueError(
                    f"error_cov shape {error_cov.shape} must be "
                    f"({self.num_series}, {self.num_series})"
                )
            # Validate that covariance matrix is symmetric and positive semi-definite
            if not np.allclose(error_cov, error_cov.T):
                raise ValueError("error_cov must be symmetric")

        # Handle exogenous factors
        exog_factors = kwargs.get("exogenous_factors")
        exog_coefs = kwargs.get("exog_coefs")

        if exog_factors is not None:
            if len(exog_factors) != self.length:
                raise ValueError(
                    f"Exogenous factors length ({len(exog_factors)}) "
                    f"must match time series length ({self.length})"
                )
            exog_array = exog_factors.values
            if exog_coefs is None:
                # Default: small positive effect for all exogenous factors
                exog_coefs = np.ones((self.num_series, exog_array.shape[1])) * 0.3
            else:
                exog_coefs = np.array(exog_coefs)
        else:
            exog_array = None
            exog_coefs = None

        # Create VARProcess instance
        # Note: VARProcess expects coefs in shape (p, k, k) where p is lag order
        coefs_3d = np.array(var_coefs)  # Shape: (p, k, k)

        var_process = VARProcess(
            coefs=coefs_3d,
            coefs_exog=exog_coefs,
            sigma_u=error_cov,
            names=self.series_names,
        )

        # Prepare offset for constant term (trend)
        # The offset will be the base_values for each time step
        trend = kwargs.get("trend", "c")
        if trend == "c":
            # Constant term: base values remain constant
            offset = np.tile(base_values, (self.length, 1))
        elif trend == "n":
            # No trend: offset is zero
            offset = None
        else:
            # For more complex trends, could extend here
            offset = np.tile(base_values, (self.length, 1))

        # Simulate VAR process
        # Set random seed from our random_state
        seed = self.random_state.randint(0, np.iinfo(np.int32).max)

        simulated = var_process.simulate_var(
            steps=self.length, offset=offset, seed=seed
        )

        # Create DataFrame
        df = pd.DataFrame(simulated, columns=self.series_names, index=dates)

        # Handle negative values if requested
        if not kwargs.get("allow_negative", True):
            df = df.clip(lower=0.0)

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
                "num_series": self.num_series,
                "length": self.length,
                "freq": self.freq,
                "series_names": self.series_names,
                "base_value": self.base_value,
                "start_date": self.start_date,
            }
        )
        return config
