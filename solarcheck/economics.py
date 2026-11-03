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
