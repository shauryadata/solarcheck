"""
solarcheck/benchmark.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Benchmark: is the price fair?

  load_benchmark()    price per watt of real home systems in nearby states (the LBNL file has
                      no prices for New Jersey, see data/README.md)
  price_per_watt()    compares a quote with those prices and gives a verdict
  nj_typical_size()   median size of New Jersey home systems

Run the demo from the repo root with:  python -m solarcheck.benchmark
"""

import os

import pandas as pd

from solarcheck.exceptions import DataLoadError

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
PRICED_FILE = os.path.join(DATA_DIR, "tts_northeast_residential_priced.csv.gz")
NJ_FILE = os.path.join(DATA_DIR, "tts_nj_residential.csv.gz")
SOURCE = "LBNL Tracking the Sun 2026, home systems in NY, CT, MA, DE, RI and NH, 2023 to 2025"


def read_column(path, column):
    """Read one column of a data file, or raise DataLoadError when it cannot be read."""
    try:
        return pd.read_csv(path, usecols=[column])[column]
    except (OSError, ValueError) as e:
        raise DataLoadError(path, e)


def load_benchmark(path=PRICED_FILE):
    """Return the price per watt of real home systems, without the impossible values."""
    prices = read_column(path, "price_per_watt_usd")
    return prices[(prices >= 1) & (prices <= 10)]    # the raw file has typos like $2,417 per watt


def price_per_watt(quote):
    """Compare the quote's price per watt with the middle half of the real systems."""
    prices = load_benchmark()
    low = float(prices.quantile(0.25))
    median = float(prices.median())
    high = float(prices.quantile(0.75))
    quote_per_watt = quote.total_price / (quote.size_kw * 1000)
    if quote_per_watt < low:
        verdict = "low"
    elif quote_per_watt > high:
        verdict = "high"
    else:
        verdict = "typical"
    return {"quote_per_watt": round(quote_per_watt, 2), "low_per_watt": round(low, 2),
            "median_per_watt": round(median, 2), "high_per_watt": round(high, 2),
            "verdict": verdict, "source": SOURCE}


def nj_typical_size(path=NJ_FILE):
    """Return the median size in kW of New Jersey home systems installed since 2023."""
    return round(float(read_column(path, "PV_system_size_DC").median()), 2)


if __name__ == "__main__":
    from solarcheck.quote import Quote

    print(price_per_watt(Quote(8, 28000)))
    print("Typical New Jersey system:", nj_typical_size(), "kW")
