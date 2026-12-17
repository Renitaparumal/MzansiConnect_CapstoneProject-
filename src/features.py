"""Leakage-free feature-building helpers for MzansiConnect.

The functions aggregate only customer, usage, and support information that can
be known at the prediction reference date. Callers must pass only observations
up to that date.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def _first_existing(columns: pd.Index, candidates: tuple[str, ...]) -> str | None:
    lookup = {str(c).lower(): c for c in columns}
    for candidate in candidates:
        if candidate in lookup:
            return lookup[candidate]
    return None


def _numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def build_usage_features(usage: pd.DataFrame) -> pd.DataFrame:
    """Aggregate prediction-time monthly usage into customer-level features."""
    if usage.empty:
        raise ValueError("usage table is empty")

    customer_col = _first_existing(usage.columns, ("customer_id",))
    if customer_col is None:
        raise ValueError("usage table requires customer_id")

    data_col = _first_existing(usage.columns, ("data_gb", "monthly_data_gb"))
    voice_col = _first_existing(usage.columns, ("voice_minutes", "voice"))
    sms_col = _first_existing(usage.columns, ("sms_count", "sms"))
    revenue_col = _first_existing(usage.columns, ("revenue", "monthly_revenue", "monthly_charge"))
    month_col = _first_existing(usage.columns, ("month", "month_number", "period"))

    work = usage.copy()
    work["_customer"] = work[customer_col].astype(str)
    if month_col is not None:
        work["_month"] = pd.to_numeric(work[month_col], errors="coerce")
        work = work.sort_values(["_customer", "_month"])

    def slope(values: pd.Series) -> float:
        values = pd.to_numeric(values, errors="coerce").dropna()
        if len(values) < 2:
            return np.nan
        x = np.arange(len(values), dtype=float)
        if np.all(values.to_numpy() == values.iloc[0]):
            return 0.0
        return float(np.polyfit(x, values.to_numpy(), 1)[0])

    def percentage_drop(values: pd.Series) -> float:
        values = pd.to_numeric(values, errors="coerce").dropna()
        if len(values) < 2:
            return np.nan
        last_n = values.tail(min(3, len(values)))
        start = float(last_n.iloc[0])
        if start == 0:
            return np.nan
        return float((float(last_n.iloc[-1]) - start) / abs(start))

    columns = {name: (col if col is not None else None)
               for name, col in (("data", data_col), ("voice", voice_col),
                                 ("sms", sms_col), ("revenue", revenue_col))}
    for name, col in columns.items():
        if col is not None:
            work[f"_{name}"] = _numeric(work[col])

    def agg_one(values: pd.Series) -> float:
        values = pd.to_numeric(values, errors="coerce").dropna()
        return float(values.mean()) if len(values) else np.nan

    rows: list[dict] = []
    for customer, group in work.groupby("_customer", sort=False):
        row: dict = {"customer_id": customer}
        for name in ("data", "voice", "sms", "revenue"):
            col = f"_{name}"
            if col in group:
                vals = pd.to_numeric(group[col], errors="coerce")
                row[f"avg_{name}"] = agg_one(vals)
                row[f"max_{name}"] = float(vals.max()) if vals.notna().any() else np.nan
                row[f"min_{name}"] = float(vals.min()) if vals.notna().any() else np.nan
                row[f"{name}_cv"] = (
                    float(vals.std(ddof=0) / vals.mean()) if vals.notna().any()
                    and vals.mean() not in (0, np.nan) else np.nan
                )
            else:
                row[f"avg_{name}"] = np.nan
                row[f"max_{name}"] = np.nan
                row[f"min_{name}"] = np.nan
                row[f"{name}_cv"] = np.nan

        data = pd.to_numeric(group["_data"], errors="coerce") if "_data" in group else pd.Series(dtype=float)
        revenue = pd.to_numeric(group["_revenue"], errors="coerce") if "_revenue" in group else pd.Series(dtype=float)
        row["data_change_first_last"] = (
            float(data.dropna().iloc[-1] - data.dropna().iloc[0])
            if data.dropna().size >= 2 else np.nan
        )
        row["data_pct_drop_last3"] = percentage_drop(data)
        row["data_slope"] = slope(data)
        row["revenue_volatility"] = (
            float(revenue.std(ddof=0)) if revenue.dropna().size else np.nan
        )
        row["low_revenue_months"] = int((revenue < revenue.quantile(0.25)).sum()) if revenue.notna().any() else 0
        data_mean = row["avg_data"]
        voice_mean = row["avg_voice"]
        row["data_to_voice_ratio"] = (
            data_mean / voice_mean if pd.notna(data_mean) and pd.notna(voice_mean)
            and voice_mean != 0 else np.nan
        )
        row["revenue_per_gb"] = (
            row["avg_revenue"] / data_mean if pd.notna(row["avg_revenue"])
            and pd.notna(data_mean) and data_mean != 0 else np.nan
        )
        revenue_clean = pd.to_numeric(revenue, errors="coerce").dropna()
        row["recent_revenue_ratio"] = (
            float(revenue_clean.iloc[-1] / revenue_clean.mean())
            if revenue_clean.size and revenue_clean.mean() not in (0, np.nan)
            else np.nan
        )
        rows.append(row)

    result = pd.DataFrame(rows)
    # Own feature: recent disengagement flag based on usage slope.
    result["recent_usage_decline"] = (result["data_slope"] < 0).astype(int)
    return result


def build_ticket_features(tickets: pd.DataFrame) -> pd.DataFrame:
    """Aggregate support-ticket behaviour to one row per customer."""
    if tickets is None or tickets.empty:
        return pd.DataFrame(columns=["customer_id"])

    customer_col = _first_existing(tickets.columns, ("customer_id",))
    if customer_col is None:
        raise ValueError("tickets table requires customer_id")

    work = tickets.copy()
    work["_customer"] = work[customer_col].astype(str)
    status_col = _first_existing(work.columns, ("status",))
    resolution_col = _first_existing(work.columns, ("resolution_time_hours", "resolution_hours"))
    satisfaction_col = _first_existing(work.columns, ("satisfaction", "csat"))
    category_col = _first_existing(work.columns, ("category", "ticket_category"))

    rows = []
    for customer, group in work.groupby("_customer", sort=False):
        row: dict = {"customer_id": customer, "ticket_count": len(group)}
        if status_col:
            statuses = group[status_col].astype("string").str.lower()
            unresolved = statuses.isin(["open", "pending", "unresolved", "escalated"]).sum()
            row["unresolved_ticket_share"] = unresolved / len(group)
        else:
            row["unresolved_ticket_share"] = np.nan
        if resolution_col:
            resolution = _numeric(group[resolution_col])
            row["avg_resolution_time"] = resolution.mean()
            row["max_resolution_time"] = resolution.max()
        else:
            row["avg_resolution_time"] = np.nan
            row["max_resolution_time"] = np.nan
        if satisfaction_col:
            row["avg_satisfaction"] = _numeric(group[satisfaction_col]).mean()
        else:
            row["avg_satisfaction"] = np.nan
        if category_col:
            cats = group[category_col].astype("string").str.lower()
            row["billing_ticket_share"] = cats.str.contains("bill", na=False).mean()
        else:
            row["billing_ticket_share"] = np.nan
        rows.append(row)
    return pd.DataFrame(rows)


def build_feature_table(
    customers: pd.DataFrame,
    usage: pd.DataFrame,
    tickets: pd.DataFrame | None = None,
    reference_date: str = "2026-06-30",
) -> pd.DataFrame:
    """Join customer/profile, usage, and support features for modelling."""
    customer_col = _first_existing(customers.columns, ("customer_id",))
    if customer_col is None:
        raise ValueError("customers table requires customer_id")

    result = customers.copy()
    result["_customer"] = result[customer_col].astype(str)

    tenure_col = _first_existing(result.columns, ("tenure_months",))
    signup_col = _first_existing(result.columns, ("signup_year",))
    if tenure_col is None:
        signup = _numeric(result[signup_col]) if signup_col else pd.Series(np.nan, index=result.index)
        reference_year = pd.Timestamp(reference_date).year
        result["tenure_months"] = (reference_year - signup) * 12
    if signup_col is not None:
        result["signup_year"] = _numeric(result[signup_col])
    else:
        result["signup_year"] = np.nan
    result["new_customer"] = (pd.to_numeric(result["tenure_months"], errors="coerce") < 6).astype(int)

    contract_col = _first_existing(result.columns, ("contract", "contract_type"))
    if contract_col:
        result["no_contract"] = (~result[contract_col].astype("string").str.lower()
                                  .isin(["12 month", "24 month", "one year", "two year", "contract"])).astype(int)

    rural_col = _first_existing(result.columns, ("rural", "is_rural"))
    if rural_col:
        result["rural_flag"] = result[rural_col].astype("string").str.lower().isin(
            ["1", "true", "yes", "y", "rural"]
        ).astype(int)

    usage_features = build_usage_features(usage)
    result["_customer"] = result["_customer"].str.strip()
    usage_features["_customer"] = usage_features["customer_id"].astype(str).str.strip()
    result = result.merge(usage_features, left_on="_customer", right_on="_customer", how="left")

    if tickets is not None:
        ticket_features = build_ticket_features(tickets)
        ticket_features["_customer"] = ticket_features["customer_id"].astype(str).str.strip()
        result = result.merge(ticket_features, left_on="_customer", right_on="_customer", how="left",
                              suffixes=("", "_tickets"))

    # Profile interaction features.
    if "no_contract" in result and "rural_flag" in result:
        result["no_contract_rural"] = result["no_contract"] * result["rural_flag"]
    if "no_contract" in result and "recent_usage_decline" in result:
        result["no_contract_recent_decline"] = result["no_contract"] * result["recent_usage_decline"]
    if "ticket_count" in result and "avg_satisfaction" in result:
        result["many_tickets_low_satisfaction"] = (
            (result["ticket_count"] >= result["ticket_count"].median())
            & (result["avg_satisfaction"] < result["avg_satisfaction"].median())
        ).astype(int)

    # Own feature: lifecycle pressure combining tenure and disengagement.
    if "tenure_months" in result and "recent_usage_decline" in result:
        result["short_tenure_decline"] = (
            (pd.to_numeric(result["tenure_months"], errors="coerce") < 12)
            * pd.to_numeric(result["recent_usage_decline"], errors="coerce").fillna(0)
        ).astype(int)

    # Own feature: support burden relative to tenure.
    if "ticket_count" in result and "tenure_months" in result:
        result["tickets_per_tenure_month"] = (
            pd.to_numeric(result["ticket_count"], errors="coerce").fillna(0)
            / pd.to_numeric(result["tenure_months"], errors="coerce").clip(lower=1)
        )
    if "recent_revenue_ratio" in result:
        result["recent_low_revenue"] = (
            pd.to_numeric(result["recent_revenue_ratio"], errors="coerce") < 0.85
        ).astype(int)

    result = result.drop(columns=[c for c in ("_customer",) if c in result])
    return result
