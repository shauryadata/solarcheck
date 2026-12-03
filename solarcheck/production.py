"""
solarcheck/production.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Production: how much the system will generate.

  fetch_pvwatts()        asks the PVWatts API for the 12 monthly kWh values (saved in cache/)
  estimate_production()  monthly and yearly kWh for a Site and a system size

Run the demo from the repo root with:  python -m solarcheck.production
"""

import os

import requests
from dotenv import load_dotenv

from solarcheck.cache import cache_json
from solarcheck.exceptions import DataLoadError
from solarcheck.solar_site import Site

PVWATTS_URL = "https://developer.nlr.gov/api/pvwatts/v8.json"
LOSSES = 14    # percent lost to wiring, dirt and shade, the PVWatts default


@cache_json
def fetch_pvwatts(lat, lon, size_kw, tilt, azimuth):
    """Return the 12 monthly kWh values from PVWatts for standard panels on a fixed roof mount."""
    load_dotenv()
    params = {"api_key": os.getenv("NREL_API_KEY"), "lat": lat, "lon": lon,
              "system_capacity": size_kw, "tilt": tilt, "azimuth": azimuth,
              "module_type": 0, "array_type": 1, "losses": LOSSES}
    try:
        response = requests.get(PVWATTS_URL, params=params, timeout=30)
    except requests.RequestException:
        response = None
    if response is None or response.status_code != 200:
        raise DataLoadError("PVWatts", "the request failed, check NREL_API_KEY in .env and the internet")
    return response.json()["outputs"]["ac_monthly"]


def estimate_production(site, size_kw):
    """Return the monthly and yearly production in kWh for this site and system size."""
    monthly = fetch_pvwatts(site.lat, site.lon, float(size_kw), site.tilt, site.azimuth)
    return {"monthly_kwh": [round(kwh, 1) for kwh in monthly],
            "annual_kwh": round(sum(monthly), 1)}


if __name__ == "__main__":
    result = estimate_production(Site("07302"), 8)
    print(result["monthly_kwh"])
    print(f"{result['annual_kwh']:,.0f} kWh a year")
