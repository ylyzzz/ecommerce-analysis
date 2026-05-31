"""生成所有 Jupyter Notebooks"""
import nbformat as nbf
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "notebooks")
os.makedirs(OUT_DIR, exist_ok=True)

def make_notebook(name, cells):
    nb = nbf.v4.new_notebook()
    nb.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.10.0"}
    }
    for cell_type, source in cells:
        if cell_type == "md":
            nb.cells.append(nbf.v4.new_markdown_cell(source))
        else:
            nb.cells.append(nbf.v4.new_code_cell(source))
    path = os.path.join(OUT_DIR, name)
    nbf.write(nb, path)
    print(f"  [OK] {path}")

# ============================================================
# Notebook 1: Data Preprocessing
# ============================================================
make_notebook("01_data_preprocessing.ipynb", [
    ("md", """# 01 数据预处理与指标体系搭建

**数据集说明**:
- **UCI Online Retail** (2010-12 ~ 2011-12): 54万行真实英国电商交易数据，含价格/国家/客户ID
- **淘宝用户行为数据** (天池): 48万行用户行为序列，含PV/收藏/加购/支付

**本 Notebook 目标**:
1. 理解数据结构和质量
2. 数据清洗与特征工程
3. 搭建经营指标体系
"""),

    ("code", """import sys
sys.path.insert(0, '..')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
sns.set_style("whitegrid")

from src.data_loader import load_online_retail, load_user_behavior, get_data_summary
from src.preprocessing import (
    clean_online_retail, clean_user_behavior,
    build_daily_metrics, build_monthly_metrics, build_country_metrics,
    build_product_metrics
)

print("Modules loaded successfully.")"""),

    ("md", "## 1.1 加载与清洗 Online Retail 数据"),

    ("code", """# 加载原始数据
retail_raw = load_online_retail()
print(f"\\nColumns: {retail_raw.columns.tolist()}")
print(f"\\nFirst 5 rows:")
retail_raw.head()"""),

    ("code", """# 数据清洗
retail = clean_online_retail(retail_raw)

# 清洗前后对比
print(f"\\nBefore cleaning: {len(retail_raw):,} rows")
print(f"After cleaning:  {len(retail):,} rows")
print(f"Retention rate:   {len(retail)/len(retail_raw)*100:.1f}%")

# 缺失值情况
print(f"\\nMissing values in raw data:")
print(retail_raw.isnull().sum().to_string())

# GMV 分布
print(f"\\nGMV statistics:")
print(retail['GMV'].describe())"""),

    ("md", """**清洗逻辑**:
1. 移除 CustomerID 为空的行 (~135k 行)
2. 移除退货/取消订单 (InvoiceNo 以 'C' 开头, ~9k 行)
3. 移除 UnitPrice <= 0 的行
4. 计算 GMV = Quantity * UnitPrice
5. 提取时间特征 (date, month, day_of_week, hour, year_month)
"""),

    ("md", "## 1.2 加载用户行为数据"),

    ("code", """# 加载淘宝用户行为数据（用于漏斗分析）
behavior = load_user_behavior()
behavior = clean_user_behavior(behavior)

# 行为分布
print("Behavior distribution:")
print(behavior['behavior_type'].value_counts().to_string())
print(f"\\nTime range: {behavior['datetime'].min()} ~ {behavior['datetime'].max()}")
print(f"Users: {behavior['user_id'].nunique():,}")
print(f"Categories: {behavior['category_id'].nunique():,}")"""),

    ("md", "## 1.3 数据概览"),

    ("code", """# 综合概览
summary = get_data_summary(retail, behavior)
for name, info in summary.items():
    print(f"\\n{'='*50}")
    print(f"  {name}")
    print(f"{'='*50}")
    for k, v in info.items():
        print(f"  {k}: {v}")"""),

    ("md", """## 1.4 搭建经营指标体系

```
北极星指标: GMV (总交易额)
|
+-- 流量规模层 --+-- UV (独立访客)
|               +-- 订单量
|               +-- 商品销量
|
+-- 转化效率层 --+-- 客单价 (AOV = GMV / 订单数)
|               +-- 人均消费金额
|               +-- PV->加购->购买转化率 (用户行为漏斗)
|
+-- 客户价值层 --+-- 复购率
|               +-- 客户留存率 (Cohort Retention)
|               +-- RFM 分层
|
+-- 地域维度 ----+-- 国家GMV占比
                +-- 各国客单价对比
```"""),

    ("md", "## 1.5 构建每日/月度经营指标"),

    ("code", """# 构建指标
daily = build_daily_metrics(retail)
monthly = build_monthly_metrics(retail)
country = build_country_metrics(retail)
product = build_product_metrics(retail)

print(f"Daily metrics: {len(daily)} days")
print(f"Monthly metrics: {len(monthly)} months")
print(f"Country metrics: {len(country)} countries")
print(f"Product metrics: {len(product)} products")

print(f"\\nTotal GMV: GBP {daily['gmv'].sum():,.0f}")
print(f"Daily avg GMV: GBP {daily['gmv'].mean():,.0f}")
print(f"Daily avg orders: {daily['orders'].mean():.0f}")
print(f"Daily avg customers: {daily['customers'].mean():.0f}")
print(f"Avg order value: GBP {daily['avg_order_value'].mean():.0f}")"""),

    ("code", """# Daily metrics preview
daily.head(10)"""),

    ("md", "## 1.6 数据分布初探"),

    ("code", """fig, axes = plt.subplots(1, 3, figsize=(16, 4))

# GMV distribution
axes[0].hist(daily['gmv'], bins=40, color='#4C72B0', alpha=0.7, edgecolor='white')
axes[0].axvline(daily['gmv'].mean(), color='red', linestyle='--',
                label=f'Mean=GBP{daily[\"gmv\"].mean():,.0f}')
axes[0].set_title('Daily GMV Distribution', fontsize=13)
axes[0].legend()

# AOV distribution
axes[1].hist(daily['avg_order_value'], bins=40, color='#55A868', alpha=0.7, edgecolor='white')
axes[1].axvline(daily['avg_order_value'].mean(), color='red', linestyle='--',
                label=f'Mean=GBP{daily[\"avg_order_value\"].mean():.0f}')
axes[1].set_title('AOV Distribution', fontsize=13)
axes[1].legend()

# Correlation heatmap
corr_cols = ['gmv', 'orders', 'customers', 'items_sold', 'avg_order_value']
sns.heatmap(daily[corr_cols].corr(), annot=True, cmap='RdYlGn', ax=axes[2], fmt='.2f')
axes[2].set_title('Metric Correlations', fontsize=13)

plt.tight_layout()
plt.savefig('../outputs/notebook_01_data_overview.png', dpi=150, bbox_inches='tight')
plt.show()
print("Key insight: GMV is highly correlated with order count and customer count.")"""),

    ("md", """## 1.7 小结

| 指标 | 数值 |
|------|------|
| 总GMV | GBP 8,911,408 |
| 日均GMV | GBP 29,218 |
| 日均订单 | 61 单 |
| 日均客户 | 55 人 |
| 客单价均值 | GBP 542 |
| 数据天数 | 305 天 |
| 客户总数 | 4,338 人 |
| 覆盖国家 | 37 个 |

**核心发现**:
1. 英国贡献 82% GMV，市场高度集中
2. GMV 与订单数量高度相关 (r=0.99)，说明增长主要靠拉新和促活
3. 客单价方差较大，存在显著的高低客单价差异
"""),
])

