"""
solarcheck/quote.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Quote: the numbers from the installer.

Planned (from the proposal):
  class Quote      system size in kW, total price, financing type (cash or loan).
                   __str__() for a readable summary, __eq__() to compare two quotes,
                   __lt__() so quotes can be sorted by price per watt.
  class LoanQuote  subclass of Quote that adds the loan term and interest rate (inheritance).
"""
