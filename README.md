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
The demo uses a fixed electricity rate while the tariff module is pending.

## Project file and module structure

```
solarcheck/
├── main.ipynb                 main program: imports the modules and runs one quote end to end
├── README.md
├── requirements.txt
├── .env.example               copy to .env and add your API keys
├── solarcheck/                package with the modules
│   ├── exceptions.py          custom exceptions
│   ├── site.py                Site class (location, roof tilt and direction)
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
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then paste your API keys into .env
```

### Install on Windows

```bat
git clone https://github.com/shauryadata/solarcheck.git
cd solarcheck
python -m venv .venv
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

(YouTube unlisted link to be added)
