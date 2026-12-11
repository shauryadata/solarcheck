"""Check quote validation, comparisons, and loan payments without API calls."""

import pytest

from solarcheck.quote import LoanQuote, Quote


@pytest.mark.parametrize("field", ["size_kw", "total_price"])
@pytest.mark.parametrize("value", [
    0, -1, True, False, "8", None, float("nan"), float("inf"), -float("inf"),
])
def test_invalid_quote_numbers(field, value):
    """Size and price must be finite positive numbers, excluding booleans."""
    inputs = {"size_kw": 8, "total_price": 28000}
    inputs[field] = value
    with pytest.raises(ValueError, match=field):
        Quote(**inputs)


@pytest.mark.parametrize(("size_kw", "price"), [(0, 28000), (8, -5), (8, "28000")])
def test_loan_inherits_quote_validation(size_kw, price):
    """Loans reject invalid size and price through the base constructor."""
    with pytest.raises(ValueError):
        LoanQuote(size_kw, price, term_years=10)


def test_quote_comparisons_and_summary():
    """Valid quotes retain their values, readable summary, and cost ordering."""
    cash = Quote(8, 28000)
    cheaper = Quote(10, 30000)
    assert cash.size_kw == 8
    assert cash.total_price == 28000
    assert cash.financing_type == "cash"
    assert str(cash) == "8 kW system, $28,000, financing: cash"
    assert cash == Quote(8, 28000)
    assert cash != LoanQuote(8, 28000, 10)
    assert sorted([cash, cheaper]) == [cheaper, cash]


@pytest.mark.parametrize(("apr", "expected"), [(0, 200), (0.05, 254.5572365737813)])
def test_loan_monthly_payment(apr, expected):
    """Payments amortize the financed principal with zero or positive APR."""
    quote = LoanQuote(8, 28000, term_years=10, apr=apr, down_payment=4000)
    assert quote.monthly_payment() == pytest.approx(expected)


@pytest.mark.parametrize("term", [0, -1, True, 1.5, "10"])
def test_invalid_loan_term(term):
    """Loan terms must remain positive whole years."""
    with pytest.raises(ValueError, match="term_years"):
        LoanQuote(8, 28000, term_years=term)


@pytest.mark.parametrize("inputs", [
    {"apr": -0.01}, {"down_payment": -1}, {"down_payment": 28001},
])
def test_invalid_loan_financing(inputs):
    """Negative interest and down payments outside the price remain invalid."""
    with pytest.raises(ValueError):
        LoanQuote(8, 28000, term_years=10, **inputs)
