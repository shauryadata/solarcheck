"""
solarcheck/cache.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Cache: keep API responses on disk.

Planned (from the proposal, Part 2 decorator):
  cache_json  decorator that saves an API response as a JSON file under cache/ and returns
              the saved copy on repeated calls, so notebook re-runs do not hit rate limits.
              Falls back to the saved copy when the API call fails.
"""
