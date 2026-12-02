"""Superstore Executive BI Dashboard (Streamlit + Plotly)."""
import plotly.express as px
import streamlit as st

import utils as u

st.set_page_config(page_title="Superstore Executive BI Dashboard", page_icon="📊", layout="wide")
px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = ["#8E7CE8", "#F2C14E", "#62BDF0", "#4FC3B0"]


@st.cache_data
def get_data():
    return u.load_data()


df = get_data()
y_min, y_max = int(df["order_year"].min()), int(df["order_year"].max())

# ---- Sidebar filters -------------------------------------------------------
st.sidebar.header("Filters")
years = st.sidebar.slider("Order year", y_min, y_max, (max(y_min, y_max - 1), y_max))
regions = st.sidebar.multiselect("Region", sorted(df["region"].unique()), default=sorted(df["region"].unique()))
categories = st.sidebar.multiselect("Category", sorted(df["category"].unique()), default=sorted(df["category"].unique()))
segments = st.sidebar.multiselect("Segment", sorted(df["segment"].unique()), default=sorted(df["segment"].unique()))
target = st.sidebar.number_input("Profit margin target (%)", 0.0, 50.0, 12.0, 0.5)

st.title("📊 Superstore Executive BI Dashboard")
st.caption(f"Orders from {years[0]} to {years[1]}. Use the sidebar to slice the data.")

base = u.apply_filters(df, (y_min, y_max), regions, categories, segments)
f = base[base["order_year"].between(*years)]
if f.empty:  # empty-state handling
    st.warning("No data matches the current filters. Select at least one value in every filter, "
               "or widen the year range.")
    st.stop()

# ---- KPI cards -------------------------------------------------------------
cur = u.kpis(f)
prev = u.previous_period(base, years, y_min)
old = u.kpis(prev) if prev is not None else None


def pct(k):
    return f"{(cur[k] / old[k] - 1) * 100:+.1f}% vs prev. period" if old and old[k] else None


c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total sales", u.money(cur["sales"]), pct("sales"))
c2.metric("Total profit", u.money(cur["profit"]), pct("profit"))
c3.metric("Profit margin", f"{cur['margin']:.1f}%", f"{cur['margin'] - target:+.1f} pp vs target")
c4.metric("Orders", f"{cur['orders']:,}", pct("orders"))
c5.metric("Avg discount", f"{cur['discount']:.1f}%",
          f"{cur['discount'] - old['discount']:+.1f} pp vs prev. period" if old else None,
          delta_color="inverse")
if old is None:
    st.caption("Period-over-period deltas appear when an earlier period of the same length exists in the data.")

# ---- Insights --------------------------------------------------------------
st.info("**Automated insights**\n\n" + "\n".join(f"- {t}" for t in u.insights(f)))

# ---- Visual 1: Trend -------------------------------------------------------
monthly = f.groupby("order_month", as_index=False)[["sales", "profit"]].sum()
fig = px.line(monthly, x="order_month", y=["sales", "profit"], markers=True,
              labels={"order_month": "Month", "value": "USD", "variable": ""}, title="Monthly sales and profit trend")
fig.update_layout(hovermode="x unified", legend_orientation="h", legend_y=1.12)
st.plotly_chart(fig)

# ---- Visual 2 + 3: Comparison and Relationship -----------------------------
left, right = st.columns(2)
with left:
    dim = st.selectbox("Compare by", ["sub_category", "category", "region", "segment", "state"])
    metric = st.radio("Metric", ["sales", "profit", "quantity"], horizontal=True)
    g = f.groupby(dim, as_index=False)[metric].sum().sort_values(metric).tail(15)
    fig = px.bar(g, x=metric, y=dim, orientation="h", color=metric,
                 color_continuous_scale=["#E3E0FA", "#8E7CE8"], title=f"{metric.title()} by {dim.replace('_', ' ')}")
    fig.update_layout(coloraxis_showscale=False)
    st.plotly_chart(fig)
agg = f.groupby(["category", "sub_category"], as_index=False).agg(
    sales=("sales", "sum"), profit=("profit", "sum"), avg_discount=("discount", "mean"))
agg["margin"] = agg["profit"] / agg["sales"] * 100
agg["avg_discount"] *= 100
with right:
    fig = px.scatter(agg, x="avg_discount", y="margin", size="sales", color="category", hover_name="sub_category",
                     labels={"avg_discount": "Average discount (%)", "margin": "Profit margin (%)"},
                     title="Relationship: discount vs profit margin")
    fig.add_hline(y=0, line_dash="dot", line_color="#D2504A")
    st.plotly_chart(fig)

# ---- Visual 4: Drilldown ---------------------------------------------------
fig = px.treemap(agg, path=[px.Constant("All"), "category", "sub_category"], values="sales", color="margin",
                 color_continuous_scale="RdYlGn", color_continuous_midpoint=0,
                 labels={"margin": "Margin (%)"}, title="Drilldown: click a category to explore its product types")
st.plotly_chart(fig)

# ---- Download + data -------------------------------------------------------
st.download_button("⬇️ Download filtered data (CSV)", f.to_csv(index=False).encode("utf-8"),
                   "superstore_filtered.csv", "text/csv")
with st.expander("Preview filtered data"):
    st.dataframe(f.head(500))
