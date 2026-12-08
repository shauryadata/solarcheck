"""
solarcheck/analysis.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Analysis: combine supplied production and benchmark data with quote economics.

Accepts a site label, twelve monthly production values, and a sourced benchmark.
The notebook supplies these from Site, PVWatts estimation, and benchmark loading.
"""

import csv
import math
from datetime import date, datetime
from numbers import Real
from pathlib import Path

from .economics import cash_flows, net_present_value, payback_years
from .quote import LoanQuote, Quote
from .tariff import Tariff


def _require_nonnegative(value, name):
    """Reject invalid physical and financial inputs before calculation."""
    if isinstance(value, bool) or not isinstance(value, Real) or not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    if value < 0:
        raise ValueError(f"{name} must be nonnegative")


class QuoteAnalysis:
    """Coordinate one quote and tariff for a manually labelled site."""

    def __init__(self, site, quote, tariff):
        """Store a nonempty site label, a Quote or LoanQuote, and a Tariff."""
        if not isinstance(site, str) or not site.strip():
            raise ValueError("site must be a nonempty label")
        if not isinstance(quote, Quote):
            raise ValueError("quote must be a Quote or LoanQuote")
        if not isinstance(tariff, Tariff):
            raise ValueError("tariff must be a Tariff")
        self.site = site.strip()
        self.quote = quote
        self.tariff = tariff

    def run(self, *, monthly_production_kwh, annual_use_kwh, registration_date,
            benchmark_per_watt, benchmark_source, rate_escalation=0.03,
            discount_rate=0.05):
        """Return summary, monthly production, and yearly cash-flow dictionaries.

        Monthly production must contain twelve nonnegative kWh values in
        January-to-December order. The benchmark is a positive USD/W value;
        its source should identify geography, vintage, and data origin.
        Calculations use the economics module's configured owned-system rules.
        """
        monthly = list(monthly_production_kwh)
        if len(monthly) != 12:
            raise ValueError("monthly_production_kwh must contain twelve values")
        for value in monthly:
            _require_nonnegative(value, "monthly production")
        _require_nonnegative(annual_use_kwh, "annual_use_kwh")
        _require_nonnegative(benchmark_per_watt, "benchmark_per_watt")
        if benchmark_per_watt == 0:
            raise ValueError("benchmark_per_watt must be positive")
        if not isinstance(benchmark_source, str) or not benchmark_source.strip():
            raise ValueError("benchmark_source must be a nonempty label")
        if isinstance(registration_date, datetime):
            registration_date = registration_date.date()
        elif isinstance(registration_date, str):
            registration_date = date.fromisoformat(registration_date)
        if not isinstance(registration_date, date):
            raise ValueError("registration_date must be a date or ISO date string")

        quote = self.quote
        _require_nonnegative(quote.size_kw, "size_kw")
        _require_nonnegative(quote.total_price, "total_price")
        if quote.size_kw == 0:
            raise ValueError("size_kw must be positive")
        is_loan = isinstance(quote, LoanQuote)
        financing = "loan" if is_loan else "cash"
        if quote.financing_type != financing:
            raise ValueError("financing_type must match the quote class")
        if is_loan:
            _require_nonnegative(quote.apr, "apr")
            _require_nonnegative(quote.down_payment, "down_payment")
            if quote.down_payment > quote.total_price:
                raise ValueError("down_payment must not exceed total_price")
            if (isinstance(quote.term_years, bool)
                    or not isinstance(quote.term_years, int) or quote.term_years <= 0):
                raise ValueError("term_years must be a positive integer")

        annual_kwh = sum(monthly)
        rows = list(cash_flows(quote, annual_kwh, annual_use_kwh, self.tariff,
                               registration_date, rate_escalation))
        nets = [row["net"] for row in rows]
        initial_cost = quote.down_payment if is_loan else quote.total_price
        npv = net_present_value(initial_cost, nets, discount_rate)
        first = rows[0]
        payback = None
        if is_loan:
            payback_status = "not applicable to loans"
        elif first["net"] <= 0:
            payback_status = "no positive simple payback"
        else:
            payback = payback_years(initial_cost, first["net"])
            payback_status = "simple cash payback"

        cost_per_watt = quote.total_price / (quote.size_kw * 1000)
        summary = {
            "site": self.site,
            "size_kw": quote.size_kw,
            "total_price": quote.total_price,
            "financing": financing,
            "initial_cost": initial_cost,
            "loan_term_years": quote.term_years if is_loan else None,
            "loan_apr": quote.apr if is_loan else None,
            "monthly_loan_payment": first["loan_payments"] / 12,
            "annual_production_kwh": annual_kwh,
            "annual_use_kwh": annual_use_kwh,
            "cost_per_watt": cost_per_watt,
            "benchmark_per_watt": benchmark_per_watt,
            "benchmark_source": benchmark_source.strip(),
            "price_difference_percent": 100 * (cost_per_watt / benchmark_per_watt - 1),
            "rate_per_kwh": self.tariff.rate_per_kwh,
            "fixed_monthly_charge": self.tariff.fixed_monthly_charge,
            "registration_date": registration_date.isoformat(),
            "rate_escalation": rate_escalation,
            "discount_rate": discount_rate,
            "analysis_years": len(rows),
            "first_year_electricity_savings": first["savings"],
            "average_monthly_electricity_savings": first["savings"] / 12,
            "first_year_net": first["net"],
            "payback_years": payback,
            "payback_status": payback_status,
            "lifetime_net_benefit": sum(nets) - initial_cost,
            "npv": npv,
        }
        return {
            "summary": summary,
            "monthly_production_kwh": monthly,
            "cash_flows": rows,
        }

    @staticmethod
    def to_csv(result, path):
        """Write one summary row; propagate file errors to the caller.

        Monetary fields are USD, energy fields are kWh, and rates use decimal
        fractions except price_difference_percent. None becomes a blank cell;
        payback_status explains why payback is unavailable.
        """
        summary = result["summary"]
        with Path(path).open("w", newline="", encoding="utf-8") as output:
            writer = csv.DictWriter(output, fieldnames=list(summary))
            writer.writeheader()
            writer.writerow(summary)
