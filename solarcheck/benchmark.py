"""
solarcheck/benchmark.py

SolarCheck: Solar Quote Evaluation and Payback Analysis (AAI 551, Stevens Institute of Technology, Fall 2026)
Group 7: Shauryaditya Singh and Deeraj Rao
Benchmark: is the price fair?

Planned (from the proposal):
  load_benchmark()   reads data/tts_northeast_residential_priced.csv.gz with pandas
                     (New Jersey rows in the LBNL file carry no prices, see data/README.md).
  price_per_watt()   total price divided by system size in watts, compared with the benchmark
                     median and the published New Jersey figures in data/nj_incentives.json.
"""
