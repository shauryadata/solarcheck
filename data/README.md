# Data sources

All files here are public and have no IP restrictions. Nothing was generated synthetically.

## tts_nj_residential.csv.gz

Residential solar systems installed in New Jersey from January 2023 onward, taken from the LBNL public data file ("U.S. Distributed Solar and Storage Data", formerly "Tracking the Sun", 2026 update, file dated July 28, 2026). 57,241 rows, 28 columns.

Important: the New Jersey rows in the LBNL file come from the NJ Board of Public Utilities and do not include installed prices (`total_installed_price` is -1 for every NJ row). This file is still useful for system sizes, ZIP codes, utility territories (PSE&G, JCP&L, AC Electric) and installation dates in New Jersey.

## tts_northeast_residential_priced.csv.gz

Residential systems with a reported price in NY, CT, MA, DE, RI and NH, installed from January 2023 onward, from the same LBNL file. 64,916 rows, 29 columns. The extra column `price_per_watt_usd` is `total_installed_price / (PV_system_size_DC * 1000)`.

This is the price benchmark. Because New Jersey prices are missing from the LBNL file, the benchmark uses the neighbouring states, and `nj_incentives.json` keeps the published New Jersey figures (EnergySage, SolarReviews, NREL ATB) for comparison.

Medians from this file (USD per watt, 2025 installs): NY 3.87, CT 3.77, RI 3.75, MA 3.30, DE 2.85.

Cleaning note: a few rows have impossible prices (for example $2,417 per watt). Filter to roughly 1 to 10 USD per watt before computing statistics. Missing values are coded as -1 throughout the LBNL file.

How the two subsets were made: the 2.4 GB CSV inside `LBNL_distributed_solar_dataset_public.zip` was streamed once and filtered by `state`, `customer_segment` starting with `RES`, and `installation_date` >= 2023-01-01. Only the columns the project needs were kept.

- Download page: https://emp.lbl.gov/tracking-the-sun (public data file link: https://bit.ly/trackingthesun2026)
- User guide: https://eta-publications.lbl.gov/sites/default/files/2026-08/lbnl_publicdatafile_userguide_8.07.26.pdf
- Citation: Barbose, G., Darghouth, N., et al. (2026). U.S. Distributed Solar and Storage Data: 2026 Update. Lawrence Berkeley National Laboratory.

## nj_incentives.json

Hand-written rules and reference numbers for New Jersey, each with the source it was checked against: the end of the federal 25D credit for owned systems, the NJ ADI incentive rates and the July 27, 2026 cutoff, net metering status, the NJ sales tax exemption, installed cost references, degradation and O&M assumptions, and the eGRID CO2 factor for the RFCE region.

## Live API (not stored here)

- PVWatts v8 (NLR, formerly NREL): monthly and yearly production for a location and system size. https://developer.nlr.gov/docs/solar/pvwatts/v8/

Each PVWatts answer is saved as a JSON file under `cache/`. The saved answer for the example home (Jersey City 07302, 8 kW) is committed, so `main.ipynb` runs without an API key.

## Other numbers and tables

- Electricity rate: the New Jersey average residential price, 24.61 cents per kWh in August 2026, from the U.S. Energy Information Administration. It is typed into `main.ipynb`. https://www.eia.gov/electricity/data/browser/
- ZIP codes: the pgeocode library downloads the GeoNames U.S. postal code table on the first run (CC BY 4.0). https://download.geonames.org/export/zip/