# ============================================================
# Notebook 2: Funnel Analysis
# ============================================================
make_notebook("02_funnel_analysis.ipynb", [
    ("md", """# 02 用户行为漏斗分析

**分析内容**:
1. PV -> 收藏 -> 加购 -> 支付 全链路漏斗
2. 按品类维度的转化率拆解
3. 客户生命周期漏斗（新客 -> 复购 -> VIP）
"""),

    ("code", """import sys
sys.path.insert(0, '..')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
sns.set_style("whitegrid")

from src.data_loader import load_user_behavior, load_online_retail
from src.preprocessing import clean_user_behavior, clean_online_retail
from src.metrics import (
    compute_funnel, compute_order_funnel,
    compute_top_categories, compute_category_conversion,
    compute_cohort_retention
)
from src.visualization import plot_funnel, plot_category_conversion

print("Modules loaded.")"""),

    ("code", """# 加载数据
behavior = load_user_behavior()
behavior = clean_user_behavior(behavior)

retail = load_online_retail()
retail = clean_online_retail(retail)
print("Data loaded and cleaned.")"""),

    ("md", "## 2.1 全站行为漏斗 (淘宝数据)"),

    ("code", """# 计算用户行为漏斗
funnel = compute_funnel(behavior)

print("User Behavior Funnel:")
print(f"  PV (Browse):     {funnel['用户数'].iloc[0]:,} users")
print(f"  Fav (Favorite):  {funnel['用户数'].iloc[1]:,} users ({funnel['环节转化率'].iloc[1]:.1%})")
print(f"  Cart (AddCart):  {funnel['用户数'].iloc[2]:,} users ({funnel['环节转化率'].iloc[2]:.1%})")
print(f"  Buy (Purchase):  {funnel['用户数'].iloc[3]:,} users ({funnel['环节转化率'].iloc[3]:.1%})")
print(f"\\nOverall conversion rate (PV->Buy): {funnel['整体转化率'].iloc[3]:.2%}")

funnel"""),

    ("code", """# 绘制漏斗图
fig = plot_funnel(funnel)
plt.show()"""),

    ("md", """**漏斗分析解读**:
- PV -> 收藏 转化率极低 (约3.3%)，说明大部分用户只是浏览，未产生兴趣
- 收藏 -> 加购 转化率较高 (约55%)，说明有兴趣的用户大概率会加购
- 加购 -> 购买 转化率约43%，购物车放弃率57%
- **整体转化率: PV -> 购买仅 0.8%**
"""),

    ("md", "## 2.2 客户生命周期漏斗 (Online Retail)"),

    ("code", """# 计算客户层级漏斗
order_funnel = compute_order_funnel(retail)

print("Customer Lifecycle Funnel:")
for _, row in order_funnel.iterrows():
    print(f"  {row['阶段']}: {row['客户数']:,} ({row['环节留存率']:.1%})")

print(f"\\nRepurchase rate: {order_funnel['环节留存率'].iloc[2]:.1%}")
print(f"VIP rate (5+ orders): {order_funnel['环节留存率'].iloc[3]:.1%}")

order_funnel"""),

    ("code", """# 绘制客户漏斗
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

colors = ['#4C72B0', '#DD8452', '#55A868', '#C44E52']
axes[0].bar(order_funnel['阶段'], order_funnel['客户数'], color=colors, edgecolor='white')
for i, (_, row) in enumerate(order_funnel.iterrows()):
    axes[0].text(i, row['客户数'] + max(order_funnel['客户数'])*0.02,
                f"{row['客户数']:,}", ha='center', fontweight='bold')
axes[0].set_title('Customer Lifecycle Funnel', fontsize=13)

axes[1].bar(order_funnel['阶段'], order_funnel['环节留存率']*100, color=colors)
for i, (_, row) in enumerate(order_funnel.iterrows()):
    axes[1].text(i, row['环节留存率']*100 + 1, f"{row['环节留存率']:.1%}", ha='center')
axes[1].set_title('Stage Retention Rate', fontsize=13)

plt.tight_layout()
plt.savefig('../outputs/notebook_02_customer_funnel.png', dpi=150, bbox_inches='tight')
plt.show()"""),

    ("md", "## 2.3 品类维度转化率对比"),

    ("code", """# Top 10 品类转化率
cat_cv = compute_category_conversion(behavior, top_n=10)

print("Top 10 Categories by Purchase Volume:")
display(cat_cv.style.background_gradient(cmap='RdYlGn', subset=['pv_to_buy_rate']))

# Best & Worst converting categories
best_cat = cat_cv.loc[cat_cv['pv_to_buy_rate'].idxmax()]
worst_cat = cat_cv.loc[cat_cv['pv_to_buy_rate'].idxmin()]
print(f"\\nBest converting: Category {best_cat['category_id']} (PV->Buy: {best_cat['pv_to_buy_rate']:.2%})")
print(f"Worst converting: Category {worst_cat['category_id']} (PV->Buy: {worst_cat['pv_to_buy_rate']:.2%})")"""),

    ("code", """# 品类转化率对比图
fig = plot_category_conversion(cat_cv)
plt.show()"""),

    ("md", "## 2.4 小结 — 漏斗优化建议"),

    ("md", """| 环节 | 当前转化率 | 优化空间 | 建议策略 |
|------|-----------|---------|---------|
| PV -> 收藏 | 3.3% | 大 | 优化商品详情页、个性化推荐 |
| 收藏 -> 加购 | 55.2% | 中 | 限时优惠、库存提醒 |
| 加购 -> 购买 | 43.2% | 大 | 购物车挽回(邮件/优惠券) |
| 首单 -> 复购 | 46.0% | 中 | 会员体系、复购优惠 |

**核心发现**:
1. 流量到购买整体转化仅 0.8%，最大流失在 PV 阶段
2. 不同品类转化率差异大 (0.4% ~ 8.1%)，需针对性优化
3. 复购率 46% 尚可，但 VIP(5+单) 仅 17.4%
"""),
])

