# SolarCheck: Solar Quote Evaluation and Payback Analysis

AAI 551 (Python) course project, Stevens Institute of Technology, Fall 2026. Group 7: Shauryaditya Singh and Deeraj Rao.

## Project description

### Overview

A solar installer gives a homeowner a quote, for example 8 kW for $42,000. Most homeowners cannot tell if that price is fair, or how long the system takes to pay for itself. The 30% federal tax credit for home solar also ended after December 31, 2025, so older payback calculators give numbers that are too good.

SolarCheck checks one solar quote for a home in New Jersey. The user types four numbers: the ZIP code, the average monthly electricity bill, the system size in kW, and the total price. The program estimates how much electricity the system will make, compares the price per watt with real home systems, and works out the payback under the 2026 rules.

### Functionalities

- Checks that the ZIP code is a real New Jersey ZIP code, and finds its city and coordinates.
- Estimates monthly and yearly production with PVWatts, the solar model from the U.S. national laboratory NLR (formerly NREL). The answer is saved in the `cache` folder, so the API is called only once per home.
- Compares the quote's price per watt with 63,111 real home systems and gives a verdict: low, typical, or high.
- Works out first-year savings, the New Jersey incentive income, simple payback, the net benefit over 25 years, and the NPV. Cash quotes and loan quotes are both supported.
- Sorts several quotes, so the cheapest price per watt comes first.
- Draws two charts (monthly production, and money back over 25 years), prints a plain report, and saves `report.csv`.
- Rejects bad inputs with a clear message and asks again.

### Example result

For the example home (ZIP code 07302, $250 monthly bill, 8 kW, $28,000) the notebook prints:

| Output | Value |
| --- | --- |
| Yearly production | 10,439 kWh, about 86% of what the home uses |
| Price per watt | $3.50, typical (most homes paid $3.18 to $4.85) |
| Payback | 9.0 years |
| Net benefit over 25 years | $64,431 |
| NPV at a 5% discount rate | $22,692 |

The same home with a $42,000 quote gives $5.25 per watt, a verdict of high, and a payback of 13.5 years.

## Project file and module structure

```
solarcheck/
├── main.ipynb                 main program: imports the modules and checks one quote end to end
├── README.md
├── requirements.txt           libraries to install
├── pytest.ini                 lets pytest find the package from the repo root
├── .env.example               template for the optional API key
├── solarcheck/                the package, nine modules
│   ├── exceptions.py          custom exceptions
│   ├── solar_site.py          Site class (ZIP code lookup, roof tilt and direction)
│   ├── quote.py               Quote and LoanQuote classes
│   ├── tariff.py              Tariff class (electricity rate and fixed charge)
│   ├── production.py          PVWatts production estimate
│   ├── cache.py               decorator that saves API answers as JSON files
│   ├── benchmark.py           price per watt check against real home systems
│   ├── economics.py           cash flow generator, payback, and NPV
│   └── analysis.py            QuoteAnalysis class: puts it all together and writes the CSV report
├── tests/                     8 pytest files, 120 test cases
├── data/                      data files and their sources (see data/README.md)
└── cache/                     saved PVWatts answer for the example home
```

How the parts connect when `main.ipynb` runs:

```
ZIP code     -> Site (solar_site.py)                  city, latitude, longitude
Site, size   -> estimate_production (production.py)   calls PVWatts, cache.py saves the answer in cache/
size, price  -> Quote or LoanQuote (quote.py)
Quote        -> price_per_watt (benchmark.py)         reads data/tts_northeast_residential_priced.csv.gz
bill         -> Tariff (tariff.py)                    yearly electricity use
all of these -> QuoteAnalysis (analysis.py)           uses economics.py and data/nj_incentives.json
result       -> charts, plain report, report.csv
```

## Dependencies, environment and libraries

