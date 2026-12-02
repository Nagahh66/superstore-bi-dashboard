"""Clean the raw Superstore CSV and write data/superstore_clean.csv."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
raw = pd.read_csv(ROOT / "data" / "superstore_raw.csv", encoding="latin1")
df = raw.copy()
df.columns = [c.strip().lower().replace("-", "_").replace(" ", "_") for c in df.columns]
df = df.drop(columns=["row_id"]).drop_duplicates()
for col in df.columns:
    if pd.api.types.is_string_dtype(df[col]):
        df[col] = df[col].str.strip()
for col in ["order_date", "ship_date"]:
    df[col] = pd.to_datetime(df[col], format="%m/%d/%Y")
df["postal_code"] = df["postal_code"].astype(str).str.zfill(5)
df["ship_days"] = (df["ship_date"] - df["order_date"]).dt.days
df["order_year"] = df["order_date"].dt.year
df["order_month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
df = df.dropna().sort_values("order_date").reset_index(drop=True)
df.to_csv(ROOT / "data" / "superstore_clean.csv", index=False)
print(f"raw rows: {len(raw):,} | clean rows: {len(df):,} | columns: {len(df.columns)}")