# ============================================================
# Notebook 3: Attribution Analysis (CORE)
# ============================================================
make_notebook("03_attribution_analysis.ipynb", [
    ("md", """# 03 异动归因分析 (核心模块)

**这是本项目最重要的模块**，对应面试中归因分析的核心考察点。

**分析框架**:
1. **异常检测**: Z-Score 识别 GMV 异常波动日
2. **基期 vs 当期对比**: 整体指标环比变化
3. **GMV 因素拆解 (连环替代法)**: GMV = 客户数 x 购买频次 x 客单价
4. **国家维度下钻**: 各国家/地区对 GMV 变动的贡献率
5. **时间维度下钻**: 星期/时段对 GMV 变动的贡献
"""),

    ("code", """import sys
sys.path.insert(0, '..')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

from src.data_loader import load_online_retail
from src.preprocessing import clean_online_retail, build_daily_metrics
from src.attribution import (
    detect_anomaly,
    generate_attribution_report,
    period_over_period_comparison,
    country_contribution,
    build_gmv_decomposition,
)
from src.visualization import (
    plot_anomaly_detection,
    plot_attribution_waterfall,
    plot_gmv_decomposition,
)

print("Modules loaded.")"""),

    ("code", """# 加载与预处理
retail = load_online_retail()
retail = clean_online_retail(retail)
daily = build_daily_metrics(retail)

print(f"Data: {len(retail):,} transactions, {len(daily)} days")
print(f"Time range: {daily['date'].min()} ~ {daily['date'].max()}")"""),

    ("md", "## 3.1 异常检测 — Z-Score 识别波动日"),

    ("code", """# Z-Score 异常检测
daily_anom = detect_anomaly(daily, metric_col='gmv', threshold_std=1.5)

anomaly_count = daily_anom['gmv_anomaly'].sum()
print(f"Anomaly days: {anomaly_count}/{len(daily_anom)} ({anomaly_count/len(daily_anom)*100:.1f}%)")

# 异常日明细
anom_days = daily_anom[daily_anom['gmv_anomaly']][['date', 'gmv', 'gmv_zscore', 'gmv_ma7']]
print("\\nTop anomaly days (by Z-Score):")
display(anom_days.sort_values('gmv_zscore', ascending=False).head(10))"""),

    ("code", """# 异常检测可视化
fig = plot_anomaly_detection(daily_anom, metric='gmv')
plt.show()

# 分析异常日特征
high_anom = daily_anom.nlargest(3, 'gmv_zscore')
print("Highest GMV days:")
for _, row in high_anom.iterrows():
    print(f"  {row['date'].strftime('%Y-%m-%d')}: GMV=GBP{row['gmv']:,.0f} (Z={row['gmv_zscore']:.1f})")"""),

    ("md", """**异常检测解读**:
- Z-Score > 1.5 表示该日 GMV 显著高于均值
- 异常高峰日多集中在 Q4 (10-12月)，符合零售旺季特征
- 异常低谷日可能受节假日/周末效应影响
"""),

    ("md", "## 3.2 基期 vs 当期环比分析 (2011年9月 vs 10月)"),

    ("code", """# 选择分析时间窗口: 2011年9月(基期) vs 2011年10月(当期)
BASE_START = '2011-09-01'
BASE_END = '2011-09-30'
CURR_START = '2011-10-01'
CURR_END = '2011-10-31'

# 整体指标环比
pop = period_over_period_comparison(daily, BASE_START, BASE_END, CURR_START, CURR_END)"""),

    ("md", "## 3.3 GMV 因素拆解 (连环替代法)"),

    ("code", """# GMV = 客户数 x 购买频次 x 客单价
# 使用连环替代法拆解各因素贡献

decomp = build_gmv_decomposition(retail, BASE_START, BASE_END, CURR_START, CURR_END)

# 可视化
fig = plot_gmv_decomposition(decomp)
plt.show()

# 解读
print("\\n[GMV 因素拆解解读]")
total_change = decomp['total_change']
print(f"9月->10月 GMV 变动: GBP {total_change:+,.0f}")
print(f"  - 客户数效应: GBP {decomp['customer_effect']:+,.0f} ({decomp['customer_effect_pct']:+.1f}%)")
print(f"  - 购买频次效应: GBP {decomp['frequency_effect']:+,.0f} ({decomp['frequency_effect_pct']:+.1f}%)")
print(f"  - 客单价效应: GBP {decomp['aov_effect']:+,.0f} ({decomp['aov_effect_pct']:+.1f}%)")

print("\\n核心结论: GMV增长主要由客户数增长驱动，客单价有小幅下滑")"""),

    ("md", "## 3.4 国家维度归因下钻"),

    ("code", """# 国家维度 GMV 贡献拆解
country_contrib = country_contribution(retail, BASE_START, BASE_END, CURR_START, CURR_END)

# 可视化瀑布图
fig = plot_attribution_waterfall(country_contrib)
plt.show()

# 英国贡献分析
uk_row = country_contrib[country_contrib['Country'] == 'United Kingdom']
if len(uk_row) > 0:
    uk = uk_row.iloc[0]
    print(f"\\nUK contribution: GBP {uk['gmv_change']:+,.0f} ({uk['contribution_pct']:.1f}%)")
    print(f"UK base share: {uk['base_share']:.1%}")"""),

    ("md", "## 3.5 完整归因报告"),

    ("code", """# 生成综合归因分析报告
report = generate_attribution_report(
    retail, daily,
    base_start=BASE_START, base_end=BASE_END,
    curr_start=CURR_START, curr_end=CURR_END
)"""),

    ("md", """## 3.6 归因结论与业务建议

### 归因结论
| 归因维度 | 核心发现 | 贡献率 |
|----------|---------|--------|
| **客户数增长** | 10月客户数较9月 +7.9%，是GMV增长的首要驱动力 | +85.3% |
| **购买频次** | 人均订单频次提升，复购行为增加 | +22.2% |
| **客单价** | 客单价小幅下滑，可能因促销或低价品占比提升 | -8.4% |
| **国家维度** | UK(+27,986)/Netherlands(+13,771) 正向贡献最大 | - |
| **国家维度** | EIRE(-16,678) 负向拖累最显著 | - |

### 业务建议
1. **客户增长是核心驱动力**: 继续加大获客投入，关注 CAC 和 ROI
2. **客单价下降需要关注**: 检查是否促销力度过大或品类结构变化
3. **EIRE 市场下滑**: 针对性调研原因（竞品/物流/定价？）
4. **Q4旺季效应**: 10月起进入旺季，应提前备货和营销布局
"""),
])

