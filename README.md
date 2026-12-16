# SolarCheck: Solar Quote Evaluation and Payback Analysis

AAI 551 (Python) course project, Stevens Institute of Technology, Fall 2026. Group 7.

## Project description

SolarCheck checks a residential solar quote for a home in New Jersey. The user enters the address or ZIP code, the monthly electricity bill, and the numbers from the quote (system size in kW, total price, and whether it is cash or loan). The program estimates how much electricity the system will produce, compares the price per watt with public benchmarks, and works out monthly savings, simple payback, 25-year savings and NPV under the rules that apply in 2026.

### Functionalities

- Validates cash and loan quotes, compares installed cost per watt, and calculates
  monthly loan payments, including zero-interest loans.

### Quote models

```python
from solarcheck.quote import LoanQuote, Quote

cash = Quote(size_kw=8, price=28000)  # financing defaults to "cash"
loan = LoanQuote(size_kw=8, price=28000, term_years=10, apr=0.05, down_payment=5000)
print(cash.cost_per_watt)
print(loan.monthly_payment())
```

APR is a decimal (`0.05` means 5%). Loan terms are positive whole years.
Quotes compare equal when size, price, and financing match; loan terms are not
part of equality. Sorting quotes orders them by cost per watt.
The shared interface uses `price`, `financing`, `term_years`, and `apr`, replacing
the earlier prototype names. Use the `cost_per_watt` property rather than a
`price_per_watt()` method.

Run the demo with `python -m solarcheck.quote` and its tests with
`python -m pytest tests/test_quote.py`.

## Manual tariffs

```python
from solarcheck.tariff import Tariff

tariff = Tariff(rate_per_kwh=0.25, fixed_monthly_charge=10)
print(tariff.monthly_bill(1000))  # $260 for 1,000 kWh
annual_use = tariff.annual_use_kwh(260)  # 12,000 kWh from an average monthly bill
```

The energy rate is in USD/kWh and must be finite and positive. The fixed
monthly charge is in USD, defaults to zero, and must be finite and nonnegative.
Conversions reject invalid inputs and bills below the fixed charge.
These estimates assume a flat rate and exclude taxes, tiered/time-of-use rates,
and other variable fees. Use an average monthly bill for annual usage; actual
metered annual kWh is preferable when available.

Pass the tariff directly to `cash_flows(...)`. Fixed charges remain payable
after solar installation and are not counted as energy savings.
OpenEI lookup is not implemented yet.

Run `python -m solarcheck.tariff` for the demo and
`python -m pytest tests/test_tariff.py` for offline tests.

## Economics

`solarcheck.economics` reads the assumptions and NJ ADI rates from
`data/nj_incentives.json`. `cash_flows(...)` yields 25 yearly dictionaries with
`year`, `production_kwh`, `savings`, `adi`, `om`, `loan_payments`, and `net`.
Registration dates can be `datetime.date` objects or ISO strings (`2026-07-27`).
Production degrades from year two; ADI ends after year 15, and loan payments
end after the loan term. Electricity savings exclude surplus production.

For 2026 owned systems, pass the full cash price or loan down payment as
`net_cost` to `net_present_value(net_cost, nets, discount_rate=0.05)`.
Build yearly nets with `[row["net"] for row in cash_flows(...)]`.
Use `payback_years(net_cost, first_year_net)` only for cash quotes; for loans,
report first-year net instead.

Run the fixed-input demo with `python -m solarcheck.economics` and the
offline tests with `python -m pytest tests/test_economics.py`.
The demo uses a manually entered `Tariff` with a fixed electricity rate.

## Manual quote analysis

`QuoteAnalysis` combines a quote and tariff with supplied production and benchmark
data. Site lookup, PVWatts estimation, and automatic benchmark loading are still
planned; for now, `site` is a descriptive label, not a validated location.

```python
from solarcheck.analysis import QuoteAnalysis
from solarcheck.quote import Quote
from solarcheck.tariff import Tariff

tariff = Tariff(rate_per_kwh=0.25, fixed_monthly_charge=10)
analysis = QuoteAnalysis("NJ home", Quote(size_kw=8, total_price=28000), tariff)
result = analysis.run(
    monthly_production_kwh=[1000] * 12,  # illustrative values, January to December
    annual_use_kwh=tariff.annual_use_kwh(260),
    registration_date="2026-07-27",
    benchmark_per_watt=4.0,
    benchmark_source="Illustrative Northeast residential benchmark, USD/W",
)
print(result["summary"])
analysis.to_csv(result, "report.csv")
```

Production requires exactly twelve finite, nonnegative kWh values; annual
production is their sum. The supplied benchmark must be positive in USD/W,
with a source label identifying its geography, vintage, and origin. The price
difference is a percentage relative to that benchmark, not a fairness verdict.

