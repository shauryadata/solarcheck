"""
tests/test_production.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Pytest case for solarcheck/production.py. It does not call the API.

Run from the repo root with:  pytest
"""

from solarcheck import production
from solarcheck.solar_site import Site


def test_estimate_production_adds_up_the_months(monkeypatch):
    """With 100 kWh in every month the year must be 1,200 kWh."""
    monkeypatch.setattr(production, "fetch_pvwatts", lambda *args: [100.0] * 12)
    result = production.estimate_production(Site("07302"), 8)
    assert result["monthly_kwh"] == [100.0] * 12
    assert result["annual_kwh"] == 1200
