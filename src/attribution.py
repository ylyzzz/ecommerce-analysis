"""异动归因分析引擎

核心方法：因素分解法 + 多维度下钻 + 贡献率量化
"""

import pandas as pd
import numpy as np
from scipy import stats


def detect_anomaly(
    daily_metrics: pd.DataFrame,
    metric_col: str = "gmv",
    threshold_std: float = 1.5,
) -> pd.DataFrame:
    """Z-Score 异常检测"""
    dm = daily_metrics.copy()
    dm["date"] = pd.to_datetime(dm["date"])

    dm[f"{metric_col}_zscore"] = (
        (dm[metric_col] - dm[metric_col].mean()) / dm[metric_col].std()
    )
    dm[f"{metric_col}_anomaly"] = dm[f"{metric_col}_zscore"].abs() > threshold_std

    return dm


def period_over_period_comparison(
    daily_metrics: pd.DataFrame,
    base_start_date: str,
    base_end_date: str,
    current_start_date: str,
    current_end_date: str,
) -> dict:
    """基期 vs 当期多指标对比

    Parameters
    ----------
    base_start_date, base_end_date : str
        基期起止日期 (如 '2011-09-01')
    current_start_date, current_end_date : str
        当期起止日期
    """
    dm = daily_metrics.copy()
    dm["date"] = pd.to_datetime(dm["date"])

    metric_cols = ["gmv", "orders", "customers", "items_sold", "avg_order_value"]

    base = dm[(dm["date"] >= base_start_date) & (dm["date"] <= base_end_date)]
    current = dm[(dm["date"] >= current_start_date) & (dm["date"] <= current_end_date)]

    print(f"[环比对比] 基期: {base_start_date}~{base_end_date} ({len(base)}天)")
    print(f"[环比对比] 当期: {current_start_date}~{current_end_date} ({len(current)}天)")

    result = {}
    for col in metric_cols:
        if col in dm.columns:
            base_val = base[col].sum() if col != "avg_order_value" else base[col].mean()
            curr_val = current[col].sum() if col != "avg_order_value" else current[col].mean()
            change = curr_val - base_val
            change_pct = (change / base_val * 100) if base_val != 0 else 0

            direction = "↑" if change > 0 else "↓"
            print(f"  {col}: {base_val:,.1f} → {curr_val:,.1f} ({direction}{abs(change_pct):.1f}%)")

            result[col] = {
                "base": round(base_val, 2),
                "current": round(curr_val, 2),
                "change": round(change, 2),
                "change_pct": round(change_pct, 2),
            }

    return result


def country_contribution(
    retail_df: pd.DataFrame,
    base_start: str,
    base_end: str,
    curr_start: str,
    curr_end: str,
) -> pd.DataFrame:
    """国家维度 GMV 贡献拆解

    基期 vs 当期，计算每个国家对 GMV 变动的贡献率
    """
    df = retail_df.copy()
    df["date_str"] = df["InvoiceDate"].dt.strftime("%Y-%m-%d")

    base_mask = (df["date_str"] >= base_start) & (df["date_str"] <= base_end)
    curr_mask = (df["date_str"] >= curr_start) & (df["date_str"] <= curr_end)

    base_country = df[base_mask].groupby("Country")["GMV"].sum().reset_index()
    base_country.columns = ["Country", "base_gmv"]

    curr_country = df[curr_mask].groupby("Country")["GMV"].sum().reset_index()
    curr_country.columns = ["Country", "curr_gmv"]

    contrib = base_country.merge(curr_country, on="Country", how="outer").fillna(0)
    contrib["gmv_change"] = contrib["curr_gmv"] - contrib["base_gmv"]

    total_change = contrib["gmv_change"].sum()
    total_abs = contrib["gmv_change"].abs().sum()

    contrib["contribution_pct"] = (
        contrib["gmv_change"] / total_abs * 100 if total_abs != 0 else 0
    )
    contrib["direction"] = contrib["gmv_change"].apply(
        lambda x: "↑ 正向贡献" if x > 0 else ("↓ 负向拖累" if x < 0 else "—")
    )
    contrib["base_share"] = contrib["base_gmv"] / contrib["base_gmv"].sum()

    contrib = contrib.sort_values("gmv_change")

    # 打印 Top 贡献
    top_pos = contrib.nlargest(5, "gmv_change")
    top_neg = contrib.nsmallest(5, "gmv_change")

    print(f"\n[国家归因] GMV 总变动: GBP{total_change:,.0f}")
    print("[国家归因] Top5 正向贡献国家:")
    for _, row in top_pos.iterrows():
        print(f"  {row['Country']:<20}: +GBP{row['gmv_change']:>10,.0f} (贡献率 {row['contribution_pct']:.1f}%)")
    print("[国家归因] Top5 负向拖累国家:")
    for _, row in top_neg.iterrows():
        print(f"  {row['Country']:<20}: GBP{row['gmv_change']:>11,.0f} (贡献率 {row['contribution_pct']:.1f}%)")

    return contrib


