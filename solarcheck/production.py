"""
solarcheck/production.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Production: how much the system will generate.

Planned (from the proposal):
  estimate_production()  calls the PVWatts v8 API for the site and system size and returns
                         monthly and annual kWh. Uses the cache decorator from cache.py.
"""