The result contains `summary`, `monthly_production_kwh`, and `cash_flows`.
The CSV contains one summary row, retaining full numeric precision and the
benchmark source. Monetary fields are USD; escalation, discount rate, and APR
are decimal fractions. `analysis_years` reports the configured horizon.
Average monthly electricity savings are first-year electricity savings divided
by twelve, not a seasonal forecast or net loan cash flow. Fixed utility charges
remain payable and do not count as savings.

Cash payback uses first-year net (including ADI and maintenance). Loans have no
simple-payback value; cash quotes with nonpositive first-year net also have no
value. `payback_status` explains the blank CSV cell in either case.
`lifetime_net_benefit` and `npv` deduct the full cash price or loan down payment;
yearly loan payments are already deducted from cash flows. File and calculation
errors propagate to the caller rather than returning a partial report.
The analysis uses the current economics module's configured owned-system rules;
it is not a general historical tax-credit calculator.

Run the offline workflow tests with `python -m pytest tests/test_analysis.py`.
Run analysis from the repository root: the current economics incentive loader
resolves its data file relative to the working directory.

## Project file and module structure

```
solarcheck/
├── main.ipynb                 main program: imports the modules and runs one quote end to end
├── README.md
├── requirements.txt
├── pytest.ini                 lets pytest find the package from the repo root
├── .env.example               copy to .env and add your API keys
├── solarcheck/                package with the modules
│   ├── exceptions.py          custom exceptions
│   ├── solar_site.py          Site class (location, roof tilt and direction)
│   ├── quote.py               Quote and LoanQuote classes
│   ├── tariff.py              Tariff class (utility rate and fixed charges)
│   ├── production.py          PVWatts production estimate
│   ├── cache.py               decorator that caches API responses to disk
│   ├── benchmark.py           Tracking the Sun loader and price per watt benchmark
│   ├── economics.py           payback, cash flow generator, NPV
│   └── analysis.py            QuoteAnalysis (puts it all together) and report output
├── tests/                     pytest test cases
├── data/                      input data files (see data/README.md)
└── cache/                     cached API responses (not committed)
```

## Dependencies, environment and libraries

- Python 3.12 (also works on 3.13 and 3.14)
- Libraries: see `requirements.txt` (pandas, numpy, matplotlib, requests, pytest, python-dotenv, pgeocode)
- Jupyter kernel: (to be filled: kernel name used for main.ipynb)

### Install on Mac

```bash
git clone https://github.com/shauryadata/solarcheck.git
cd solarcheck
python3.12 -m venv .venv     # the course allows Python 3.12, 3.13 or 3.14 only
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then paste your API keys into .env
```

### Install on Windows

```bat
git clone https://github.com/shauryadata/solarcheck.git
cd solarcheck
py -3.12 -m venv .venv       :: the course allows Python 3.12, 3.13 or 3.14 only
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      :: then paste your API keys into .env
```

### API keys

Two free keys are needed. Both arrive by email within a minute.

- NREL / NLR developer key (PVWatts and the OpenEI utility rate database): https://developer.nlr.gov/signup/
- EIA key (electricity price history): https://www.eia.gov/opendata/register.php

## How to run the program

(to be filled: step by step, exactly as the grader will follow it)

## How the requirements are met

### Part 1

| # | Requirement | Where it is in the code |
| --- | --- | --- |
| 1 | Two classes with a relationship | (to be filled) |
| 2 | Two functions | (to be filled) |
| 3 | Two advanced libraries | (to be filled) |
| 4 | Two exception scenarios and two pytest cases | (to be filled) |
| 5 | Data I/O | (to be filled) |
| 6 | Two loops and two if statements | (to be filled) |
| 7 | Two mutable and two immutable types | (to be filled) |
| 8 | `__str__()` and one more operator overload | (to be filled) |
| 9 | Docstrings, headers and comments | (to be filled) |
| 10 | `__name__` | (to be filled) |

### Part 2 (four components)

| Component | Where it is in the code |
| --- | --- |
| List comprehension | (to be filled) |
| Built-in modules (json, datetime) | (to be filled) |
| Generator function | (to be filled) |
| Decorator | (to be filled) |

## Group members

| Name | Email | Stevens ID |
| --- | --- | --- |
| Shauryaditya Singh | ssingh88@stevens.edu | 20041741 |
| Deeraj Rao | drao4@stevens.edu | 20044535 |

## Main contributions of each group member

- Shauryaditya Singh: (to be filled)
- Deeraj Rao: (to be filled)

## Data sources

See `data/README.md`.

## Project Video

[Youtube](https://youtu.be/sL44Xc4ZGC0)
