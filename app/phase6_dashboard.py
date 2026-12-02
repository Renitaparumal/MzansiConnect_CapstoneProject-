"""One-page Streamlit dashboard for Phase 6 retention reporting."""

from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"

st.set_page_config(page_title="MzansiConnect | Retention", page_icon="M", layout="wide")
st.markdown(
    """
    <style>
    .stApp { background: #f5f7f6; color: #263238; }
    [data-testid="stMetric"] { background: #ffffff; padding: 14px 16px; border-left: 3px solid #0072B2; }
    [data-testid="stMetricLabel"] { color: #59666D; }
    h1, h2, h3 { color: #18343d; }
    </style>
    """,
    unsafe_allow_html=True,
)

customers = pd.read_csv(DATA / "customers_clean.csv")
usage = pd.read_csv(DATA / "usage_clean.csv")
tickets = pd.read_csv(DATA / "tickets_clean.csv")
customer_count = customers.customer_id.nunique()
churn_rate = customers.churned.eq("Yes").mean() * 100
month_count = usage.month.nunique()
arpu = usage.revenue_zar.sum() / customer_count / month_count
csat = tickets.satisfaction_score.mean()

st.title("Customer retention | Jan-Jun 2026")
st.caption("Descriptive view of 6,000 synthetic customer records. Churn is recorded through 31 July 2026.")

kpis = st.columns(4)
kpis[0].metric("Customers", f"{customer_count:,}")
kpis[1].metric("Churn rate", f"{churn_rate:.1f}%")
kpis[2].metric("ARPU", f"R{arpu:,.2f} / month")
kpis[3].metric("Average satisfaction", f"{csat:.2f} / 5")

st.subheader("Retention signals")
left, right = st.columns(2, gap="large")
charts = [
    ("02_revenue_zero_based_improved.png", "Monthly revenue declined 2.4%; full zero-based scale."),
    ("04_province_churn_rate_improved.png", "Churn rate by province; groups under 200 customers omitted."),
    ("10_three_month_usage_decline.png", "A three-consecutive-drop usage pattern is associated with higher churn."),
    ("06_satisfaction_by_churn_boxplot.png", "Rated support tickets show lower satisfaction for churned customers."),
]
for index, (filename, caption) in enumerate(charts):
    column = left if index % 2 == 0 else right
    path = FIGURES / filename
    with column:
        if path.exists():
            st.image(str(path), caption=caption, use_container_width=True)
        else:
            st.error(f"Missing chart: {filename}. Run `python reports/generate_phase6.py` first.")

st.caption(
    "Associations are descriptive, not causal. Satisfaction is calculated from rated tickets only; "
    "ARPU is six-month usage revenue divided by unique customers and six months."
)
