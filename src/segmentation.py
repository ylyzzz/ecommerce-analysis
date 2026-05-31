"""RFM 用户分层与 K-Means 聚类"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA


def build_rfm(retail_df: pd.DataFrame, reference_date: str = None) -> pd.DataFrame:
    """构建 RFM 模型

    基于 UCI Online Retail 真实交易数据:
    - R (Recency): 最近一次购买距参考日期的天数
    - F (Frequency): 订单数
    - M (Monetary): 总消费金额 (£)
    """
    df = retail_df.copy()

    if reference_date is None:
        reference_date = df["InvoiceDate"].max()

    ref_dt = pd.to_datetime(reference_date)

    rfm = df.groupby("CustomerID").agg(
        recency=("InvoiceDate", lambda x: (ref_dt - x.max()).days),
        frequency=("InvoiceNo", "nunique"),
        monetary=("GMV", "sum"),
    ).reset_index()

    rfm = rfm[rfm["monetary"] > 0]

    # 剔除极端异常值 (99分位数截尾)
    for col in ["recency", "frequency", "monetary"]:
        cap = rfm[col].quantile(0.99)
        rfm[col] = rfm[col].clip(upper=cap)

    print(f"[RFM] 有效客户: {len(rfm):,}")
    print(f"[RFM] R(天): 均值={rfm['recency'].mean():.1f}, 中位={rfm['recency'].median():.0f}")
    print(f"[RFM] F(单): 均值={rfm['frequency'].mean():.1f}, 中位={rfm['frequency'].median():.0f}")
    print(f"[RFM] M(GBP): 均值={rfm['monetary'].mean():.1f}, 中位={rfm['monetary'].median():.1f}")

    return rfm


def rfm_score(rfm: pd.DataFrame) -> pd.DataFrame:
    """RFM 打分 (1-5分, 5最优)"""
    rfm = rfm.copy()

    rfm["R_score"] = pd.qcut(rfm["recency"], q=5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm["F_score"] = pd.qcut(
        rfm["frequency"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]
    ).astype(int)
    rfm["M_score"] = pd.qcut(
        rfm["monetary"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]
    ).astype(int)

    rfm["RFM_total"] = rfm["R_score"] + rfm["F_score"] + rfm["M_score"]

    # 用户价值标签
    def label_user(r, f, m):
        if r >= 4 and f >= 4 and m >= 4:
            return "高价值客户"
        elif r >= 4 and f <= 2 and m <= 2:
            return "新客户"
        elif r <= 2 and f >= 4 and m >= 4:
            return "流失风险客户"
        elif r <= 2 and f <= 2 and m <= 2:
            return "流失客户"
        elif f >= 3 and m >= 3:
            return "潜力客户"
        else:
            return "一般客户"

    rfm["rfm_label"] = rfm.apply(
        lambda x: label_user(x["R_score"], x["F_score"], x["M_score"]), axis=1
    )

    return rfm


def cluster_users(rfm: pd.DataFrame, n_clusters: int = 5, random_state: int = 42) -> pd.DataFrame:
    """K-Means 聚类 + PCA 降维"""
    rfm = rfm.copy()

    features = ["recency", "frequency", "monetary"]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(rfm[features])

    kmeans = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
    rfm["cluster"] = kmeans.fit_predict(X_scaled)

    # 按综合价值排序
    cluster_profile = rfm.groupby("cluster")[features].mean()
    cluster_profile["value_score"] = (
        cluster_profile["frequency"] + cluster_profile["monetary"]
        - cluster_profile["recency"] / 30
    )
    rank = cluster_profile["value_score"].sort_values(ascending=False).index

    rank_labels = {
        0: "重要价值客户",
        1: "重要发展客户",
        2: "重要保持客户",
        3: "一般价值客户",
        4: "流失挽回客户",
    }
    label_map = {old: rank_labels[i] for i, old in enumerate(rank)}
    rfm["segment"] = rfm["cluster"].map(label_map)

    # 输出各层画像
    print("\n[用户分层 K-Means] 各层画像:")
    for seg_name in rank_labels.values():
        seg = rfm[rfm["segment"] == seg_name]
        pct = len(seg) / len(rfm) * 100
        print(f"  {seg_name}: {len(seg):,}人 ({pct:.1f}%)")
        print(f"    R={seg['recency'].mean():.0f}天 F={seg['frequency'].mean():.1f}单 M=GBP{seg['monetary'].mean():.0f}")

    return rfm


def pca_transform(rfm: pd.DataFrame) -> np.ndarray:
    """PCA 降维到 2D (用于可视化)"""
    features = ["recency", "frequency", "monetary"]
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(rfm[features])
    pca = PCA(n_components=2)
    return pca.fit_transform(X_scaled)


def analyze_segment_profile(rfm: pd.DataFrame, retail_df: pd.DataFrame) -> dict:
    """分析各层用户的行为画像"""
    segments = rfm[["CustomerID", "segment"]]
    df = retail_df.merge(segments, on="CustomerID", how="inner")

    profile = {}
    for seg_name in segments["segment"].unique():
        seg_df = df[df["segment"] == seg_name]
        profile[seg_name] = {
            "用户数": seg_df["CustomerID"].nunique(),
            "GMV占比": seg_df["GMV"].sum() / df["GMV"].sum() * 100,
            "订单数": seg_df["InvoiceNo"].nunique(),
            "人均GMV": seg_df["GMV"].sum() / seg_df["CustomerID"].nunique(),
            "主要国家": seg_df["Country"].value_counts().head(3).to_dict(),
            "周末购买占比": seg_df["is_weekend"].mean() * 100,
        }

    return profile
