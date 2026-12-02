"""Generate Phase 6 customer-retention charts from cleaned project data."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"
BLUE, ORANGE, SKY = "#0072B2", "#D55E00", "#56B4E9"
INK, MUTED = "#263238", "#59666D"


def load_data():
    customers = pd.read_csv(DATA / "customers_clean.csv")
    usage = pd.read_csv(DATA / "usage_clean.csv")
    tickets = pd.read_csv(DATA / "tickets_clean.csv")
    required = {"customer_id", "churned", "plan_type", "province", "city_type"}
    missing = required.difference(customers.columns)
    if missing:
        raise ValueError(f"Customer export is missing required columns: {sorted(missing)}")
    if customers.customer_id.duplicated().any():
        raise ValueError("Customer export must contain one row per customer")
    if (set(usage.customer_id) | set(tickets.customer_id)) - set(customers.customer_id):
        raise ValueError("Usage and ticket IDs must map to the customer export")
    return customers, usage, tickets


def style_axis(ax):
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DCE3E5", linewidth=0.8)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#AAB5B9")
    ax.tick_params(colors=MUTED, labelsize=10)
    ax.xaxis.label.set_color(INK)
    ax.yaxis.label.set_color(INK)


def finish(fig, filename):
    fig.tight_layout()
    fig.savefig(FIGURES / filename, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def rate_by(group, frame):
    return (
        frame.assign(is_churned=frame.churned.eq("Yes"))
        .groupby(group, observed=True)
        .is_churned.agg(rate="mean", customers="size")
        .assign(rate=lambda result: result.rate * 100)
    )


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 10,
        "axes.titlesize": 15, "axes.titleweight": "bold",
        "axes.labelsize": 10, "figure.facecolor": "white",
        "text.color": INK, "axes.labelcolor": INK,
    })
    customers, usage, tickets = load_data()
    customers = customers.copy()
    customers["is_churned"] = customers.churned.eq("Yes")
    churn_rate = customers.is_churned.mean() * 100
    monthly_revenue = usage.groupby("month", sort=True).revenue_zar.sum()
    revenue_change = (monthly_revenue.iloc[-1] / monthly_revenue.iloc[0] - 1) * 100
    province = rate_by("province", customers)
    province = province[province.customers >= 200].sort_values("rate")
    province_counts = customers.loc[customers.is_churned].province.value_counts().sort_values()

    # This intentionally weak view demonstrates how a truncated axis exaggerates change.
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.plot(monthly_revenue.index, monthly_revenue.values / 1_000_000, color=BLUE, marker="o", linewidth=2.5)
    ax.set_ylim(monthly_revenue.min() / 1_000_000 - 0.004, monthly_revenue.max() / 1_000_000 + 0.004)
    ax.set_title(f"Finding: monthly revenue fell {abs(revenue_change):.1f}% from January to June 2026")
    ax.set_xlabel("Usage month (2026)")
    ax.set_ylabel("Revenue (R million per month)")
    ax.text(0.01, 0.96, "Question: How did revenue change over the six-month period?", transform=ax.transAxes, color=MUTED, fontsize=9, va="top")
    ax.text(0.01, 0.03, "Weak view: truncated y-axis magnifies the change", transform=ax.transAxes, color=ORANGE, fontsize=9)
    style_axis(ax)
    finish(fig, "01_revenue_truncated_weak.png")

    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.plot(monthly_revenue.index, monthly_revenue.values / 1_000_000, color=BLUE, marker="o", linewidth=2.5)
    ax.fill_between(monthly_revenue.index, monthly_revenue.values / 1_000_000, color=SKY, alpha=0.2)
    ax.set_ylim(bottom=0)
    ax.set_title(f"Finding: monthly revenue fell {abs(revenue_change):.1f}% from January to June 2026")
    ax.set_xlabel("Usage month (2026)")
    ax.set_ylabel("Revenue (R million per month)")
    ax.text(0.01, 0.94, "Question: How did revenue change over the six-month period?", transform=ax.transAxes, color=MUTED, fontsize=9, va="top")
    style_axis(ax)
    finish(fig, "02_revenue_zero_based_improved.png")

    fig, ax = plt.subplots(figsize=(9, 5.4))
    ax.barh(province_counts.index, province_counts.values, color=SKY)
    ax.set_title("Finding: Gauteng contributes the largest number of churned customers")
    ax.set_xlabel("Churned customers (count)")
    ax.set_ylabel("Province")
    ax.text(0.01, 0.96, "Question: Which provinces contribute the most churners by count?", transform=ax.transAxes, color=MUTED, fontsize=9, va="top")
    ax.text(0.01, 0.03, "Weak view: counts are strongly affected by province population", transform=ax.transAxes, color=ORANGE, fontsize=9)
    style_axis(ax)
    finish(fig, "03_province_churn_count_weak.png")

    fig, ax = plt.subplots(figsize=(9, 5.4))
    bars = ax.barh(province.index, province.rate, color=BLUE)
    for bar, (_, row) in zip(bars, province.iterrows()):
        ax.text(bar.get_width() + 0.25, bar.get_y() + bar.get_height() / 2,
                f"{row.rate:.1f}%  (n={int(row.customers):,})", va="center", fontsize=9, color=INK)
    ax.set_xlim(0, province.rate.max() + 9)
    ax.set_title("Finding: Eastern Cape has the highest churn rate among larger provinces\nQuestion: Which provinces have higher churn propensity?", fontsize=13)
    ax.set_xlabel("Customers churned (%)")
    ax.set_ylabel("Province (minimum 200 customers)")
    style_axis(ax)
    finish(fig, "04_province_churn_rate_improved.png")

    plan = rate_by("plan_type", customers).sort_values("rate")
    fig, ax = plt.subplots(figsize=(8, 4.8))
    bars = ax.bar(plan.index, plan.rate, color=[SKY if name != "Prepaid" else ORANGE for name in plan.index])
    for bar, (_, row) in zip(bars, plan.iterrows()):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                f"{row.rate:.1f}%\nn={int(row.customers):,}", ha="center", fontsize=9)
    ax.set_ylim(0, plan.rate.max() + 7)
    ax.set_title("Finding: prepaid and hybrid customers churn about twice as often as postpaid")
    ax.set_xlabel("Plan type")
    ax.set_ylabel("Customers churned (%)")
    ax.text(0.01, 0.96, "Question: Does churn rate differ by plan?", transform=ax.transAxes, color=MUTED, fontsize=9, va="top")
    style_axis(ax)
    finish(fig, "05_churn_rate_by_plan.png")

    rated = tickets.dropna(subset=["satisfaction_score"]).merge(
        customers[["customer_id", "churned"]], on="customer_id", validate="many_to_one"
    )
    satisfaction = rated.groupby("churned").satisfaction_score.mean()
    fig, ax = plt.subplots(figsize=(8, 4.8))
    groups = [rated.loc[rated.churned.eq(label), "satisfaction_score"] for label in ["No", "Yes"]]
    box = ax.boxplot(groups, tick_labels=["Retained", "Churned"], patch_artist=True, showmeans=True)
    for patch, color in zip(box["boxes"], [BLUE, ORANGE]):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
    ax.set_title(f"Finding: churned customers rated support {satisfaction['Yes']:.2f}/5 vs {satisfaction['No']:.2f}/5")
    ax.set_xlabel("Customer outcome")
    ax.set_ylabel("Ticket satisfaction (points, 1-5)")
    ax.set_ylim(0.5, 5.5)
    ax.text(0.01, 0.96, "Question: How do rated support experiences differ by outcome?", transform=ax.transAxes, color=MUTED, fontsize=9, va="top")
    style_axis(ax)
    finish(fig, "06_satisfaction_by_churn_boxplot.png")

    resolution = pd.to_numeric(tickets.resolution_hours, errors="coerce").dropna()
    median_resolution = resolution.median()
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.hist(resolution, bins=24, color=BLUE, edgecolor="white")
    ax.axvline(median_resolution, color=ORANGE, linestyle="--", linewidth=2, label=f"Median {median_resolution:.1f} h")
    ax.set_title(f"Finding: ticket resolution is right-skewed (median {median_resolution:.1f} hours)")
    ax.set_xlabel("Resolution time (hours; resolved tickets)")
    ax.set_ylabel("Tickets (count)")
    ax.legend(frameon=False)
    ax.text(0.01, 0.96, "Question: How long do resolved tickets take to close?", transform=ax.transAxes, color=MUTED, fontsize=9, va="top")
    style_axis(ax)
    finish(fig, "07_ticket_resolution_histogram.png")

    customer_usage = usage.groupby("customer_id", as_index=False).agg(
        mean_data_gb=("data_gb", "mean"), mean_revenue_zar=("revenue_zar", "mean")
    )
    scatter = customer_usage.merge(customers[["customer_id", "churned"]], on="customer_id", validate="one_to_one")
    revenue_outcome = scatter.groupby("churned").mean_revenue_zar.mean()
    fig, ax = plt.subplots(figsize=(8, 5.2))
    for label, color, name in [("No", BLUE, "Retained"), ("Yes", ORANGE, "Churned")]:
        points = scatter[scatter.churned.eq(label)]
        ax.scatter(points.mean_data_gb, points.mean_revenue_zar, s=15, alpha=0.35, color=color, label=name, edgecolors="none")
    ax.set_title(f"Finding: churned customers generated R{revenue_outcome['Yes']:.0f}/month vs R{revenue_outcome['No']:.0f}/month")
    ax.set_xlabel("Mean monthly data usage (GB per customer)")
    ax.set_ylabel("Mean monthly revenue (ZAR per customer)")
    ax.legend(frameon=False)
    ax.text(0.01, 0.96, "Question: How are data usage and revenue distributed by outcome?", transform=ax.transAxes, color=MUTED, fontsize=9, va="top")
    style_axis(ax)
    finish(fig, "08_usage_revenue_churn_scatter.png")

    heatmap = customers.pivot_table(index="city_type", columns="plan_type", values="is_churned", aggfunc="mean") * 100
    heatmap_n = customers.pivot_table(index="city_type", columns="plan_type", values="customer_id", aggfunc="count")
    heatmap = heatmap.where(heatmap_n >= 50)
    fig, ax = plt.subplots(figsize=(8, 4.8))
    image = ax.imshow(heatmap, cmap="YlGnBu", vmin=0, vmax=max(churn_rate, 30), aspect="auto")
    ax.set_xticks(range(len(heatmap.columns)), heatmap.columns)
    ax.set_yticks(range(len(heatmap.index)), heatmap.index)
    for row_index, city in enumerate(heatmap.index):
        for col_index, plan_name in enumerate(heatmap.columns):
            rate, count = heatmap.loc[city, plan_name], heatmap_n.loc[city, plan_name]
            if pd.notna(rate):
                ax.text(col_index, row_index, f"{rate:.1f}%\nn={int(count)}", ha="center", va="center", fontsize=9,
                        color="white" if rate > 19 else INK)
    colorbar = fig.colorbar(image, ax=ax, pad=0.03)
    colorbar.set_label("Customers churned (%)")
    ax.set_title("Finding: churn rates vary by both plan and settlement type")
    ax.set_xlabel("Plan type")
    ax.set_ylabel("Settlement type")
    ax.text(0.01, -0.18, "Question: Where do plan and settlement patterns intersect? Cells with n < 50 are omitted.", transform=ax.transAxes, color=MUTED, fontsize=8)
    finish(fig, "09_plan_city_churn_heatmap.png")

    valid_usage = usage.dropna(subset=["data_gb"]).copy()
    valid_usage["month_number"] = valid_usage.month.str[:4].astype(int) * 12 + valid_usage.month.str[5:7].astype(int)
    streak_flags = {}
    for customer_id, readings in valid_usage.sort_values("month_number").groupby("customer_id"):
        month_numbers = readings.month_number.tolist()
        data_readings = readings.data_gb.tolist()
        streak_flags[customer_id] = any(
            month_numbers[index + 3] - month_numbers[index] == 3
            and all(data_readings[offset] > data_readings[offset + 1] for offset in range(index, index + 3))
            for index in range(len(readings) - 3)
        )
    streak = customers[["customer_id", "churned"]].copy()
    streak["three_consecutive_drops"] = streak.customer_id.map(streak_flags).fillna(False).astype(bool)
    streak_rates = streak.groupby("three_consecutive_drops").churned.apply(lambda values: values.eq("Yes").mean() * 100)
    streak_counts = streak.three_consecutive_drops.value_counts()
    flags = [False, True]
    labels = ["No 3-drop streak", "3 consecutive drops"]
    fig, ax = plt.subplots(figsize=(8, 4.8))
    bars = ax.bar(labels, [streak_rates.loc[value] for value in flags], color=[SKY, ORANGE])
    for bar, flag in zip(bars, flags):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                f"{streak_rates.loc[flag]:.1f}%\nn={int(streak_counts[flag]):,}", ha="center", fontsize=9)
    ax.set_ylim(0, max(streak_rates) + 10)
    ax.set_title("Finding: three consecutive data-usage drops mark a high-churn group")
    ax.set_xlabel("Usage trend (Jan-Jun 2026)")
    ax.set_ylabel("Customers churned (%)")
    ax.text(0.01, 0.96, "Question: Is a sustained usage decline associated with churn?", transform=ax.transAxes, color=MUTED, fontsize=9, va="top")
    style_axis(ax)
    finish(fig, "10_three_month_usage_decline.png")

    ticket_customers = tickets[["customer_id", "category"]].drop_duplicates().merge(
        customers[["customer_id", "churned"]], on="customer_id", validate="many_to_one"
    )
    category = rate_by("category", ticket_customers)
    category = category[category.customers >= 50].sort_values("rate")
    fig, ax = plt.subplots(figsize=(9, 5.2))
    bars = ax.barh(category.index, category.rate, color=[ORANGE if value == category.rate.max() else BLUE for value in category.rate])
    for bar, (_, row) in zip(bars, category.iterrows()):
        ax.text(bar.get_width() + 0.4, bar.get_y() + bar.get_height() / 2,
                f"{row.rate:.1f}% (n={int(row.customers):,})", va="center", fontsize=8)
    ax.set_xlim(0, category.rate.max() + 12)
    ax.set_title("Finding: churn is elevated across several ticket categories")
    ax.set_xlabel("Customers churned (%)")
    ax.set_ylabel("Ticket category (customers with category tickets)")
    ax.text(0.01, 0.96, "Question: Does churn rate differ across ticket categories?", transform=ax.transAxes, color=MUTED, fontsize=9, va="top")
    ax.text(0.01, 0.03, f"Overall customer churn: {churn_rate:.1f}%", transform=ax.transAxes, color=MUTED, fontsize=9)
    style_axis(ax)
    finish(fig, "11_churn_rate_by_ticket_category.png")

    arpu = usage.revenue_zar.sum() / customers.customer_id.nunique() / usage.month.nunique()
    print(f"Generated {len(list(FIGURES.glob('*.png')))} figures in {FIGURES}")
    print(f"Customers={len(customers):,}; churn={churn_rate:.1f}%; ARPU=R{arpu:.2f}/month; rated CSAT={rated.satisfaction_score.mean():.2f}/5")
    print(f"Three-drop streak: {int(streak.three_consecutive_drops.sum()):,} customers; churn={streak_rates.loc[True]:.1f}% vs {streak_rates.loc[False]:.1f}% without")


if __name__ == "__main__":
    main()
