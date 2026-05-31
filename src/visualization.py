"""可视化工具 — 使用英文标签避免字体依赖问题"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import numpy as np
import pandas as pd
import os

from .config import OUTPUTS

sns.set_style("whitegrid")
sns.set_palette("Set2")


def save_fig(fig, name: str):
    path = os.path.join(OUTPUTS, name)
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    print(f"[Chart] {path}")
    plt.close(fig)


# ============================================================
# 1. Business Dashboard Charts
# ============================================================

def plot_gmv_trend(daily: pd.DataFrame):
    """Daily GMV trend with 7-day MA"""
    fig, axes = plt.subplots(2, 1, figsize=(16, 8))

    dates = pd.to_datetime(daily["date"])

    ax = axes[0]
    ax.fill_between(dates, daily["gmv"], alpha=0.3, color="#4C72B0")
    ax.plot(dates, daily["gmv"], color="#4C72B0", linewidth=1, label="Daily GMV")
    ax.plot(dates, daily["gmv_ma7"], color="#C44E52", linewidth=2, label="7-day MA")
    ax.set_title("Daily GMV Trend (GBP)", fontsize=14, fontweight="bold")
    ax.set_ylabel("GMV (GBP)")
    ax.legend()
    ax.tick_params(axis="x", rotation=30)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))

    ax = axes[1]
    ax.bar(dates.astype(str), daily["orders"], color="#55A868", alpha=0.7, width=0.8)
    ax.set_title("Daily Order Count", fontsize=14, fontweight="bold")
    ax.set_ylabel("Orders")
    ax.tick_params(axis="x", rotation=30)

    plt.tight_layout()
    save_fig(fig, "01_gmv_trend.png")
    return fig


def plot_monthly_gmv(monthly: pd.DataFrame):
    """Monthly GMV with growth rate"""
    fig, ax = plt.subplots(figsize=(14, 6))

    x = range(len(monthly))
    bars = ax.bar(x, monthly["gmv"].values / 1000, color="#4C72B0", alpha=0.8, label="Monthly GMV")

    for i, (_, row) in enumerate(monthly.iterrows()):
        growth = row["gmv_growth"]
        if not pd.isna(growth):
            color = "#55A868" if growth > 0 else "#C44E52"
            ax.text(i, row["gmv"] / 1000 + max(monthly["gmv"]) * 0.01 / 1000,
                    f"{growth:+.1%}", ha="center", fontsize=9, color=color)

    ax.set_xticks(x)
    ax.set_xticklabels(monthly["year_month"], rotation=45)
    ax.set_title("Monthly GMV Trend", fontsize=14, fontweight="bold")
    ax.set_ylabel("GMV (K GBP)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}K"))

    plt.tight_layout()
    save_fig(fig, "02_monthly_gmv.png")
    return fig


def plot_country_gmv(country: pd.DataFrame, top_n: int = 10):
    """Top countries by GMV"""
    top = country.head(top_n).iloc[::-1]

    fig, ax = plt.subplots(figsize=(12, 6))
    colors = ["#C44E52" if c == "United Kingdom" else "#4C72B0" for c in top["Country"]]
    bars = ax.barh(top["Country"], top["gmv"].values / 1000, color=colors, alpha=0.8)

    for bar, share in zip(bars, top["gmv_share"]):
        ax.text(bar.get_width() + max(top["gmv"]) * 0.01 / 1000,
                bar.get_y() + bar.get_height() / 2,
                f"{share:.1%}", va="center", fontsize=9)

    ax.set_xlabel("GMV (K GBP)")
    ax.set_title(f"Top {top_n} Countries by GMV", fontsize=14, fontweight="bold")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}K"))

    plt.tight_layout()
    save_fig(fig, "03_country_gmv.png")
    return fig


# ============================================================
# 2. Funnel Analysis Charts
# ============================================================

def plot_funnel(funnel_df: pd.DataFrame):
    """Conversion funnel visualization"""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    colors = ["#4C72B0", "#DD8452", "#55A868", "#C44E52"]

    ax = axes[0]
    bars = ax.bar(funnel_df["phase"], funnel_df["users"], color=colors, edgecolor="white", width=0.6)
    for bar, val in zip(bars, funnel_df["users"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + max(funnel_df["users"]) * 0.02,
                f"{val:,}", ha="center", fontsize=11, fontweight="bold")
    ax.set_title("User Behavior Funnel", fontsize=14, fontweight="bold")
    ax.set_ylabel("Unique Users")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))

    ax = axes[1]
    rates = funnel_df["stage_rate"].values * 100
    bars2 = ax.bar(funnel_df["phase"], rates, color=colors, edgecolor="white", width=0.6)
    for bar, val in zip(bars2, rates):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                f"{val:.1f}%", ha="center", fontsize=11, fontweight="bold")
    ax.set_title("Stage Conversion Rate", fontsize=14, fontweight="bold")
    ax.set_ylabel("Conversion Rate (%)")

    plt.tight_layout()
    save_fig(fig, "04_funnel.png")
    return fig


def plot_category_conversion(cat_cv: pd.DataFrame):
    """Category conversion rate comparison"""
    fig, ax = plt.subplots(figsize=(12, 6))

    x = np.arange(len(cat_cv))
    width = 0.35

    ax.bar(x - width / 2, cat_cv["pv_to_cart_rate"] * 100, width,
           color="#DD8452", label="PV -> AddCart Rate")
    ax.bar(x + width / 2, cat_cv["cart_to_buy_rate"] * 100, width,
           color="#55A868", label="AddCart -> Buy Rate")

    ax.set_xticks(x)
    ax.set_xticklabels([f"Cat {int(c)}" for c in cat_cv["category_id"]], rotation=45, fontsize=9)
    ax.set_ylabel("Conversion Rate (%)")
    ax.set_title("Top Categories - Stage Conversion Rate Comparison", fontsize=14, fontweight="bold")
    ax.legend()

    plt.tight_layout()
    save_fig(fig, "05_category_conversion.png")
    return fig


# ============================================================
# 3. Attribution Analysis Charts
# ============================================================

def plot_attribution_waterfall(country_contrib: pd.DataFrame, top_n: int = 14):
    """Country-level attribution waterfall chart"""
    contrib = country_contrib.copy()
    contrib = contrib.sort_values("gmv_change")

    top_pos = contrib.nlargest(top_n // 2, "gmv_change")
    top_neg = contrib.nsmallest(top_n // 2, "gmv_change")
    plot_data = pd.concat([top_neg, top_pos]).drop_duplicates()

    fig, ax = plt.subplots(figsize=(14, 7))

    colors = ["#C44E52" if v < 0 else "#55A868" for v in plot_data["gmv_change"]]
    ax.bar(plot_data["Country"], plot_data["gmv_change"].values / 1000, color=colors, edgecolor="white")

    for i, (_, row) in enumerate(plot_data.iterrows()):
        y = row["gmv_change"] / 1000
        offset = max(plot_data["gmv_change"].abs()) * 0.03 / 1000
        va = "bottom" if y >= 0 else "top"
        ax.text(i, y + offset if y >= 0 else y - offset,
                f"{row['contribution_pct']:.1f}%", ha="center", fontsize=9, va=va)

    ax.axhline(y=0, color="black", linewidth=0.8)
    ax.set_title("Country-Level GMV Attribution - Contribution Waterfall", fontsize=14, fontweight="bold")
    ax.set_ylabel("GMV Change (K GBP)")
    ax.tick_params(axis="x", rotation=45)

    plt.tight_layout()
    save_fig(fig, "06_attribution_waterfall.png")
    return fig


def plot_gmv_decomposition(decomp: dict):
    """GMV factor decomposition (chain substitution method)"""
    fig, ax = plt.subplots(figsize=(10, 6))

    factors = ["customer_effect", "frequency_effect", "aov_effect"]
    labels = ["Customer Count\nEffect", "Purchase Frequency\nEffect", "AOV\nEffect"]
    values = [decomp[f] for f in factors]
    pcts = [decomp[f"{f}_pct"] for f in factors]

    colors = ["#C44E52" if v < 0 else "#55A868" for v in values]
    bars = ax.barh(labels, values, color=colors, edgecolor="white")

    for bar, val, pct in zip(bars, values, pcts):
        x = bar.get_width()
        direction = "+" if val >= 0 else ""
        ax.text(x + max(abs(v) for v in values) * 0.02,
                bar.get_y() + bar.get_height() / 2,
                f"GBP {direction}{val:,.0f} ({pct:+.1f}%)",
                va="center", fontsize=11, fontweight="bold")

    ax.axvline(x=0, color="black", linewidth=1)
    ax.set_title("GMV Factor Decomposition (Chain Substitution Method)", fontsize=14, fontweight="bold")
    ax.set_xlabel("GMV Change (GBP)")

    plt.tight_layout()
    save_fig(fig, "07_gmv_decomposition.png")
    return fig


# ============================================================
# 4. User Segmentation Charts
# ============================================================

def plot_rfm_segments(rfm: pd.DataFrame):
    """RFM user segmentation visualization"""
    fig, axes = plt.subplots(1, 3, figsize=(18, 5.5))

    segment_order = [
        "High Value", "Potential", "Core Loyal", "General Value", "At Risk"
    ]
    segment_colors = {
        "High Value": "#55A868",
        "Potential": "#4C72B0",
        "Core Loyal": "#DD8452",
        "General Value": "#937860",
        "At Risk": "#C44E52",
    }

    # Map Chinese labels to English
    label_map = {
        "重要价值客户": "High Value",
        "重要发展客户": "Potential",
        "重要保持客户": "Core Loyal",
        "一般价值客户": "General Value",
        "流失挽回客户": "At Risk",
    }
    rfm_plot = rfm.copy()
    rfm_plot["segment_en"] = rfm_plot["segment"].map(label_map).fillna(rfm_plot["segment"])

    # Pie chart
    seg_counts = rfm_plot["segment_en"].value_counts()
    ordered = [seg_counts.get(s, 0) for s in segment_order]
    colors = [segment_colors[s] for s in segment_order]
    wedges, texts, autotexts = axes[0].pie(
        ordered, labels=segment_order, autopct="%1.1f%%",
        colors=colors, textprops={"fontsize": 8}
    )
    axes[0].set_title("User Segmentation Share", fontsize=13, fontweight="bold")

    # R/F/M comparison
    seg_profile = rfm_plot.groupby("segment_en")[["recency", "frequency", "monetary"]].mean()
    seg_profile = seg_profile.reindex([s for s in segment_order if s in seg_profile.index])

    x = np.arange(len(seg_profile))
    width = 0.25
    axes[1].bar(x - width, seg_profile["recency"], width, label="R (days)", color="#C44E52", alpha=0.8)
    axes[1].bar(x, seg_profile["frequency"], width, label="F (orders)", color="#4C72B0", alpha=0.8)
    axes[1].bar(x + width, seg_profile["monetary"] / seg_profile["monetary"].max() * 100,
                width, label="M (normalized)", color="#55A868", alpha=0.8)
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(seg_profile.index, fontsize=8)
    axes[1].set_title("R/F/M Mean by Segment", fontsize=13, fontweight="bold")
    axes[1].legend(fontsize=8)

    # R vs F scatter
    for seg in segment_order:
        seg_data = rfm_plot[rfm_plot["segment_en"] == seg]
        if len(seg_data) > 0:
            sample = seg_data.sample(min(300, len(seg_data)), random_state=42)
            axes[2].scatter(sample["recency"], sample["frequency"],
                          c=segment_colors.get(seg, "#999"), label=seg,
                          alpha=0.5, s=15)
    axes[2].set_xlabel("Recency (days)")
    axes[2].set_ylabel("Frequency (orders)")
    axes[2].set_title("R vs F User Distribution", fontsize=13, fontweight="bold")
    axes[2].legend(fontsize=7, markerscale=2)

    plt.tight_layout()
    save_fig(fig, "08_rfm_segments.png")
    return fig


def plot_cohort_heatmap(cohort: pd.DataFrame):
    """Monthly cohort retention heatmap"""
    cohort_pivot = cohort.pivot_table(
        index="cohort_month", columns="period", values="retention", aggfunc="first"
    )

    fig, ax = plt.subplots(figsize=(14, 8))
    sns.heatmap(
        cohort_pivot * 100, annot=True, fmt=".1f", cmap="RdYlGn",
        ax=ax, vmin=0, vmax=100, linewidths=0.5,
        cbar_kws={"label": "Retention Rate (%)"}
    )
    ax.set_title("Monthly Cohort Retention Heatmap", fontsize=14, fontweight="bold")
    ax.set_xlabel("Months Since First Purchase")
    ax.set_ylabel("First Purchase Month (Cohort)")

    plt.tight_layout()
    save_fig(fig, "09_cohort_retention.png")
    return fig


def plot_anomaly_detection(daily: pd.DataFrame, metric: str = "gmv"):
    """Anomaly detection chart (Z-Score method)"""
    fig, axes = plt.subplots(2, 1, figsize=(16, 8))

    z_col = f"{metric}_zscore"
    a_col = f"{metric}_anomaly"

    dates = pd.to_datetime(daily["date"])
    anomaly_dates = dates[daily[a_col]]

    ax = axes[0]
    colors = ["#C44E52" if a else "#4C72B0" for a in daily[a_col]]
    ax.bar(dates.astype(str), daily[metric], color=colors, alpha=0.8, width=0.8)
    ax.axhline(y=daily[metric].mean(), color="gray", linestyle="--", label="Mean")
    ax.axhline(y=daily[metric].mean() + 1.5 * daily[metric].std(),
               color="red", linestyle=":", label="+1.5 sigma")
    ax.axhline(y=daily[metric].mean() - 1.5 * daily[metric].std(),
               color="red", linestyle=":")
    ax.scatter(anomaly_dates.astype(str),
               daily[daily[a_col]][metric],
               color="red", s=80, zorder=5, marker="x", linewidths=2)
    ax.set_title(f"Daily {metric.upper()} - Anomaly Detection (Z-Score)", fontsize=13, fontweight="bold")
    ax.legend()
    ax.tick_params(axis="x", rotation=45)

    ax = axes[1]
    ax.fill_between(dates, -1.5, 1.5, alpha=0.1, color="green")
    ax.plot(dates, daily[z_col], marker="o", color="#937860", markersize=4)
    ax.axhline(y=1.5, color="red", linestyle="--")
    ax.axhline(y=-1.5, color="red", linestyle="--")
    ax.set_title("Z-Score Trend", fontsize=13, fontweight="bold")
    ax.tick_params(axis="x", rotation=45)

    plt.tight_layout()
    save_fig(fig, "10_anomaly_detection.png")
    return fig