- Python 3.12, 3.13, or 3.14. We wrote the project on Python 3.12.10, and the tests and the notebook also pass on 3.13 and 3.14.
- Git, and VS Code with the Python and Jupyter extensions.
- Internet for the install and for the first run. The first run downloads a ZIP code table of about 3 MB.
- Jupyter kernel: Python 3 (ipykernel), kernel name `python3`, taken from the `.venv` environment that is created in the steps below. In VS Code it is listed as `.venv`.

| Library | What it does in this project |
| --- | --- |
| pandas | reads the two data files and finds the quartiles and the median price |
| numpy | discounts the 25 yearly cash flows for the NPV, and builds the running balance for the chart |
| matplotlib | draws the two charts in the notebook |
| requests | calls the PVWatts API |
| pgeocode | looks up the ZIP code |
| python-dotenv | reads the optional API key from the `.env` file |
| pytest | runs the test cases |
| notebook | Jupyter and the ipykernel kernel |

All of them are installed from `requirements.txt` in Step 4.

## How to run the program

Follow the steps in order. Each step shows the Mac command and the Windows command where they differ.

**Step 1. Install the tools.**

- Python 3.12, 3.13, or 3.14 from https://www.python.org/downloads/. On Windows, tick "Add python.exe to PATH" in the installer.
- Git from https://git-scm.com/downloads.
- VS Code from https://code.visualstudio.com. Open it, click the Extensions icon on the left bar, and install the "Python" extension and the "Jupyter" extension.

**Step 2. Download the project.** Open Terminal on Mac, or Command Prompt on Windows (not PowerShell), and run:

```
git clone https://github.com/shauryadata/solarcheck.git
cd solarcheck
```

**Step 3. Create the virtual environment and turn it on.**

Mac:

```bash
python3 --version
python3 -m venv .venv
source .venv/bin/activate
```

Windows:

```bat
py --version
py -m venv .venv
.venv\Scripts\activate
```

The first line must print 3.12, 3.13, or 3.14. If it prints an older version, use `python3.12 -m venv .venv` on Mac or `py -3.12 -m venv .venv` on Windows. After the last line, the prompt starts with `(.venv)`.

**Step 4. Install the libraries.** This takes one or two minutes.

```
pip install -r requirements.txt
```

**Step 5. Run the tests.**

```
python -m pytest -q
```

The last line should say `120 passed`.

**Step 6. Open the notebook in VS Code.** In VS Code choose File, then Open Folder, and pick the `solarcheck` folder from Step 2. Click `main.ipynb` in the file list on the left.

**Step 7. Pick the kernel.** Click "Select Kernel" at the top right of the notebook, choose "Python Environments", and pick `.venv`.

**Step 8. Run the program.** Click "Run All" at the top of the notebook. A question box opens at the top of the VS Code window four times: ZIP code, monthly bill, system size, and price. Press Enter each time to keep the example home. This run needs no API key, because the PVWatts answer for the example home is saved in the `cache` folder.

**Step 9. Read the results.** The notebook prints the numbers from the "Example result" table above, draws two charts, shows three quotes sorted by price per watt, shows two rejected ZIP codes, and ends with `Saved report.csv`. The file `report.csv` appears in the project folder.

**Step 10. Try your own inputs (optional).** Click "Run All" again and type your own answers.

- A different bill or price works right away. A price of 42000 gives the verdict high.
- A wrong answer is rejected and asked again. Try the ZIP code 10001 (New York), or the bill `abc`.
- A different New Jersey ZIP code or system size needs a free API key, because PVWatts has to be called for the new home. Get the key at https://developer.nlr.gov/signup/ (it arrives by email in about a minute). Then copy the template with `cp .env.example .env` on Mac or `copy .env.example .env` on Windows, open `.env`, paste the key after `NREL_API_KEY=`, and save. Click "Restart", then "Run All". Without the key the notebook stops at section 2 with the message `Could not load PVWatts`.

**Without VS Code.** After Step 5, run `jupyter notebook main.ipynb`. The notebook opens in the browser with the kernel Python 3 (ipykernel). Choose Run, then Run All Cells. The four questions appear below the first code cell of section 1.

**Module demos.** Each module can also be run on its own from the project folder, for example `python -m solarcheck.quote` or `python -m solarcheck.solar_site`.

