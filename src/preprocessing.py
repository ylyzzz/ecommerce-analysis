"""数据预处理与特征工程"""

import pandas as pd
import numpy as np

from .config import BEHAVIOR_MAP, BEHAVIOR_LABELS


def clean_online_retail(df: pd.DataFrame) -> pd.DataFrame:
    """清洗 Online Retail 数据"""
    df = df.copy()
    initial = len(df)

    # 1. 移除空 CustomerID
    df = df.dropna(subset=["CustomerID"])
    print(f"[清洗] 移除空 CustomerID: {initial - len(df):,} 行")

    # 2. 移除取消/退货订单 (InvoiceNo 以 'C' 开头)
    cancel_mask = df["InvoiceNo"].str.startswith("C")
    refund_count = cancel_mask.sum()
    df = df[~cancel_mask]
    print(f"[清洗] 移除退货/取消订单: {refund_count:,} 行")

    # 3. 移除单价 <= 0 的行
    neg_price = (df["UnitPrice"] <= 0).sum()
    df = df[df["UnitPrice"] > 0]
    print(f"[清洗] 移除单价<=0: {neg_price:,} 行")

    # 4. 移除 Quantity <= 0
    neg_qty = (df["Quantity"] <= 0).sum()
    df = df[df["Quantity"] > 0]
    print(f"[清洗] 移除数量<=0: {neg_qty:,} 行")

    # 5. 计算 GMV
    df["GMV"] = df["Quantity"] * df["UnitPrice"]

    # 6. 时间特征
    df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
    df["date"] = df["InvoiceDate"].dt.date
    df["year"] = df["InvoiceDate"].dt.year
    df["month"] = df["InvoiceDate"].dt.month
    df["day_of_week"] = df["InvoiceDate"].dt.dayofweek
    df["hour"] = df["InvoiceDate"].dt.hour
    df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)
    df["year_month"] = df["InvoiceDate"].dt.to_period("M").astype(str)

    # 7. 标记英国 vs 海外
    df["is_uk"] = (df["Country"] == "United Kingdom").astype(int)

    print(f"[清洗] 完成. 最终: {len(df):,} 行")
    return df


def clean_user_behavior(df: pd.DataFrame) -> pd.DataFrame:
    """清洗淘宝用户行为数据"""
    df = df.copy()

    df["datetime"] = pd.to_datetime(df["timestamp"], unit="s")
    df["date"] = df["datetime"].dt.date
    df["hour"] = df["datetime"].dt.hour
    df["day_of_week"] = df["datetime"].dt.dayofweek
    df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)

    # 行为编码
    df["behavior_code"] = df["behavior_type"].map(BEHAVIOR_MAP)
    df["behavior_label"] = df["behavior_code"].map(BEHAVIOR_LABELS)

    # 行为标记
    for btype in ["pv", "fav", "cart", "buy"]:
        df[f"is_{btype}"] = (df["behavior_type"] == btype).astype(int)

    print(f"[清洗] User Behavior 完成: {len(df):,} 行")
    return df


def build_daily_metrics(retail_df: pd.DataFrame) -> pd.DataFrame:
    """构建每日经营指标体系（基于 Online Retail）"""
    daily = retail_df.groupby("date").agg(
        # 流量与交易
        orders=("InvoiceNo", "nunique"),
        customers=("CustomerID", "nunique"),
        items_sold=("Quantity", "sum"),
        gmv=("GMV", "sum"),
        avg_order_value=("GMV", lambda x: x.sum() / retail_df.loc[x.index, "InvoiceNo"].nunique()),
        avg_unit_price=("UnitPrice", "mean"),
    ).reset_index()

    daily["date"] = pd.to_datetime(daily["date"])
    daily = daily.sort_values("date")

    # 环比
    daily["gmv_wow"] = daily["gmv"].pct_change()
    daily["orders_wow"] = daily["orders"].pct_change()
    daily["customers_wow"] = daily["customers"].pct_change()

    # 移动平均
    daily["gmv_ma7"] = daily["gmv"].rolling(7, min_periods=1).mean()

    print(f"[指标体系] 构建完成: {len(daily)} 天, 总GMV=GBP{daily['gmv'].sum():,.0f}")
    return daily


def build_monthly_metrics(retail_df: pd.DataFrame) -> pd.DataFrame:
    """月度经营指标"""
    monthly = retail_df.groupby("year_month").agg(
        gmv=("GMV", "sum"),
        orders=("InvoiceNo", "nunique"),
        customers=("CustomerID", "nunique"),
        items_sold=("Quantity", "sum"),
        aov=("GMV", lambda x: x.sum() / retail_df.loc[x.index, "InvoiceNo"].nunique()),
    ).reset_index()

    monthly = monthly.sort_values("year_month")
    monthly["gmv_growth"] = monthly["gmv"].pct_change()
    print(f"[月度指标] {len(monthly)} 个月")
    return monthly


def build_country_metrics(retail_df: pd.DataFrame) -> pd.DataFrame:
    """国家维度经营指标"""
    country = retail_df.groupby("Country").agg(
        gmv=("GMV", "sum"),
        orders=("InvoiceNo", "nunique"),
        customers=("CustomerID", "nunique"),
        items_sold=("Quantity", "sum"),
        aov=("GMV", lambda x: x.sum() / retail_df.loc[x.index, "InvoiceNo"].nunique()),
    ).reset_index()

    country["gmv_share"] = country["gmv"] / country["gmv"].sum()
    country = country.sort_values("gmv", ascending=False).reset_index(drop=True)
    print(f"[国家维度] {len(country)} 个国家")
    return country


def build_product_metrics(retail_df: pd.DataFrame) -> pd.DataFrame:
    """商品维度分析"""
    product = retail_df.groupby("StockCode").agg(
        total_gmv=("GMV", "sum"),
        total_qty=("Quantity", "sum"),
        avg_price=("UnitPrice", "mean"),
        order_count=("InvoiceNo", "nunique"),
        description=("Description", "first"),
    ).reset_index()

    product["gmv_share"] = product["total_gmv"] / product["total_gmv"].sum()
    product = product.sort_values("total_gmv", ascending=False).reset_index(drop=True)
    print(f"[商品维度] {len(product)} 个商品")
    return product
