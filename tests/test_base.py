"""Tests for the base generator class."""

from typing import Any

import pandas as pd

from demand_ts_generators.base import BaseGenerator


class DummyGenerator(BaseGenerator):
    """Dummy generator for testing purposes."""

    def generate(self, **kwargs: Any) -> pd.DataFrame:
        """Generate dummy data."""
        return pd.DataFrame()

def test_base_generator_initialization() -> None:
    """Test base generator initialization."""
    generator = DummyGenerator(seed=42)
    assert generator.seed == 42
    assert generator.random_state is not None


def test_base_generator_set_seed() -> None:
    """Test setting random seed."""
    generator = DummyGenerator()
    generator.set_seed(123)
    assert generator.seed == 123


def test_base_generator_get_config() -> None:
    """Test get_config method."""
    generator = DummyGenerator(seed=42)
    config = generator.get_config()
    assert config["seed"] == 42


# TODO: Add more comprehensive tests for base generator functionality
