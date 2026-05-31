"""数据加载"""

import pandas as pd
import numpy as np
from .config import (
    ONLINE_RETAIL_FILE, USER_BEHAVIOR_FILE, RAW_COLUMNS, RANDOM_SEED
)


def load_online_retail(filepath=None) -> pd.DataFrame:
    """加载 UCI Online Retail 数据集（主营分析数据）

    字段: InvoiceNo, StockCode, Description, Quantity, InvoiceDate,
          UnitPrice, CustomerID, Country
    """
    path = filepath or ONLINE_RETAIL_FILE
    print(f"[加载] Online Retail: {path}")
    df = pd.read_excel(path, dtype={"CustomerID": "str", "InvoiceNo": "str"})
    print(f"[加载] {len(df):,} 行, {df['Country'].nunique()} 个国家")
    return df


def load_user_behavior(filepath=None) -> pd.DataFrame:
    """加载淘宝用户行为数据集（用户行为漏斗数据）

    字段: user_id, item_id, category_id, behavior_type, timestamp
    """
    path = filepath or USER_BEHAVIOR_FILE
    print(f"[加载] User Behavior: {path}")
    df = pd.read_csv(
        path, header=None, names=RAW_COLUMNS,
        dtype={"user_id": "int64", "item_id": "int64", "category_id": "int64"}
    )
    print(f"[加载] {len(df):,} 行, {df['user_id'].nunique():,} 用户")
    return df


def get_data_summary(retail_df: pd.DataFrame, behavior_df: pd.DataFrame = None) -> dict:
    """数据集概览"""
    summary = {
        "Online Retail": {
            "总行数": len(retail_df),
            "国家数": retail_df["Country"].nunique(),
            "时间范围": f"{retail_df['InvoiceDate'].min()} ~ {retail_df['InvoiceDate'].max()}",
            "客户数": retail_df["CustomerID"].nunique(),
            "商品数": retail_df["StockCode"].nunique(),
        }
    }
    if behavior_df is not None:
        summary["User Behavior"] = {
            "总行数": len(behavior_df),
            "用户数": behavior_df["user_id"].nunique(),
            "品类数": behavior_df["category_id"].nunique(),
            "行为分布": behavior_df["behavior_type"].value_counts().to_dict(),
        }
    return summary
