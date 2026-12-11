"""
solarcheck/exceptions.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Custom exceptions used across the package.

  SolarCheckError       base class, so the notebook can catch every SolarCheck error with one except
  InvalidLocationError  raised when the ZIP code is not a New Jersey ZIP code
  DataLoadError         raised when a data file or the PVWatts API cannot be read

Run the demo from the repo root with:  python -m solarcheck.exceptions
"""


class SolarCheckError(Exception):
    """Base class for all errors raised by the SolarCheck package."""


class InvalidLocationError(SolarCheckError):
    """Raised when the ZIP code is not a New Jersey ZIP code."""
    def __init__(self, zip_code, reason):
        """Store the ZIP code and the reason, and build the message."""
        self.zip_code = zip_code
        self.reason = reason
        super().__init__(f"Invalid location {zip_code}: {reason}")


class DataLoadError(SolarCheckError):
    """Raised when a data file or the PVWatts API cannot be read."""
    def __init__(self, source, reason):
        """Store the source and the reason, and build the message."""
        self.source = source
        self.reason = reason
        super().__init__(f"Could not load {source}: {reason}")


if __name__ == "__main__":
    try:
        raise InvalidLocationError(10001, "This ZIP code is in NY, SolarCheck covers New Jersey only")
    except InvalidLocationError as e:
        print(e)
    try:
        raise DataLoadError("data/x.csv", "file not found")
    except DataLoadError as e:
        print(e)
