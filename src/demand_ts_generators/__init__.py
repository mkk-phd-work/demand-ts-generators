"""
Demand Time Series Generators

A library for generating synthetic time series data for demand forecasting problems.
"""

from demand_ts_generators.base import BaseGenerator
from demand_ts_generators.exogenous_factors import ExogenousFactorsGenerator
from demand_ts_generators.hierarchical import HierarchicalGroupedGenerator
from demand_ts_generators.multi_series_dependent import MultiSeriesDependentGenerator
from demand_ts_generators.multi_series_independent import MultiSeriesIndependentGenerator
from demand_ts_generators.single_series import SingleSeriesGenerator

__version__ = "0.1.0"

__all__ = [
    "BaseGenerator",
    "SingleSeriesGenerator",
    "MultiSeriesIndependentGenerator",
    "MultiSeriesDependentGenerator",
    "HierarchicalGroupedGenerator",
    "ExogenousFactorsGenerator",
]
