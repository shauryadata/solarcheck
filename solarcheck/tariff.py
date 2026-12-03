"""
solarcheck/tariff.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Tariff: what the utility charges.

Manual flat-rate tariffs are supported. OpenAI lookup is planned.
"""

import math
from numbers import Real


def _require_nonnegative(value, name):
    """Reject nonnumeric, nonfinite, and negative tariff inputs."""
    if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if value < 0:
        raise ValueError(f"{name} must be nonnegative")


class Tariff:
    """A flat energy rate in USD/kWh plus an unavoidable monthly charge in USD."""

    def __init__(self, rate_per_kwh, fixed_monthly_charge=0.0):
        """Create a manual tariff with a positive rate and nonnegative fixed charge."""
        _require_nonnegative(rate_per_kwh, "rate_per_kwh")
        _require_nonnegative(fixed_monthly_charge, "fixed_monthly_charge")
        if rate_per_kwh == 0:
            raise ValueError("rate_per_kwh must be positive")
        self.rate_per_kwh = rate_per_kwh
        self.fixed_monthly_charge = fixed_monthly_charge

    def monthly_bill(self, monthly_kwh):
        """Estimate a bill from consumption; taxes and variable fees are excluded."""
        _require_nonnegative(monthly_kwh, "monthly_kwh")
        return monthly_kwh * self.rate_per_kwh + self.fixed_monthly_charge

    def annual_use_kwh(self, monthly_bill):
        """Estimate annual use from an average monthly bill under this flat tariff."""
        _require_nonnegative(monthly_bill, "monthly_bill")
        if monthly_bill < self.fixed_monthly_charge:
            raise ValueError("monthly_bill must be at least the fixed monthly charge")
        return 12 * (monthly_bill - self.fixed_monthly_charge) / self.rate_per_kwh

    def __str__(self):
        """Return a readable summary with the rate's units."""
        return (f"${self.rate_per_kwh:.4f}/kWh, "
                f"${self.fixed_monthly_charge:.2f}/month fixed charge")


if __name__ == "__main__":
    tariff = Tariff(rate_per_kwh=0.25, fixed_monthly_charge=10)
    print(tariff)
    print(f"Bill for 1,000 kWh: ${tariff.monthly_bill(1000):,.2f}")
    print(f"Annual use from a $260 average bill: {tariff.annual_use_kwh(260):,.0f} kWh")
