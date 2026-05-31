"""指标体系计算 — 漏斗分析 + KPI"""

import pandas as pd
import numpy as np


def compute_funnel(behavior_df: pd.DataFrame) -> pd.DataFrame:
    """计算用户行为转化漏斗（基于淘宝行为数据）"""
    stages = ["pv", "fav", "cart", "buy"]
    labels = ["Browse(PV)", "Favorite(Fav)", "AddCart(Cart)", "Purchase(Buy)"]

    counts = [behavior_df[behavior_df[f"is_{s}"] == 1]["user_id"].nunique() for s in stages]

    funnel = pd.DataFrame({"phase": labels, "users": counts})
    funnel["overall_rate"] = funnel["users"] / funnel["users"].iloc[0]
    funnel["stage_rate"] = [1.0] + [
        funnel["users"].iloc[i] / funnel["users"].iloc[i - 1]
        for i in range(1, len(funnel))
    ]
    funnel["churn_rate"] = 1 - funnel["stage_rate"]
    return funnel


def compute_order_funnel(retail_df: pd.DataFrame) -> pd.DataFrame:
    """从交易数据构建订单漏斗

    由于 Online Retail 只有交易数据，通过用户行为统计构建隐式漏斗:
    1. 浏览网站 → 2. 加入购物车 → 3. 下单 → 4. 完成购买
    这里用「访问过的客户→下单客户→有多次购买的客户」近似
    """
    total_customers = retail_df["CustomerID"].nunique()
    customers_with_order = retail_df["CustomerID"].nunique()
    repeat_customers = retail_df.groupby("CustomerID")["InvoiceNo"].nunique()
    repeat_customers = (repeat_customers > 1).sum()
    vip_customers = (retail_df.groupby("CustomerID")["InvoiceNo"].nunique() >= 5).sum()

    funnel = pd.DataFrame({
        "phase": ["Total Customers", "Active Buyers", "Repeat Buyers(2+ orders)", "VIP Buyers(5+ orders)"],
        "users": [total_customers, customers_with_order, repeat_customers, vip_customers],
    })
    funnel["overall_rate"] = funnel["users"] / funnel["users"].iloc[0]
    funnel["stage_rate"] = [1.0] + [
        funnel["users"].iloc[i] / funnel["users"].iloc[i - 1]
        for i in range(1, len(funnel))
    ]
    return funnel


def compute_cohort_retention(retail_df: pd.DataFrame) -> pd.DataFrame:
    """月度队列留存分析"""
    df = retail_df.copy()
    df["order_month"] = df["InvoiceDate"].dt.to_period("M").astype(str)
    df["cohort_month"] = df.groupby("CustomerID")["InvoiceDate"].transform("min").dt.to_period("M").astype(str)

    cohort = df.groupby(["cohort_month", "order_month"])["CustomerID"].nunique().reset_index()
    cohort.columns = ["cohort_month", "order_month", "customers"]

    cohort_sizes = cohort.groupby("cohort_month")["customers"].first().to_dict()
    cohort["cohort_size"] = cohort["cohort_month"].map(cohort_sizes)
    cohort["retention"] = cohort["customers"] / cohort["cohort_size"]

    # 计算队列月差
    def month_diff(row):
        y1, m1 = map(int, row["cohort_month"].split("-"))
        y2, m2 = map(int, row["order_month"].split("-"))
        return (y2 - y1) * 12 + (m2 - m1)

    cohort["period"] = cohort.apply(month_diff, axis=1)
    return cohort[cohort["period"] <= 12]


def compute_top_categories(behavior_df: pd.DataFrame, metric: str = "buy", n: int = 10) -> pd.Series:
    """获取 Top-N 品类"""
    return behavior_df.groupby("category_id")[f"is_{metric}"].sum().nlargest(n)


def compute_category_conversion(behavior_df: pd.DataFrame, top_n: int = 10) -> pd.DataFrame:
    """品类维度转化率"""
    top_cats = compute_top_categories(behavior_df, "buy", top_n).index

    results = []
    for cat in top_cats:
        cat_df = behavior_df[behavior_df["category_id"] == cat]
        pv = cat_df["is_pv"].sum()
        cart = cat_df["is_cart"].sum()
        buy = cat_df["is_buy"].sum()
        results.append({
            "category_id": cat,
            "pv": pv, "cart": cart, "buy": buy,
            "pv_to_cart_rate": cart / pv if pv > 0 else 0,
            "cart_to_buy_rate": buy / cart if cart > 0 else 0,
            "pv_to_buy_rate": buy / pv if pv > 0 else 0,
        })

    return pd.DataFrame(results).sort_values("buy", ascending=False).reset_index(drop=True)
