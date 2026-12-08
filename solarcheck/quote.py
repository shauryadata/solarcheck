"""
solarcheck/quote.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Quote: the numbers from the installer.

Implemented:
  class Quote      system size in kW, total price, financing type (cash or loan).
                   __str__() for a readable summary, __eq__() to compare two quotes,
                   __lt__() so quotes can be sorted by price per watt.
  class LoanQuote  subclass of Quote that adds the loan term and interest rate (inheritance).
"""
import math
from numbers import Real

class Quote:
    """
    Represents a solar quote with system size, total price, and financing type.
    """
    def __init__(self, size_kw, total_price, financing_type="cash"):
        """Create a quote with finite positive size and price, or raise ValueError."""
        for name, value in (("size_kw", size_kw), ("total_price", total_price)):
            if (isinstance(value, bool) or not isinstance(value, Real)
                    or not math.isfinite(value) or value <= 0):
                raise ValueError(f"{name} must be a finite positive number")
        self.size_kw = size_kw
        self.total_price = total_price
        self.financing_type = financing_type
        self.__price_per_watt = self.total_price / (self.size_kw * 1000)

    def __eq__(self, other):
        """Check if two quotes are equal based on size, total price, and financing type."""
        if not isinstance(other, Quote):
            return NotImplemented
        return (self.size_kw == other.size_kw and
                self.total_price == other.total_price and
                self.financing_type == other.financing_type)

    def __str__(self):
        """Return a readable summary of the quote."""
        return (f"{self.size_kw} kW system, ${self.total_price:,.0f}, "
                f"financing: {self.financing_type}")
    
    def __lt__(self, other):
        """Order quotes from lowest to highest installed cost per watt."""
        if not isinstance(other, Quote):
            return NotImplemented
        return self.__price_per_watt < other.__price_per_watt


class LoanQuote(Quote):
    """
    Represents a solar quote with a loan, including loan term, down payment and interest rate.
    """
    def __init__(self, size_kw = 0.0, price = 0.0, term_years = 0, apr = 0.0,down_payment = 0.0):
        """Create a loan quote; APR is a decimal, for example 0.05 for 5%."""
        super().__init__(size_kw, total_price=price, financing_type="loan")
        if isinstance(term_years, bool) or not isinstance(term_years, int) or term_years <= 0:
            raise ValueError("term_years must be a positive integer")
        self.term_years = term_years
        self.apr = apr
        self.down_payment = down_payment
        if self.apr < 0:
            raise ValueError("apr must be nonnegative")
        if not 0 <= self.down_payment <= self.total_price:
            raise ValueError("down_payment must be between zero and price")

    def monthly_payment(self):
        """Return the amortized monthly payment, including zero-interest loans."""
        principal = self.total_price - self.down_payment
        months = self.term_years * 12
        monthly_rate = self.apr / 12
        if monthly_rate == 0:
            return principal / months
        # This form avoids cancellation for very small interest rates.
        denominator = -math.expm1(-months * math.log1p(monthly_rate))
        return principal * (monthly_rate / denominator)

    def __str__(self):
        """Return the quote summary with loan terms and the monthly payment."""
        return (f"{super().__str__()}, {self.term_years}-year loan at {self.apr:.2%} APR, "
                f"${self.down_payment:,.0f} down, ${self.monthly_payment():,.2f}/month")


if __name__ == "__main__":
    loan_quote = LoanQuote(size_kw=5, price=20000, term_years=10, down_payment=5000, apr=0.05)
    print(loan_quote)
    cash_quote = Quote(size_kw=5, total_price=15000)
    print(cash_quote)
    print(f"Loan quote equals cash quote? {loan_quote == cash_quote}")
    print("Cheapest first:", [str(quote) for quote in sorted([loan_quote, cash_quote])])
