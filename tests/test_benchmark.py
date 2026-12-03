"""
tests/test_benchmark.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Pytest cases for solarcheck/benchmark.py.

Run from the repo root with:  pytest
"""

import pytest

from solarcheck.benchmark import load_benchmark, nj_typical_size, price_per_watt
from solarcheck.exceptions import DataLoadError
from solarcheck.quote import Quote


def test_price_per_watt_verdicts():
    """$28,000 for 8 kW is $3.50 per watt, which is typical. $48,000 is high and $16,000 is low."""
    result = price_per_watt(Quote(8, 28000))
    assert result["quote_per_watt"] == 3.5
    assert result["verdict"] == "typical"
    assert price_per_watt(Quote(8, 48000))["verdict"] == "high"
    assert price_per_watt(Quote(8, 16000))["verdict"] == "low"


def test_benchmark_has_no_impossible_prices():
    """Every price left in the benchmark is between $1 and $10 per watt."""
    prices = load_benchmark()
    assert prices.min() >= 1
    assert prices.max() <= 10


def test_nj_typical_size():
    """The median New Jersey home system is between 5 and 12 kW."""
    assert 5 < nj_typical_size() < 12


def test_missing_file_raises_data_load_error():
    """A data file that does not exist must raise DataLoadError."""
    with pytest.raises(DataLoadError):
        load_benchmark("data/no_such_file.csv")
