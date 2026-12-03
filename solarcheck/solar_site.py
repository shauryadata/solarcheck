"""
solarcheck/solar_site.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Site: where the system goes.

  normalize_zip()  turns user input into a clean 5-digit ZIP code string
  class Site       ZIP code, city, latitude and longitude (looked up with pgeocode), roof tilt and
                   direction (azimuth). Raises InvalidLocationError when the ZIP code is not in New Jersey.

Run the demo from the repo root with:  python -m solarcheck.solar_site
"""

import pandas as pd
import pgeocode

from solarcheck.exceptions import InvalidLocationError

STATE_CODE = "NJ"          # SolarCheck covers New Jersey only
DEFAULT_TILT = 20.0        # degrees up from flat, a common roof pitch
DEFAULT_AZIMUTH = 180.0    # degrees clockwise from north, 180 means facing south


def normalize_zip(zip_code):
    """Return the ZIP code as a 5-character string of digits.

    New Jersey ZIP codes start with 0, so the integer 7302 must become "07302".
    Raises InvalidLocationError when the result is not exactly 5 digits.
    """
    zip_code = str(zip_code).strip().zfill(5)
    if len(zip_code) != 5 or not zip_code.isdigit():
        raise InvalidLocationError(zip_code, "ZIP code must be exactly 5 digits")
    return zip_code


class Site:
    """The home where the solar system will be installed."""

    def __init__(self, zip_code, tilt=DEFAULT_TILT, azimuth=DEFAULT_AZIMUTH):
        """Look up the ZIP code and store the location and the roof details.

        zip_code: str or int, a New Jersey ZIP code
        tilt:     roof tilt in degrees, from 0 (flat) to 90 (vertical)
        azimuth:  roof direction in degrees, from 0 up to (not including) 360
        """
        self.zip_code = normalize_zip(zip_code)

        # every field is NaN when the ZIP code does not exist
        record = pgeocode.Nominatim("us").query_postal_code(self.zip_code)
        if pd.isna(record.latitude):
            raise InvalidLocationError(self.zip_code, "ZIP code not found")
        if record.state_code != STATE_CODE:
            raise InvalidLocationError(self.zip_code, f"ZIP code is in {record.state_code}, not {STATE_CODE}")
        self.city = record.place_name
        self.lat = float(record.latitude)
        self.lon = float(record.longitude)

        self.tilt = float(tilt)
        if self.tilt < 0 or self.tilt > 90:
            raise ValueError("Tilt must be between 0 and 90 degrees")
        self.azimuth = float(azimuth)
        if self.azimuth < 0 or self.azimuth >= 360:
            raise ValueError("Azimuth must be between 0 and 360 degrees")

    @property
    def coordinates(self):
        """Return (latitude, longitude) as a tuple."""
        return (self.lat, self.lon)

    def __str__(self):
        """Readable summary, for example: Jersey City, NJ 07302 (40.72, -74.05), tilt 20, azimuth 180"""
        return f"{self.city}, {STATE_CODE} {self.zip_code} ({self.lat:.2f}, {self.lon:.2f}), tilt {self.tilt}, azimuth {self.azimuth}"


if __name__ == "__main__":
    try:
        site = Site("07302")
        print(site)
    except InvalidLocationError as e:
        print(e)
    try:
        site = Site("10001")
        print(site)
    except InvalidLocationError as e:
        print(e)