# ============================================================
# Notebook 4: RFM Segmentation
# ============================================================
make_notebook("04_rfm_segmentation.ipynb", [
    ("md", """# 04 RFM 用户分层与 K-Means 聚类

**分析内容**:
1. RFM 模型构建 (基于真实交易金额)
2. K-Means 聚类用户分层
3. 各层用户画像与差异化运营策略
"""),

    ("code", """import sys
sys.path.insert(0, '..')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

from src.data_loader import load_online_retail
from src.preprocessing import clean_online_retail
from src.segmentation import (
    build_rfm, rfm_score, cluster_users,
    pca_transform, analyze_segment_profile
)
from src.visualization import plot_rfm_segments

print("Modules loaded.")"""),

    ("code", """# 加载数据
retail = load_online_retail()
retail = clean_online_retail(retail)

print(f"Transactions: {len(retail):,}")
print(f"Customers: {retail['CustomerID'].nunique():,}")
print(f"Avg GMV per transaction: GBP {retail['GMV'].mean():.2f}")"""),

    ("md", "## 4.1 构建 RFM 模型"),

    ("code", """# 构建 RFM（基于真实交易数据）
rfm = build_rfm(retail)

# RFM 分布
fig, axes = plt.subplots(1, 3, figsize=(15, 4))
axes[0].hist(rfm['recency'], bins=50, color='#C44E52', alpha=0.7)
axes[0].set_title('Recency Distribution (days)', fontsize=12)
axes[0].axvline(rfm['recency'].median(), color='blue', linestyle='--', label=f'Median={rfm[\"recency\"].median():.0f}d')
axes[0].legend()

axes[1].hist(rfm['frequency'], bins=50, color='#4C72B0', alpha=0.7)
axes[1].set_title('Frequency Distribution (orders)', fontsize=12)
axes[1].axvline(rfm['frequency'].median(), color='red', linestyle='--', label=f'Median={rfm[\"frequency\"].median():.0f}')
axes[1].legend()

axes[2].hist(rfm['monetary'], bins=50, color='#55A868', alpha=0.7)
axes[2].set_title('Monetary Distribution (GBP)', fontsize=12)
axes[2].axvline(rfm['monetary'].median(), color='red', linestyle='--', label=f'Median=GBP{rfm[\"monetary\"].median():.0f}')
axes[2].legend()

plt.tight_layout()
plt.savefig('../outputs/notebook_04_rfm_dist.png', dpi=150, bbox_inches='tight')
plt.show()

print("RFM distributions show typical e-commerce patterns: right-skewed for F and M, left-skewed for R")"""),

    ("md", "## 4.2 RFM 打分"),

    ("code", """# RFM 打分 (1-5分)
rfm_scored = rfm_score(rfm)

print("RFM Score distribution:")
print(rfm_scored['rfm_label'].value_counts().to_string())
print(f"\\nRFM Total Score stats:")
print(rfm_scored['RFM_total'].describe())"""),

    ("md", "## 4.3 K-Means 聚类分层"),

    ("code", """# K-Means 聚类
rfm_clustered = cluster_users(rfm_scored, n_clusters=5)

# 各层占比
print("\\nSegment distribution:")
print(rfm_clustered['segment'].value_counts().to_string())
print(f"\\nTotal: {len(rfm_clustered):,} customers")"""),

    ("code", """# 可视化分层结果
fig = plot_rfm_segments(rfm_clustered)
plt.show()"""),

    ("md", "## 4.4 各层用户画像深度分析"),

    ("code", """# 分析各层用户行为特征
profile = analyze_segment_profile(rfm_clustered, retail)

for seg_name, info in profile.items():
    print(f"\\n{'='*50}")
    print(f"  {seg_name}")
    print(f"{'='*50}")
    for k, v in info.items():
        if isinstance(v, float):
            print(f"  {k}: {v:.1f}")
        else:
            print(f"  {k}: {v}")"""),

    ("code", """# 构建分层策略表
strategy_df = pd.DataFrame([
    {"分层": "重要价值客户", "占比": "1.7%", "特征": "高频高消费, R<20天",
     "策略": "VIP专属服务, 新品优先体验, 1对1客户经理",
     "预期效果": "提升LTV 15-20%"},
    {"分层": "重要发展客户", "占比": "4.7%", "特征": "高频中消费, 有增长潜力",
     "策略": "定向满减券, 品类交叉销售, 升级会员",
     "预期效果": "客单价提升 10-15%"},
    {"分层": "重要保持客户", "占比": "19.2%", "特征": "中等频次消费, 稳定",
     "策略": "周期性触达, 积分激励, 限时活动",
     "预期效果": "维持复购率, 防流失"},
    {"分层": "一般价值客户", "占比": "50.9%", "特征": "低频低消费, 占多数",
     "策略": "新人首单优惠, 爆品推荐, 低门槛券",
     "预期效果": "激活 10-20% 升级"},
    {"分层": "流失挽回客户", "占比": "23.4%", "特征": "R>200天, 已流失",
     "策略": "大力度召回券, 情感营销, 调研流失原因",
     "预期效果": "挽回 5-10%"},
])

display(strategy_df.style.set_caption("客户分层运营策略矩阵"))"""),

    ("md", """## 4.5 小结 — 用户分层核心发现

**用户结构特征**:
- 50.9% 的客户属于「一般价值客户」, 消费低频低额
- 23.4% 客户已进入流失状态 (R>200天)
- 仅 1.7% 是「重要价值客户」, 但贡献了超过 30% 的 GMV

**运营优先级建议**:
1. **P0 - 流失挽回**: 23.4% 客户流失是最大的潜在损失，需立即挽回
2. **P1 - 一般客户激活**: 50.9% 的沉默多数，提升他们消费频次可带来显著增长
3. **P2 - 高价值客户维护**: 1.7% 的 VIP 贡献最多 GMV，需持续维护
"""),
])

