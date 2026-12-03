"""
tests/test_solar_site.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Pytest cases for solarcheck/solar_site.py.

Run from the repo root with:  pytest
"""

import pytest

from solarcheck.exceptions import InvalidLocationError
from solarcheck.solar_site import Site, normalize_zip


def test_normalize_zip_keeps_leading_zero():
    """The integer 7302 and the string ' 07302 ' both become '07302'."""
    assert normalize_zip(7302) == "07302"
    assert normalize_zip(" 07302 ") == "07302"


def test_site_in_new_jersey():
    """ZIP code 07302 is Jersey City, latitude about 40.72 and longitude about -74.05."""
    site = Site("07302")
    assert site.city == "Jersey City"
    assert site.coordinates == pytest.approx((40.72, -74.05), abs=0.05)


def test_zip_outside_new_jersey_raises():
    """A New York ZIP code must raise InvalidLocationError."""
    with pytest.raises(InvalidLocationError):
        Site("10001")


def test_bad_tilt_raises_value_error():
    """A tilt of 120 degrees is not possible and must raise ValueError."""
    with pytest.raises(ValueError):
        Site("07302", tilt=120)