## How the requirements are met

### Part 1

| # | Requirement | Where it is in the code |
| --- | --- | --- |
| 1 | Two classes with a relationship | `Quote` and `LoanQuote` in `quote.py` (inheritance: `LoanQuote` adds the loan term, the APR, the down payment, and `monthly_payment()`). `QuoteAnalysis` in `analysis.py` holds a `Quote` and a `Tariff` (composition). `Site` in `solar_site.py` and `Tariff` in `tariff.py` are two more classes. The objects are created in `main.ipynb`. |
| 2 | Two functions | `estimate_production()` in `production.py`, `price_per_watt()` in `benchmark.py`, and `cash_flows()`, `payback_years()`, and `net_present_value()` in `economics.py`. |
| 3 | Two advanced libraries | pandas reads the data files and finds the quartiles in `benchmark.py`. NumPy works out the NPV in `economics.py` and the running balance in `main.ipynb`. matplotlib draws the two charts in `main.ipynb`. |
| 4 | Two exception scenarios and two pytest cases | (1) A wrong ZIP code: `Site` raises `InvalidLocationError`, and `main.ipynb` catches it and asks again. (2) Text instead of a number: `ask_number()` in `main.ipynb` catches `ValueError` and asks again. (3) A data file or the PVWatts API cannot be read: `read_column()` in `benchmark.py` and `fetch_pvwatts()` in `production.py` catch the error and raise `DataLoadError`. The `tests` folder has 120 pytest cases in 8 files, for example `test_solar_site.py` and `test_economics.py`. |
| 5 | Data I/O | Reads two compressed CSV files with pandas (`benchmark.py`). Reads `data/nj_incentives.json` (`economics.py`). Reads and writes JSON files in `cache/` (`cache.py`). Calls the PVWatts web API (`production.py`). Writes `report.csv` (`to_csv()` in `analysis.py`). |
| 6 | Two loops and two if statements | `while` loops for the input questions in `main.ipynb`. A `for` loop over the 25 years in `cash_flows()` (`economics.py`). An `if`, `elif`, `else` for the verdict in `price_per_watt()` (`benchmark.py`). `if` checks on the ZIP code, tilt, and direction in `Site.__init__()` (`solar_site.py`). |
| 7 | Two mutable and two immutable types | Mutable: list (the twelve monthly kWh values, the 25 cash flow rows) and dict (the production result, the summary). Immutable: str (ZIP code, verdict), float and int (price, size, rates), and tuple (`Site.coordinates`). |
| 8 | `__str__()` and one more operator overload | `__str__()` in `Site`, `Quote`, `LoanQuote`, and `Tariff`. `__eq__()` and `__lt__()` in `Quote`, so quotes can be compared and sorted by price per watt. |
| 9 | Docstrings, headers and comments | Every module starts with a header docstring (file name, project, group, and purpose). Every class and function has a docstring right below its definition. Comments explain the constants and the less obvious lines. |
| 10 | `__name__` | An `if __name__ == "__main__":` demo at the bottom of `exceptions.py`, `solar_site.py`, `cache.py`, `production.py`, `benchmark.py`, `quote.py`, `tariff.py`, and `economics.py`. The cache decorator also uses `func.__name__` to name the saved file. |

### Part 2 (four components)

| Component | Where it is in the code |
| --- | --- |
| List comprehension | `[round(kwh, 1) for kwh in monthly]` in `production.py`, and `[row["net"] for row in rows]` in `analysis.py`. |
| Built-in modules | `json`, `os`, `csv`, `math`, `datetime`, and `pathlib`. |
| Generator function | `cash_flows()` in `economics.py` yields one year of cash flow at a time. |
| Decorator | `@cache_json` in `cache.py`, used on `fetch_pvwatts()` in `production.py`. |

Two more are also used: `zip()` pairs the month names with the kWh values in `main.ipynb`, and `wrapper()` inside `cache_json()` is a closure that remembers the function it wraps.

### Grading rubric

