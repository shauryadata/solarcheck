"""Check manual flat tariffs and their economics integration without API calls."""

import pytest

from solarcheck.economics import cash_flows
from solarcheck.quote import Quote
from solarcheck.tariff import Tariff


def test_manual_tariff():
    """Keep the energy rate and monthly fixed charge in their original units."""
    tariff = Tariff(rate_per_kwh=0.25, fixed_monthly_charge=10)
    assert tariff.rate_per_kwh == 0.25
    assert tariff.fixed_monthly_charge == 10
    assert str(tariff) == "$0.2500/kWh, $10.00/month fixed charge"


def test_default_fixed_charge():
    """A rate alone defines a tariff without a fixed charge."""
    tariff = Tariff(0.25)
    assert tariff.fixed_monthly_charge == 0
    assert tariff.monthly_bill(1000) == 250
    assert tariff.annual_use_kwh(250) == 12000


def test_bill_and_annual_use():
    """Remove the fixed charge before converting an average bill to yearly usage."""
    tariff = Tariff(0.25, 10)
    assert tariff.monthly_bill(1000) == 260
    assert tariff.annual_use_kwh(260) == 12000
    assert tariff.monthly_bill(0) == 10
    assert tariff.annual_use_kwh(10) == 0


def test_fractional_usage_round_trip():
    """Usage conversion preserves fractional kWh without rounding."""
    tariff = Tariff(0.2461, 12.50)
    monthly_kwh = 735.25
    assert tariff.annual_use_kwh(tariff.monthly_bill(monthly_kwh)) == pytest.approx(
        12 * monthly_kwh
    )


@pytest.mark.parametrize("rate", [0, -0.25, True, False, "0.25", None,
                                  float("nan"), float("inf"), -float("inf")])
def test_invalid_rate(rate):
    """A usable energy rate must be a finite positive number, not a boolean."""
    with pytest.raises(ValueError, match="rate_per_kwh"):
        Tariff(rate)


@pytest.mark.parametrize("charge", [-1, True, False, "10", None,
                                    float("nan"), float("inf"), -float("inf")])
def test_invalid_fixed_charge(charge):
    """Fixed charges must be finite nonnegative numbers."""
    with pytest.raises(ValueError, match="fixed_monthly_charge"):
        Tariff(0.25, charge)


@pytest.mark.parametrize("value", [-1, True, False, "100", None,
                                   float("nan"), float("inf"), -float("inf")])
def test_invalid_bill_conversion_inputs(value):
    """Both conversion methods reject invalid inputs rather than guessing usage."""
    tariff = Tariff(0.25, 10)
    with pytest.raises(ValueError, match="monthly_kwh"):
        tariff.monthly_bill(value)
    with pytest.raises(ValueError, match="monthly_bill"):
        tariff.annual_use_kwh(value)


def test_bill_below_fixed_charge():
    """A bill below the fixed charge cannot imply valid consumption."""
    with pytest.raises(ValueError, match="at least the fixed monthly charge"):
        Tariff(0.25, 10).annual_use_kwh(9.99)


def test_fixed_charge_is_not_solar_savings():
    """Solar offsets energy charges, not the fixed monthly charge."""
    quote = Quote(8, 28000)
    tariff = Tariff(0.25, 10)
    annual_use = tariff.annual_use_kwh(260)
    first = next(cash_flows(quote, 10000, annual_use, tariff, "2026-07-27"))
    without_fixed_charge = next(cash_flows(
        quote, 10000, annual_use, Tariff(0.25), "2026-07-27"
    ))
    assert first["savings"] == 2500
    assert first["net"] == 2998
    assert first == without_fixed_charge