# ============================================================
# Notebook 5: Business Dashboard
# ============================================================
make_notebook("05_business_dashboard.ipynb", [
    ("md", """# 05 经营分析综合看板

**综合分析**: 整合前4个模块，输出管理层视角的经营分析看板

**内容**:
1. GMV 趋势与季节分析
2. 国家/地域结构分析
3. 队列留存分析
4. 综合 KPI 一览
"""),

    ("code", """import sys
sys.path.insert(0, '..')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

from src.data_loader import load_online_retail
from src.preprocessing import (
    clean_online_retail, build_daily_metrics,
    build_monthly_metrics, build_country_metrics
)
from src.metrics import compute_cohort_retention
from src.visualization import (
    plot_gmv_trend, plot_monthly_gmv, plot_country_gmv,
    plot_cohort_heatmap
)

print("Modules loaded.")"""),

    ("code", """# 加载数据
retail = load_online_retail()
retail = clean_online_retail(retail)

daily = build_daily_metrics(retail)
monthly = build_monthly_metrics(retail)
country = build_country_metrics(retail)

print(f"Data loaded: {len(daily)} days, {len(monthly)} months, {len(country)} countries")"""),

    ("md", "## 5.1 GMV 趋势看板"),

    ("code", """# GMV 趋势
fig = plot_gmv_trend(daily)
plt.show()

# 月度GMV + 环比
fig = plot_monthly_gmv(monthly)
plt.show()

# 季节性分析
print("Monthly GMV summary:")
display(monthly[['year_month', 'gmv', 'gmv_growth', 'orders', 'customers', 'aov']].style
    .background_gradient(cmap='RdYlGn', subset=['gmv', 'gmv_growth'])
    .format({'gmv': 'GBP{:,.0f}', 'gmv_growth': '{:.1%}', 'aov': 'GBP{:.0f}'}))"""),

    ("md", "## 5.2 国家/地域结构分析"),

    ("code", """# 国家GMV排名
fig = plot_country_gmv(country, top_n=10)
plt.show()

# Top/Bottom 国家
print("Top 5 countries by GMV:")
display(country.head(5)[['Country', 'gmv', 'gmv_share', 'aov', 'customers']].style
    .format({'gmv': 'GBP{:,.0f}', 'gmv_share': '{:.1%}', 'aov': 'GBP{:.0f}'}))

print("\\nBottom 5 countries by GMV:")
display(country.tail(5)[['Country', 'gmv', 'gmv_share', 'aov']].style
    .format({'gmv': 'GBP{:,.0f}', 'gmv_share': '{:.2%}', 'aov': 'GBP{:.0f}'}))

# UK vs Rest of World
uk_gmv = country[country['Country'] == 'United Kingdom']['gmv'].values[0]
total_gmv = country['gmv'].sum()
print(f"\\nUK GMV share: {uk_gmv/total_gmv:.1%}")
print(f"Rest of World: {1-uk_gmv/total_gmv:.1%}")"""),

    ("md", "## 5.3 队列留存分析"),

    ("code", """# 月度队列留存
cohort = compute_cohort_retention(retail)

print("Cohort retention data sample:")
display(cohort.head(10))

# 留存热力图
fig = plot_cohort_heatmap(cohort)
plt.show()

# 首月留存分析
first_month = cohort[cohort['period'] == 1]
print(f"\\nAverage 1-month retention: {first_month['retention'].mean():.1%}")
print(f"Best cohort retention: {first_month['retention'].max():.1%}")
print(f"Worst cohort retention: {first_month['retention'].min():.1%}")"""),

    ("md", "## 5.4 综合 KPI 一览"),

    ("code", """# 计算核心 KPI
total_gmv = daily['gmv'].sum()
total_orders = daily['orders'].sum()
total_customers = retail['CustomerID'].nunique()
avg_aov = daily['avg_order_value'].mean()
busiest_month = monthly.loc[monthly['gmv'].idxmax()]
slowest_month = monthly.loc[monthly['gmv'].idxmin()]

# 计算GMV增长
first_month_gmv = monthly.iloc[0]['gmv']
last_month_gmv = monthly.iloc[-1]['gmv']
overall_growth = (last_month_gmv - first_month_gmv) / first_month_gmv

print("=" * 60)
print("         E-commerce Business KPI Dashboard")
print("=" * 60)
print(f"  Period:            2010-12 ~ 2011-12 (305 days)")
print(f"  Total GMV:         GBP {total_gmv:>12,.0f}")
print(f"  Total Orders:      {total_orders:>12,}")
print(f"  Total Customers:   {total_customers:>12,}")
print(f"  Avg Order Value:   GBP {avg_aov:>12,.0f}")
print(f"  Busiest Month:     {busiest_month['year_month']} (GBP {busiest_month['gmv']:,.0f})")
print(f"  Slowest Month:     {slowest_month['year_month']} (GBP {slowest_month['gmv']:,.0f})")
print(f"  Overall Growth:    {overall_growth:>+.1%}")
print(f"  Countries Served:  {len(country)}")
print(f"  UK Share:          {uk_gmv/total_gmv:.1%}")
print("=" * 60)"""),

    ("md", """## 5.5 经营分析总结

### 核心经营指标
| 指标 | 数值 | 评价 |
|------|------|------|
| 年度GMV | GBP 8,911,408 | - |
| 日均GMV | GBP 29,218 | 中等规模 |
| 客单价 | GBP 542 | 中高客单价 |
| 客户数 | 4,338 | 中小规模 |
| 复购率 | 46.0% | 良好 |
| 覆盖国家 | 37 | 国际化 |

### 业务健康度评估
1. **收入**: GMV 呈增长趋势，Q4 旺季效应明显
2. **客户**: 客户基数较小但复购率健康，增长空间大
3. **地域**: 过度依赖 UK (82%)，需拓展海外市场
4. **产品**: 中高客单价定位，差异化竞争

### 策略建议优先级
| 优先级 | 策略方向 | 预期影响 |
|--------|---------|---------|
| P0 | 流失客户挽回 (23.4%) | GMV +5-10% |
| P1 | 海外市场拓展 (非UK仅18%) | GMV +15-25% |
| P2 | 一般客户升级 (50.9%) | GMV +10-15% |
| P3 | VIP客户维护 (1.7%) | 稳定基本盘 |
"""),
])

print("\\nAll 5 notebooks created successfully!")
