"""Pure-pandas helpers: data loading, filtering, KPIs and automated insights."""
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).resolve().parent / "data" / "superstore_clean.csv"


def load_data(path: Path = DATA_PATH) -> pd.DataFrame:
    return pd.read_csv(path, parse_dates=["order_date", "ship_date", "order_month"])


def apply_filters(df, years, regions, categories, segments):
    mask = (
        df["order_year"].between(years[0], years[1])
        & df["region"].isin(regions)
        & df["category"].isin(categories)
        & df["segment"].isin(segments)
    )
    return df[mask]


def kpis(df) -> dict:
    sales, profit = df["sales"].sum(), df["profit"].sum()
    return {
        "sales": sales,
        "profit": profit,
        "orders": df["order_id"].nunique(),
        "margin": profit / sales * 100 if sales else 0.0,
        "discount": df["discount"].mean() * 100 if len(df) else 0.0,
    }


def previous_period(base, years, y_min):
    """Rows of the equal-length period just before `years`, or None if not in the data."""
    n = years[1] - years[0] + 1
    p0, p1 = years[0] - n, years[0] - 1
    if p0 < y_min:
        return None
    prev = base[base["order_year"].between(p0, p1)]
    return None if prev.empty else prev


def money(v, md=False):
    s = f"{'-' if v < 0 else ''}${abs(v):,.0f}"
    return s.replace("$", "\\$") if md else s  # escape $ so Markdown does not treat it as LaTeX


def insights(df) -> list:
    if df.empty:
        return []
    out = []
    reg = df.groupby("region")["sales"].sum().sort_values(ascending=False)
    out.append(f"**{reg.index[0]}** is the top region with {money(reg.iloc[0], True)} in sales "
               f"({reg.iloc[0] / reg.sum():.0%} of the total).")
    sub = df.groupby("sub_category")["profit"].sum().sort_values()
    out.append(f"**{sub.index[-1]}** earns the most profit ({money(sub.iloc[-1], True)}), while "
               f"**{sub.index[0]}** earns the least ({money(sub.iloc[0], True)}).")
    hi = df[df["discount"] > 0.2]
    if len(hi):
        out.append(f"Lines discounted above 20% made {money(hi['profit'].sum(), True)} in profit across "
                   f"{len(hi):,} lines, while all other lines made {money(df['profit'].sum() - hi['profit'].sum(), True)}.")
    mon = df.groupby("order_month")["sales"].sum()
    out.append(f"Sales peaked in **{mon.idxmax():%B %Y}** at {money(mon.max(), True)}.")
    return out
