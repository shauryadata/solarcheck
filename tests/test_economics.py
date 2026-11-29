"""Check economics with hand-calculated values and no API calls."""

from datetime import date, datetime
from types import SimpleNamespace

import pytest

from solarcheck.economics import adi_rate, cash_flows, net_present_value, payback_years
from solarcheck.quote import LoanQuote, Quote


@pytest.mark.parametrize(("registered", "expected"), [
    (date(2026, 7, 26), 85),
    (date(2026, 7, 27), 77),
    ("2026-07-28", 77),
    (datetime(2026, 7, 26, 23, 59), 85),
])
def test_adi_date_boundary(registered, expected):
    """The new incentive starts exactly on July 27."""
    assert adi_rate(registered) == expected


def test_cash_flows_numbers():
    """Check the required rows, first-year totals, degradation, and ADI expiry."""
    quote = Quote(8, 28000)
    tariff = SimpleNamespace(rate_per_kwh=0.25)
    flows = cash_flows(quote, 10000, 12000, tariff, "2026-07-26")
    assert iter(flows) is flows
    rows = list(flows)
    assert len(rows) == 25
    assert [row["year"] for row in rows] == list(range(1, 26))
    assert rows[0] == {
        "year": 1, "production_kwh": 10000, "savings": 2500,
        "adi": 850, "om": 272, "loan_payments": 0, "net": 3078,
    }
    assert rows[1]["production_kwh"] == pytest.approx(9950)
    assert rows[1]["savings"] == pytest.approx(9950 * 0.2575)
    assert rows[14]["adi"] == pytest.approx(10000 * 0.995 ** 14 / 1000 * 85)
    assert rows[15]["adi"] == 0
    assert rows[24]["production_kwh"] == pytest.approx(10000 * 0.995 ** 24)
    assert all(row["om"] == 272 for row in rows)


def test_surplus_production():
    """Surplus earns ADI but not electricity savings."""
    rows = list(cash_flows(Quote(8, 28000), 10000, 8000,
                           SimpleNamespace(rate_per_kwh=0.25), "2026-07-27"))
    assert rows[0]["savings"] == 2000
    assert rows[0]["adi"] == 770
    assert rows[0]["net"] == 2498


@pytest.mark.parametrize("apr", [0, 0.05])
def test_loan_payments_end_at_term(apr):
    """Loan expenses stop after the last term year, including zero APR."""
    quote = LoanQuote(size_kw=8, price=28000, term_years=10, apr=apr, down_payment=4000)
    rows = list(cash_flows(quote, 10000, 12000,
                           SimpleNamespace(rate_per_kwh=0.25), "2026-07-27"))
    if apr == 0:
        expected = 2400
    else:
        r = 0.05 / 12
        expected = 12 * 24000 * r / (1 - (1 + r) ** -120)
    assert rows[0]["loan_payments"] == pytest.approx(expected)
    assert rows[9]["loan_payments"] == pytest.approx(expected)
    assert rows[10]["loan_payments"] == 0
    assert rows[0]["net"] == pytest.approx(2500 + 770 - 272 - expected)


def test_zero_production():
    """Zero production still incurs maintenance."""
    first = next(cash_flows(Quote(8, 28000), 0, 12000,
                            SimpleNamespace(rate_per_kwh=0.25), "2026-07-27"))
    assert first["net"] == -272


def test_payback():
    """Use full cash cost and positive first-year net."""
    assert payback_years(28000, 2800) == 10


@pytest.mark.parametrize("first_year_net", [0, -1, float("nan"), float("inf")])
def test_invalid_payback(first_year_net):
    """Nonpositive or nonfinite net cannot produce a meaningful payback."""
    with pytest.raises(ValueError):
        payback_years(28000, first_year_net)


def test_npv():
    """Discount from year one, not year zero; accept a generator."""
    assert net_present_value(1000, (net for net in [600, 600]), 0.1) == pytest.approx(
        -1000 + 600 / 1.1 + 600 / 1.1 ** 2
    )
    assert net_present_value(1000, [600, -200], 0) == -600
    assert net_present_value(1000, []) == -1000
    assert net_present_value(4000, [2400], 0) == -1600


@pytest.mark.parametrize("rate", [-1, -2, float("nan"), float("inf")])
def test_invalid_discount_rate(rate):
    """Undefined discount factors are rejected."""
    with pytest.raises(ValueError):
        net_present_value(1000, [600], rate)


@pytest.mark.parametrize(("production", "use", "rate", "escalation"), [
    (-1, 12000, 0.25, 0.03),
    (10000, -1, 0.25, 0.03),
    (10000, 12000, 0, 0.03),
    (10000, 12000, 0.25, -1),
    (float("nan"), 12000, 0.25, 0.03),
])
def test_invalid_cash_flow_inputs(production, use, rate, escalation):
    """Invalid physical or financial inputs fail when the generator is consumed."""
    with pytest.raises(ValueError):
        list(cash_flows(Quote(8, 28000), production, use,
                       SimpleNamespace(rate_per_kwh=rate), "2026-07-27", escalation))


def test_data_path_independent_of_working_directory(tmp_path, monkeypatch):
    """Incentive lookup uses the project path rather than the caller's directory."""
    monkeypatch.chdir(tmp_path)
    assert adi_rate("2026-07-27") == 77


def test_invalid_registration_date():
    """Invalid registration dates are not replaced with a default incentive."""
    with pytest.raises(ValueError):
        adi_rate("not-a-date")
