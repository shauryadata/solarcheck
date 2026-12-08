"""Exercise the manual analysis workflow without network access."""

import csv
from datetime import datetime

import pytest

from solarcheck.analysis import QuoteAnalysis
from solarcheck.quote import LoanQuote, Quote
from solarcheck.tariff import Tariff


def run_analysis(quote=None, **overrides):
    """Run a supplied quote with fixed offline inputs and optional overrides."""
    analysis = QuoteAnalysis("NJ home", quote if quote is not None else Quote(8, 28000),
                             Tariff(0.25, fixed_monthly_charge=10))
    inputs = {
        "monthly_production_kwh": [1000] * 12,
        "annual_use_kwh": 10000,
        "registration_date": "2026-07-27",
        "benchmark_per_watt": 4,
        "benchmark_source": "Northeast residential, 2025, supplied sample",
        "rate_escalation": 0,
        "discount_rate": 0,
    }
    inputs.update(overrides)
    return analysis.run(**inputs)


def test_cash_summary_and_cash_flows():
    """Verify cash savings, payback, and lifetime totals against hand calculations."""
    result = run_analysis()
    summary = result["summary"]
    assert summary["annual_production_kwh"] == 12000
    assert summary["cost_per_watt"] == 3.5
    assert summary["price_difference_percent"] == -12.5
    assert summary["first_year_electricity_savings"] == 2500
    assert summary["average_monthly_electricity_savings"] == pytest.approx(2500 / 12)
    assert summary["first_year_net"] == 2500 + 924 - 272
    assert summary["payback_years"] == pytest.approx(28000 / 3152)
    assert len(result["cash_flows"]) == 25
    expected_nets = []
    for year in range(1, 26):
        production = 12000 * 0.995 ** (year - 1)
        adi = production / 1000 * 77 if year <= 15 else 0
        expected_nets.append(min(production, 10000) * 0.25 + adi - 272)
    assert summary["lifetime_net_benefit"] == pytest.approx(sum(expected_nets) - 28000)
    assert summary["npv"] == pytest.approx(sum(expected_nets) - 28000)


def test_loan_initial_cost_and_payback():
    """Account for the down payment and loan term without reporting cash payback."""
    quote = LoanQuote(8, 28000, term_years=10, apr=0, down_payment=4000)
    result = run_analysis(quote)
    summary = result["summary"]
    assert summary["initial_cost"] == 4000
    assert summary["monthly_loan_payment"] == 200
    assert summary["first_year_net"] == 752
    assert summary["average_monthly_electricity_savings"] == pytest.approx(2500 / 12)
    assert summary["payback_years"] is None
    assert summary["payback_status"] == "not applicable to loans"
    assert result["cash_flows"][9]["loan_payments"] == 2400
    assert result["cash_flows"][10]["loan_payments"] == 0
    cash = run_analysis()["summary"]
    assert summary["npv"] == pytest.approx(cash["npv"])


def test_nonpositive_cash_net_has_explicit_status():
    """Explain unavailable payback when cash operating benefits are nonpositive."""
    summary = run_analysis(monthly_production_kwh=[0] * 12)["summary"]
    assert summary["first_year_net"] == -272
    assert summary["payback_years"] is None
    assert summary["payback_status"] == "no positive simple payback"


def test_discounted_npv_and_registration_date():
    """Normalize datetime registration and discount each year's net benefit."""
    result = run_analysis(discount_rate=0.1,
                          registration_date=datetime(2026, 7, 26, 23, 59))
    summary = result["summary"]
    assert summary["registration_date"] == "2026-07-26"
    assert summary["first_year_net"] == 2500 + 1020 - 272
    expected = -28000 + sum(
        row["net"] / 1.1 ** row["year"] for row in result["cash_flows"]
    )
    assert summary["npv"] == pytest.approx(expected)


@pytest.mark.parametrize("overrides", [
    {"monthly_production_kwh": [1000] * 11},
    {"monthly_production_kwh": [1000] * 13},
    {"monthly_production_kwh": [-1] * 12},
    {"monthly_production_kwh": [float("nan")] * 12},
    {"monthly_production_kwh": [True] * 12},
    {"annual_use_kwh": -1},
    {"benchmark_per_watt": 0},
    {"benchmark_per_watt": float("inf")},
    {"benchmark_source": " "},
    {"registration_date": "invalid"},
    {"rate_escalation": -1},
    {"discount_rate": -1},
])
def test_invalid_run_inputs(overrides):
    """Reject invalid production, benchmark, date, and financial assumptions."""
    with pytest.raises(ValueError):
        run_analysis(**overrides)


@pytest.mark.parametrize(("field", "value"), [
    ("size_kw", 0),
    ("total_price", -1),
    ("financing_type", "loan"),
])
def test_invalid_quote_inputs(field, value):
    """Revalidate quotes whose public attributes were changed after construction."""
    quote = Quote(8, 28000)
    setattr(quote, field, value)
    with pytest.raises(ValueError):
        run_analysis(quote)


def test_csv_summary_and_file_errors(tmp_path):
    """Export a complete summary and propagate errors for unwritable paths."""
    quote = LoanQuote(8, 28000, 10, 0, 4000)
    analysis = QuoteAnalysis("NJ home", quote, Tariff(0.25, 10))
    result = run_analysis(quote)
    result["summary"]["site"] = "Home, NJ"
    path = tmp_path / "report.csv"
    analysis.to_csv(result, path)
    with path.open(newline="", encoding="utf-8") as source:
        reader = csv.DictReader(source)
        rows = list(reader)
        assert reader.fieldnames == list(result["summary"])
    assert len(rows) == 1
    assert rows[0]["site"] == "Home, NJ"
    assert rows[0]["payback_years"] == ""
    assert rows[0]["payback_status"] == "not applicable to loans"
    assert rows[0]["benchmark_source"] == result["summary"]["benchmark_source"]
    assert float(rows[0]["npv"]) == pytest.approx(result["summary"]["npv"])
    with pytest.raises(FileNotFoundError):
        analysis.to_csv(result, tmp_path / "missing" / "report.csv")


def test_supplied_monthly_generator_is_copied():
    """Materialize monthly production supplied as a one-shot generator."""
    result = run_analysis(monthly_production_kwh=(1000 for _ in range(12)))
    assert result["monthly_production_kwh"] == [1000] * 12
