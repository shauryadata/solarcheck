"""
solarcheck/economics.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Economics: what the system is worth over 25 years.

Planned (from the proposal):
  payback_years()        yearly savings and net cost in, simple payback out.
  cash_flows()           generator that yields one year of cash flow at a time, applying
                         panel degradation and electricity rate escalation (Part 2 generator).
  net_present_value()    NPV of the 25-year cash flows with NumPy.
  Incentive rules come from data/nj_incentives.json (no federal credit for owned systems
  installed after Dec 31, 2025; NJ ADI $/MWh depends on the registration date).
"""

import json
import math
from datetime import date, datetime
from numbers import Real
from pathlib import Path

import numpy as np

from .quote import LoanQuote, Quote


def _load_incentives():
    """Read the project's incentive rules from the JSON file."""
    from pathlib import Path
    file_path = Path("data/nj_incentives.json")
    with file_path.open(encoding="utf-8") as source:
        return json.load(source)


def _require_finite(value, name):
    """Reject nonnumeric and nonfinite financial inputs."""
    if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")


def adi_rate(registration_date):
    """Return the NJ ADI dollars per MWh for a date or ISO date string."""
    if isinstance(registration_date, datetime):
        registration_date = registration_date.date()
    elif isinstance(registration_date, str):
        registration_date = date.fromisoformat(registration_date)
    if not isinstance(registration_date, date):
        raise ValueError("registration_date must be a date or ISO date string")
    rates = _load_incentives()["nj_adi_incentive"]
    if registration_date < date(2026, 7, 27):
        return rates["residential_registered_before_2026_07_27"]
    return rates["residential_registered_on_or_after_2026_07_27"]


def cash_flows(quote, annual_kwh, annual_use_kwh, tariff, registration_date,
               rate_escalation=0.03):
    """Yield yearly operating cash flows; the initial investment is separate.

    For 2026 owned systems, use the full cash price or loan down payment as
    the initial net cost: the configured federal tax credit is zero.
    Surplus production earns no electricity savings but still earns ADI.
    """
    if not isinstance(quote, Quote):
        raise ValueError("quote must be a Quote or LoanQuote")
    for name, value in (("annual_kwh", annual_kwh),
                        ("annual_use_kwh", annual_use_kwh),
                        ("size_kw", quote.size_kw),
                        ("rate_per_kwh", tariff.rate_per_kwh),
                        ("rate_escalation", rate_escalation)):
        _require_finite(value, name)
    if annual_kwh < 0 or annual_use_kwh < 0:
        raise ValueError("annual production and use must be nonnegative")
    if quote.size_kw <= 0 or tariff.rate_per_kwh <= 0:
        raise ValueError("system size and electricity rate must be positive")
    if rate_escalation <= -1:
        raise ValueError("rate_escalation must be greater than -1")

    incentives = _load_incentives()
    assumptions = incentives["system_assumptions"]
    incentive_rate = adi_rate(registration_date)
    incentive_years = incentives["nj_adi_incentive"]["term_years"]
    om = assumptions["operations_and_maintenance_usd_per_kw_year"] * quote.size_kw
    yearly_payment = 12 * quote.monthly_payment() if isinstance(quote, LoanQuote) else 0.0

    for year in range(1, assumptions["analysis_years"] + 1):
        production = annual_kwh * (1 - assumptions["panel_degradation_per_year"]) ** (year - 1)
        rate = tariff.rate_per_kwh * (1 + rate_escalation) ** (year - 1)
        savings = min(production, annual_use_kwh) * rate
        adi = production / 1000 * incentive_rate if year <= incentive_years else 0.0
        loan_payments = yearly_payment if isinstance(quote, LoanQuote) and year <= quote.term_years else 0.0
        yield {
            "year": year,
            "production_kwh": production,
            "savings": savings,
            "adi": adi,
            "om": om,
            "loan_payments": loan_payments,
            "net": savings + adi - om - loan_payments,
        }


def payback_years(net_cost, first_year_net):
    """Return simple cash-quote payback; report first-year net for loans instead."""
    _require_finite(net_cost, "net_cost")
    _require_finite(first_year_net, "first_year_net")
    if net_cost < 0:
        raise ValueError("net_cost must be nonnegative")
    if first_year_net <= 0:
        raise ValueError("first_year_net must be positive")
    return net_cost / first_year_net


def net_present_value(net_cost, nets, discount_rate=0.05):
    """Discount year-one onward cash flows and subtract the initial net cost."""
    _require_finite(net_cost, "net_cost")
    _require_finite(discount_rate, "discount_rate")
    if net_cost < 0:
        raise ValueError("net_cost must be nonnegative")
    if discount_rate <= -1:
        raise ValueError("discount_rate must be greater than -1")
    values = list(nets)
    for value in values:
        _require_finite(value, "yearly net")
    years = np.arange(1, len(values) + 1)
    discounted = np.asarray(values, dtype=float) / (1 + discount_rate) ** years
    return float(np.sum(discounted) - net_cost)


if __name__ == "__main__":
    from types import SimpleNamespace

    cash = Quote(size_kw=8, total_price=28000)
    # Tariff is supplied as a fixed rate until the tariff module is implemented.
    tariff = SimpleNamespace(rate_per_kwh=0.2461)
    rows = list(cash_flows(cash, 10439, 12000, tariff, date(2026, 7, 27)))
    nets = [row["net"] for row in rows]
    print(f"First-year net: ${nets[0]:,.2f}")
    print(f"Cash payback: {payback_years(cash.total_price, nets[0]):.2f} years")
    print(f"25-year savings: ${sum(nets) - cash.total_price:,.2f}")
    print(f"NPV: ${net_present_value(cash.total_price, nets):,.2f}")