def time_contribution(
    retail_df: pd.DataFrame,
    base_start: str,
    base_end: str,
    curr_start: str,
    curr_end: str,
) -> pd.DataFrame:
    """时间维度贡献拆解 — 按 day_of_week 分析"""
    df = retail_df.copy()
    df["date_str"] = df["InvoiceDate"].dt.strftime("%Y-%m-%d")

    base_mask = (df["date_str"] >= base_start) & (df["date_str"] <= base_end)
    curr_mask = (df["date_str"] >= curr_start) & (df["date_str"] <= curr_end)

    dow_names = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

    results = []
    total_base_gmv = df[base_mask]["GMV"].sum()
    total_curr_gmv = df[curr_mask]["GMV"].sum()

    for dow in range(7):
        base_gmv = df[base_mask & (df["day_of_week"] == dow)]["GMV"].sum()
        curr_gmv = df[curr_mask & (df["day_of_week"] == dow)]["GMV"].sum()
        change = curr_gmv - base_gmv

        results.append({
            "星期": dow_names[dow],
            "base_gmv": base_gmv,
            "curr_gmv": curr_gmv,
            "gmv_change": change,
            "contribution_pct": change / abs(total_curr_gmv - total_base_gmv) * 100
            if total_curr_gmv != total_base_gmv else 0,
        })

    return pd.DataFrame(results).sort_values("gmv_change")


def build_gmv_decomposition(
    retail_df: pd.DataFrame,
    base_start: str,
    base_end: str,
    curr_start: str,
    curr_end: str,
) -> dict:
    """GMV 驱动因素拆解: GMV = 客户数 × 客单价 × 人均购买频次

    因素分解公式:
    ΔGMV = ΔCustomers × 客单价基期 × 频次基期
          + Δ客单价 × Customers基期 × 频次基期
          + Δ频次 × Customers基期 × 客单价基期
          + 交叉项
    """
    df = retail_df.copy()
    df["date_str"] = df["InvoiceDate"].dt.strftime("%Y-%m-%d")

    base_mask = (df["date_str"] >= base_start) & (df["date_str"] <= base_end)
    curr_mask = (df["date_str"] >= curr_start) & (df["date_str"] <= curr_end)

    base = df[base_mask]
    curr = df[curr_mask]

    # 基期指标
    base_days = base["date"].nunique()
    curr_days = curr["date"].nunique()

    base_customers = base["CustomerID"].nunique()
    curr_customers = curr["CustomerID"].nunique()

    base_gmv = base["GMV"].sum()
    curr_gmv = curr["GMV"].sum()

    base_orders_per_customer = base["InvoiceNo"].nunique() / base_customers
    curr_orders_per_customer = curr["InvoiceNo"].nunique() / curr_customers

    base_aov = base_gmv / base["InvoiceNo"].nunique()
    curr_aov = curr_gmv / curr["InvoiceNo"].nunique()

    # 贡献度分解 (连环替代法)
    # 效应1: 客户数变化
    c1 = (curr_customers - base_customers) * base_orders_per_customer * base_aov
    # 效应2: 购买频次变化
    c2 = base_customers * (curr_orders_per_customer - base_orders_per_customer) * base_aov
    # 效应3: 客单价变化
    c3 = base_customers * base_orders_per_customer * (curr_aov - base_aov)

    total_change = curr_gmv - base_gmv

    print(f"\n[GMV 因素拆解]")
    print(f"  日均 GMV: GBP{base_gmv/base_days:,.0f} → GBP{curr_gmv/curr_days:,.0f}")
    print(f"  客户数效应: GBP{c1:+,.0f} ({c1/total_change*100:+.1f}%)" if total_change != 0 else "  客户数效应: 无变化")
    print(f"  购买频次效应: GBP{c2:+,.0f} ({c2/total_change*100:+.1f}%)" if total_change != 0 else "  购买频次效应: 无变化")
    print(f"  客单价效应: GBP{c3:+,.0f} ({c3/total_change*100:+.1f}%)" if total_change != 0 else "  客单价效应: 无变化")

    return {
        "base_gmv": base_gmv,
        "curr_gmv": curr_gmv,
        "total_change": total_change,
        "customer_effect": c1,
        "customer_effect_pct": c1 / total_change * 100 if total_change != 0 else 0,
        "frequency_effect": c2,
        "frequency_effect_pct": c2 / total_change * 100 if total_change != 0 else 0,
        "aov_effect": c3,
        "aov_effect_pct": c3 / total_change * 100 if total_change != 0 else 0,
    }


def generate_attribution_report(
    retail_df: pd.DataFrame,
    daily_metrics: pd.DataFrame,
    base_start: str,
    base_end: str,
    curr_start: str,
    curr_end: str,
) -> dict:
    """生成综合归因分析报告"""
    print("=" * 65)
    print("            GMV 异动归因分析报告")
    print(f"    基期: {base_start} ~ {base_end}")
    print(f"    当期: {curr_start} ~ {curr_end}")
    print("=" * 65)

    # 1. 整体指标环对比
    print("\n[1/4] 整体指标环比:")
    pop = period_over_period_comparison(daily_metrics, base_start, base_end, curr_start, curr_end)

    # 2. GMV 因素拆解
    print("\n[2/4] GMV 因素拆解 (连环替代法):")
    decomp = build_gmv_decomposition(retail_df, base_start, base_end, curr_start, curr_end)

    # 3. 国家维度归因
    print("\n[3/4] 国家维度归因:")
    country_contrib = country_contribution(retail_df, base_start, base_end, curr_start, curr_end)

    # 4. 时间维度归因
    print("\n[4/4] 时间维度(星期)归因:")
    time_contrib = time_contribution(retail_df, base_start, base_end, curr_start, curr_end)

    print("\n" + "=" * 65)
    print("[归因结论] 以上为 GMV 变动的主要归因维度和贡献率")
    print("=" * 65)

    return {
        "period_comparison": pop,
        "gmv_decomposition": decomp,
        "country_contribution": country_contrib,
        "time_contribution": time_contrib,
    }
