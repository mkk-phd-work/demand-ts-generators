"""
Multi-series generator with explicit interaction effects for SHAP analysis.

Implements a VARX (Vector Autoregressive with eXogenous variables) model
with explicit interaction terms designed for explainability analysis using
SHAP interaction values (ShapIQ).
"""

import logging
from typing import Any, Callable, Dict, List, Optional

import numpy as np
import pandas as pd
from numpy.typing import NDArray

from demand_ts_generators.base import BaseGenerator


class MultiSeriesInteractionGenerator(BaseGenerator):
    """
    Generate multivariate time series with known interaction effects.

    This generator implements a VARX model with explicit interaction terms:
    Y_t = c + Σ(Φ_l * Y_{t-l}) + Σ(B_r * X_{t-r}) + interaction_terms + ε_t

    Parameters
    ----------
    n_series : int
        Number of time series (products) to generate
    ar_order : int, default=2
        Autoregressive lag order (p in VAR(p))
    exog_order : int, default=1
        Exogenous variable lag order (s)
    seed : Optional[int], default=None
        Random seed for reproducibility

    Attributes
    ----------
    phi_matrices : List[NDArray]
        AR coefficient matrices [Φ_1, ..., Φ_p]
    b_matrices : List[NDArray]
        Exogenous coefficient matrices [B_0, ..., B_s]
    intercept : NDArray
        Constant vector (c)
    noise_cov : NDArray
        Covariance matrix for noise (Σ)
    interaction_functions : List[Callable]
        List of interaction effect functions
    ground_truth : Dict
        Metadata about injected effects for evaluation
    """

    def __init__(
        self,
        n_series: int,
        ar_order: int = 2,
        exog_order: int = 1,
        seed: Optional[int] = None,
    ):
        super().__init__(seed)
        self.n_series = n_series
        self.ar_order = ar_order
        self.exog_order = exog_order

        # Initialize coefficient matrices
        self.phi_matrices: List[NDArray] = []
        self.b_matrices: List[NDArray] = []
        self.intercept: Optional[NDArray] = None
        self.noise_cov: Optional[NDArray] = None
        self.interaction_functions: List[Callable] = []
        self.ground_truth: Dict = {}

    def configure_coefficients(self, **kwargs: Any) -> None:
        """
        Configure VAR coefficient matrices.

        Parameters
        ----------
        phi_matrices : Optional[List[NDArray]], default=None
            List of AR coefficient matrices. If None, random stable matrices are generated.
        b_matrices : Optional[List[NDArray]], default=None
            List of exogenous coefficient matrices. If None, random matrices are generated.
        intercept : Optional[NDArray], default=None
            Constant vector. If None, zeros are used.
        noise_cov : Optional[NDArray], default=None
            Noise covariance matrix. If None, identity matrix is used.
        ensure_stationarity : bool, default=True
            If True, scales phi_matrices to ensure stability (eigenvalues < 1)
        """
        phi_matrices = kwargs.get("phi_matrices", None)
        b_matrices = kwargs.get("b_matrices", None)
        intercept = kwargs.get("intercept", None)
        noise_cov = kwargs.get("noise_cov", None)
        ensure_stationarity = kwargs.get("ensure_stationarity", True)

        # Set intercept
        if intercept is None:
            self.intercept = np.zeros(self.n_series)
        else:
            assert intercept.shape == (self.n_series,), "Intercept shape mismatch"
            self.intercept = intercept

        # Set noise covariance
        if noise_cov is None:
            self.noise_cov = np.eye(self.n_series)
        else:
            assert noise_cov.shape == (
                self.n_series,
                self.n_series,
            ), "Noise cov shape mismatch"
            self.noise_cov = noise_cov

        # Set AR matrices
        if phi_matrices is None:
            self.phi_matrices = self._generate_random_phi_matrices(ensure_stationarity)
        else:
            assert len(phi_matrices) == self.ar_order, "Number of phi matrices mismatch"
            for phi in phi_matrices:
                assert phi.shape == (
                    self.n_series,
                    self.n_series,
                ), "Phi matrix shape mismatch"
            self.phi_matrices = phi_matrices
            if ensure_stationarity:
                self._ensure_stationarity()

        # Set exogenous matrices
        if b_matrices is None:
            # Default: 2 exogenous variables (holiday indicator, temperature)
            n_exog = 2
            self.b_matrices = [
                self.random_state.randn(self.n_series, n_exog) * 0.5
                for _ in range(self.exog_order + 1)
            ]
        else:
            assert (
                len(b_matrices) == self.exog_order + 1
            ), "Number of B matrices mismatch"
            self.b_matrices = b_matrices

    def _generate_random_phi_matrices(self, ensure_stationarity: bool) -> List[NDArray]:
        """Generate random AR coefficient matrices."""
        matrices = []
        for _ in range(self.ar_order):
            # Generate sparse matrix with some cross-series effects
            phi = np.zeros((self.n_series, self.n_series))

            # Diagonal (own-lag) effects: 0.3 to 0.6
            np.fill_diagonal(phi, self.random_state.uniform(0.3, 0.6, self.n_series))

            # Random cross-series effects (sparse)
            mask = self.random_state.rand(self.n_series, self.n_series) < 0.3
            mask = mask & ~np.eye(self.n_series, dtype=bool)
            phi[mask] = self.random_state.uniform(-0.2, 0.2, mask.sum())

            matrices.append(phi)

        if ensure_stationarity:
            # Scale down if needed
            total_phi = sum(matrices)
            max_eig = np.max(np.abs(np.linalg.eigvals(total_phi)))
            if max_eig >= 0.95:
                scale = 0.9 / max_eig
                matrices = [phi * scale for phi in matrices]

        return matrices

    def _ensure_stationarity(self) -> None:
        """Scale phi matrices to ensure stationarity (eigenvalues inside unit circle)."""
        total_phi = sum(self.phi_matrices)
        max_eig = np.max(np.abs(np.linalg.eigvals(total_phi)))
        if max_eig >= 0.95:
            scale = 0.9 / max_eig
            self.phi_matrices = [phi * scale for phi in self.phi_matrices]

    def add_interaction_effect(
        self,
        series_i: int,
        series_j: int,
        lag: int,
        exog_index: int,
        strength: float,
        interaction_type: str = "multiplicative",
    ) -> None:
        """
        Add an explicit interaction effect between lagged series and exogenous variable.

        Creates: Y_i(t) += strength * X_exog(t) * Y_j(t-lag)

        Parameters
        ----------
        series_i : int
            Target series index
        series_j : int
            Source series index (can be same as series_i)
        lag : int
            Lag for series j
        exog_index : int
            Index of exogenous variable
        strength : float
            Interaction strength (α)
        interaction_type : str, default="multiplicative"
            Type of interaction: "multiplicative", "threshold", "saturating"
        """

        def interaction_fn(y_history: NDArray, x_current: NDArray, t: int) -> NDArray:
            """Compute interaction effect at time t."""
            effect = np.zeros(self.n_series)
            if t >= lag:
                y_lag = y_history[series_j, t - lag]
                x_val = x_current[exog_index]

                if interaction_type == "multiplicative":
                    effect[series_i] = strength * x_val * y_lag
                elif interaction_type == "threshold":
                    # Effect only if x_val > 0.5
                    if x_val > 0.5:
                        effect[series_i] = strength * y_lag
                elif interaction_type == "saturating":
                    # Saturating effect: tanh
                    effect[series_i] = strength * np.tanh(x_val * y_lag)

            return effect

        self.interaction_functions.append(interaction_fn)
        logging.info(f"added interaction effect: \"{interaction_type}\" between series {series_i} and {series_j} with lag {lag}, exog_index {exog_index}, strength {strength}")
        # Store ground truth
        interaction_key = f"interaction_{len(self.interaction_functions)}"
        self.ground_truth[interaction_key] = {
            "series_i": series_i,
            "series_j": series_j,
            "lag": lag,
            "exog_index": exog_index,
            "strength": strength,
            "type": interaction_type,
        }

    def generate_exogenous(
        self, n_steps: int, freq: str = "D", start_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        Generate exogenous variables (holidays, temperature, etc.).

        Parameters
        ----------
        n_steps : int
            Number of time steps
        freq : str, default="D"
            Frequency: "D" for daily, "W" for weekly
        start_date : Optional[str]
            Start date in YYYY-MM-DD format

        Returns
        -------
        pd.DataFrame
            Exogenous variables with columns: ["holiday", "temperature", ...]
        """
        if start_date is None:
            start_date = "2020-01-01"

        date_range = pd.date_range(start=start_date, periods=n_steps, freq=freq)

        # Holiday indicator (weekends + some random holidays)
        is_weekend = date_range.weekday >= 5
        random_holidays = self.random_state.rand(n_steps) < 0.05  # 5% of days
        holiday = (is_weekend | random_holidays).astype(float)

        # Synthetic temperature (annual cycle + noise)
        days = np.arange(n_steps)
        if freq == "D":
            period = 365.25
        elif freq == "W":
            period = 52.18
        else:
            period = 365.25

        temperature = (
            10
            + 15 * np.sin(2 * np.pi * days / period)
            + self.random_state.normal(0, 2, size=n_steps)
        )

        exog_df = pd.DataFrame(
            {"holiday": holiday, "temperature": temperature}, index=date_range
        )

        return exog_df

    def generate(self, **kwargs: Any) -> pd.DataFrame:
        """
        Generate synthetic multivariate time series with interaction effects.

        Parameters
        ----------
        **kwargs : Any
            Optional keyword arguments:
            - n_steps : int, default=365
                Number of time steps to generate
            - freq : str, default="D"
                Frequency: "D" for daily, "W" for weekly
            - start_date : str, default="2020-01-01"
                Start date in YYYY-MM-DD format
            - exog_data : pd.DataFrame, default=None
                Pre-generated exogenous data. If None, will be generated.
            - return_metadata : bool, default=False
                Whether to add ground truth metadata to result attributes

        Returns
        -------
        pd.DataFrame
            Generated time series with columns for each series and exogenous variables
        """
        # Parse kwargs with defaults
        n_steps = kwargs.get("n_steps", 365)
        freq = kwargs.get("freq", "D")
        start_date = kwargs.get("start_date", "2020-01-01")
        exog_data = kwargs.get("exog_data", None)
        return_metadata = kwargs.get("return_metadata", False)

        # Ensure configuration
        if self.intercept is None:
            self.configure_coefficients()

        # Generate or use provided exogenous data
        if exog_data is None:
            exog_data = self.generate_exogenous(n_steps, freq, start_date)
        else:
            assert len(exog_data) == n_steps, "Exogenous data length mismatch"

        # n_exog = exog_data.shape[1]

        # Initialize output array
        # Naming follows mathematical notation; disable naming check for this local variable
        Y = np.zeros((self.n_series, n_steps))  # noqa: N806

        # Initialize first ar_order observations with small random values
        Y[:, : self.ar_order] = (
            self.random_state.randn(self.n_series, self.ar_order) * 0.1 + 1.0
        )

        # Convert exog to numpy array
        X = exog_data.values.T  # shape: (n_exog, n_steps)

        # Generate time series
        # Narrow optional attributes for type checkers
        assert self.intercept is not None
        assert self.noise_cov is not None

        for t in range(self.ar_order, n_steps):
            # Start with intercept
            Y[:, t] = self.intercept.copy()

            # Add AR terms: Σ(Φ_l * Y_{t-l})
            for lag in range(1, self.ar_order + 1):
                Y[:, t] += self.phi_matrices[lag - 1] @ Y[:, t - lag]

            # Add exogenous terms: Σ(B_r * X_{t-r})
            for lag in range(self.exog_order + 1):
                if t >= lag:
                    Y[:, t] += self.b_matrices[lag] @ X[:, t - lag]

            # Add interaction effects
            for interaction_fn in self.interaction_functions:
                Y[:, t] += interaction_fn(Y, X[:, t], t)

            # Add noise
            noise = self.random_state.multivariate_normal(
                np.zeros(self.n_series), self.noise_cov
            )
            Y[:, t] += noise

            # Ensure non-negative (demand should be >= 0)
            Y[:, t] = np.maximum(Y[:, t], 0.0)

        # Create DataFrame
        series_cols = [f"series_{i}" for i in range(self.n_series)]
        result_df = pd.DataFrame(Y.T, columns=series_cols, index=exog_data.index)

        # Add exogenous variables
        for col in exog_data.columns:
            result_df[col] = exog_data[col].values

        # Add metadata if requested
        if return_metadata:
            result_df.attrs["ground_truth"] = self.ground_truth
            result_df.attrs["phi_matrices"] = self.phi_matrices
            result_df.attrs["b_matrices"] = self.b_matrices
            result_df.attrs["n_series"] = self.n_series
            result_df.attrs["ar_order"] = self.ar_order
            result_df.attrs["exog_order"] = self.exog_order

        return result_df

    def get_ground_truth_summary(self) -> Dict:
        """
        Get a summary of ground truth effects for evaluation.

        Returns
        -------
        Dict
            Summary of AR effects, cross-series effects, exogenous effects,
            and interaction effects
        """
        summary = {
            "ar_effects": {},
            "cross_series_effects": {},
            "exogenous_effects": {},
            "interactions": self.ground_truth,
        }

        # AR effects (diagonal of phi matrices)
        for lag, phi in enumerate(self.phi_matrices, 1):
            summary["ar_effects"][f"lag_{lag}"] = np.diag(phi).tolist()

        # Cross-series effects (off-diagonal)
        for lag, phi in enumerate(self.phi_matrices, 1):
            mask = ~np.eye(self.n_series, dtype=bool)
            if np.any(phi[mask] != 0):
                summary["cross_series_effects"][f"lag_{lag}"] = phi.tolist()

        # Exogenous effects
        for lag, b in enumerate(self.b_matrices):
            summary["exogenous_effects"][f"lag_{lag}"] = b.tolist()

        return summary