| Rubric item | How it is met |
| --- | --- |
| Program correctness | `main.ipynb` runs from top to bottom without errors and prints the numbers in the "Example result" table. The 120 tests check the calculations against values worked out by hand. Wrong ZIP codes, text, zero, and negative numbers are rejected with a clear message. |
| Part 1 and Part 2 requirements | See the two tables above. |
| Proper code structure | The main program is `main.ipynb`. The functions and classes are in nine modules in the `solarcheck` package, and each module does one job. |
| Names and formatting | Functions and variables use snake_case, classes use CapWords, and constants use UPPER_CASE. |
| Docstrings, headers and comments | See row 9 of the Part 1 table. |
| Logical program flow | The notebook follows the order of the homeowner's questions: the home and the quote, the production, the price, the payback, and the report. |
| README and completeness | This file, `data/README.md` for the data sources, and all files needed to run the program. |
| Video | See the Project Video section. |

## Data sources

All data is public. Nothing was created synthetically or by AI. The details are in `data/README.md`.

- Lawrence Berkeley National Laboratory, Tracking the Sun public data file, 2026 update. Two filtered subsets are in `data/`: home systems with prices in six nearby states (the price check), and New Jersey home systems (the typical size).
- PVWatts v8 API from NLR (formerly NREL) for the production estimate.
- `data/nj_incentives.json`: the 2026 federal and New Jersey rules, typed in by hand, each with its source.
- U.S. Energy Information Administration: the average New Jersey home electricity rate, 24.61 cents per kWh in August 2026.
- GeoNames ZIP code table, downloaded by the pgeocode library on the first run.

## Group members

| Name | Email | Stevens ID | GitHub username |
| --- | --- | --- | --- |
| Shauryaditya Singh | ssingh88@stevens.edu | 20041741 | shauryadata |
| Deeraj Rao | drao4@stevens.edu | 20044535 | deerajrao (commits) and deeraj-rao (pull request merges) |

## Main contributions of each group member

- Shauryaditya Singh: repository setup and data preparation (the two data subsets, `nj_incentives.json`, and `data/README.md`). The modules `exceptions.py`, `solar_site.py`, `cache.py`, `production.py`, and `benchmark.py` with their tests. The main program `main.ipynb`. This README.
- Deeraj Rao: the modules `quote.py`, `tariff.py`, `economics.py`, and `analysis.py` with their tests (`test_quote.py`, `test_tariff.py`, `test_economics.py`, and `test_analysis.py`). The input checks for quotes and tariffs, and the CSV report.
- Both: the project idea, the proposal, and the project video.

## Project Video

[Youtube](https://youtu.be/sL44Xc4ZGC0)

## Module notes

More detail on the quote, tariff, economics, and analysis modules.

### Quote models

```python
from solarcheck.quote import LoanQuote, Quote

cash = Quote(size_kw=8, total_price=28000)  # financing defaults to "cash"
loan = LoanQuote(size_kw=8, price=28000, term_years=10, apr=0.05, down_payment=5000)
print(cash)
print(loan.monthly_payment())
```

APR is a decimal (`0.05` means 5%). Loan terms are positive whole years.
Size and price must be positive numbers, otherwise a `ValueError` is raised.
Quotes compare equal when size, price, and financing match; loan terms are not
part of equality. Sorting quotes orders them by cost per watt.
The price check against real systems is `price_per_watt(quote)` in `benchmark.py`.

Run the demo with `python -m solarcheck.quote` and its tests with
`python -m pytest tests/test_quote.py`.

### Manual tariffs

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
The rate is typed in by hand. An automatic lookup from OpenEI is not part of this version.

Run `python -m solarcheck.tariff` for the demo and
`python -m pytest tests/test_tariff.py` for offline tests.

### Economics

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

### Quote analysis

`QuoteAnalysis` combines a quote and a tariff with the production and benchmark
values it is given. The site is passed as a text label. In `main.ipynb` these
inputs come from `Site`, `estimate_production()`, and `price_per_watt()`.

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
