# Superstore Executive BI Dashboard

An interactive business-intelligence app built with **Streamlit** and **Plotly** on the Superstore retail dataset.

**Live app:** [https://superstore-bi-dashboard-qbyzzxp5n6maswi5epupnz.streamlit.app/](https://superstore-bi-dashboard-qbyzzxp5n6maswi5epupnz.streamlit.app/)

## Features
- **4 sidebar filters** (year range, region, category, segment) plus a margin target input, with empty-state handling
- **5 KPI cards** with period-over-period deltas and a target comparison
- **4 interactive Plotly visuals**: trend, comparison (choose dimension and metric), relationship (discount vs margin), drilldown treemap
- **Automated insights** callout that updates with every filter
- **Filtered CSV download**

## Project structure
```
app.py                 Streamlit app
utils.py               loading, filtering, KPI and insight helpers
scripts/clean_data.py  raw to clean dataset
data/                  superstore_raw.csv, superstore_clean.csv
.streamlit/config.toml custom theme
```

## Run locally
```bash
python -m venv .venv
```

On Windows PowerShell:
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On macOS/Linux:
```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

## Data cleaning
`python scripts/clean_data.py` standardizes column names, drops duplicates and the row id, trims text, parses dates, pads postal codes and adds `ship_days`, `order_year` and `order_month`.

## Deploy on Streamlit Community Cloud
1. Push this repo to GitHub.
2. Go to share.streamlit.io, click **New app**, pick the repo, branch `main` and file `app.py`.
3. Click **Deploy** and paste the URL at the top of this README.

## Commit convention
[Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `docs:`, `style:`, `chore:`).
