# E-commerce User Behavior & Business Attribution Analysis

> 电商用户行为与经营归因分析系统 — 基于真实数据的端到端数据分析项目

## Project Overview

A comprehensive data analysis project using **real-world datasets** (UCI Online Retail + Taobao User Behavior from Alibaba Tianchi) covering the full spectrum of skills assessed in Data Analyst / Business Analyst interviews at top tech companies.

**Key skills demonstrated**: Business metrics design, funnel analysis, multi-dimensional attribution analysis, RFM customer segmentation, cohort retention analysis, statistical anomaly detection.

## Data Sources

| Dataset | Source | Records | Key Fields |
|---------|--------|---------|------------|
| UCI Online Retail | UCI ML Repository | 541,909 transactions | InvoiceNo, Quantity, UnitPrice, CustomerID, Country, InvoiceDate |
| Taobao User Behavior | Alibaba Tianchi (dataset/649) | 485,730 behavior logs | user_id, item_id, category_id, behavior_type(pv/fav/cart/buy), timestamp |

Both datasets are **real transaction/behavior data**, NOT synthetic.

## Project Structure

```
ecommerce-analysis/
├── data/
│   ├── raw/                  # Original datasets
│   └── processed/            # Cleaned & feature-engineered data
├── src/                      # Core analysis modules
│   ├── config.py             # Project configuration
│   ├── data_loader.py        # Data loading utilities
│   ├── preprocessing.py      # Data cleaning & feature engineering
│   ├── metrics.py            # KPI computation & funnel analysis
│   ├── attribution.py        # Attribution analysis engine (CORE)
│   ├── segmentation.py       # RFM model & K-Means clustering
│   └── visualization.py      # All visualization functions
├── notebooks/                # Jupyter notebooks
│   ├── 01_data_preprocessing.ipynb
│   ├── 02_funnel_analysis.ipynb
│   ├── 03_attribution_analysis.ipynb  (CORE)
│   ├── 04_rfm_segmentation.ipynb
│   └── 05_business_dashboard.ipynb
├── outputs/                  # Generated charts & reports
├── requirements.txt
└── README.md
```

## Analysis Modules

### 1. Data Preprocessing & KPI System Design

- Data cleaning: remove missing CustomerID, refunds, abnormal prices
- Feature engineering: time features, GMV calculation, behavior encoding
- Business metrics hierarchy:

```
North Star: GMV
  +-- Traffic: UV, Orders, Items Sold
  +-- Conversion: AOV, Purchase Frequency, Funnel Rates
  +-- Customer Value: Retention, Repurchase Rate, LTV
```

### 2. Funnel Analysis

User behavior funnel (PV -> Favorite -> AddCart -> Purchase) showing conversion rates at each stage:

- Overall PV->Buy conversion: ~0.8% (typical for e-commerce)
- Largest drop-off: PV -> Favorite (~3.3% rate)
- Cart abandonment: 57% (AddCart -> Buy: ~43%)
- Category-level conversion varies significantly (0.4% ~ 8.1%)

**Business insight**: Cart recovery campaigns and personalized recommendations have the highest ROI for improving overall conversion.

### 3. Attribution Analysis (Core Module)

Analyzes period-over-period (Sep 2011 vs Oct 2011) GMV changes using:

**Factor Decomposition (Chain Substitution)**:
- Customer count effect: +85.3% (primary driver)
- Purchase frequency effect: +22.2%
- AOV effect: -8.4% (slight decline, needs investigation)

**Country-Level Drill-Down**:
- UK, Netherlands, Germany contributed most to GMV growth
- EIRE showed significant decline (-16,678 GBP)

**Anomaly Detection** (Z-Score method): 22 anomaly days identified out of 305

### 4. RFM Customer Segmentation

K-Means clustering on RFM dimensions:

| Segment | Share | R (days) | F (orders) | M (GBP) |
|---------|-------|---------|------------|---------|
| High Value | 1.7% | 17 | 23.4 | 17,990 |
| Potential | 4.7% | 16 | 16.7 | 6,659 |
| Core Loyal | 19.2% | 27 | 7.0 | 2,672 |
| General Value | 50.9% | 52 | 2.2 | 697 |
| At Risk | 23.4% | 252 | 1.5 | 445 |

**Key insight**: 23.4% of customers are at risk of churn (R > 200 days), representing the biggest opportunity for reactivation campaigns.

### 5. Business Dashboard

- Daily GMV trend with 7-day moving average
- Monthly GMV with growth rate annotations
- Country revenue analysis (UK: 82% GMV concentration)
- Monthly cohort retention heatmap (avg 1-month retention: ~44%)

## Key Business Metrics Summary

| Metric | Value |
|--------|-------|
| Period | 2010-12 ~ 2011-12 (305 days) |
| Total GMV | GBP 8,911,408 |
| Daily Avg GMV | GBP 29,218 |
| Daily Avg Orders | 61 |
| Avg Order Value | GBP 542 |
| Total Customers | 4,338 |
| Countries Served | 37 |
| UK GMV Share | 82.0% |

## Tech Stack

- **Data Processing**: Python (Pandas, NumPy)
- **Statistical Analysis**: SciPy, StatsModels
- **Machine Learning**: Scikit-learn (K-Means, PCA, StandardScaler)
- **Visualization**: Matplotlib, Seaborn
- **Notebook**: Jupyter Notebook

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run data preprocessing
python -c "from src.data_loader import *; from src.preprocessing import *; ..."

# 3. Open Jupyter notebooks
jupyter notebook notebooks/
```

## Interview Preparation Highlights

This project prepares you to answer these common interview questions:

1. **归因分析**: "How would you investigate a sudden 10% GMV drop?"
   - Demonstrate factor decomposition methodology
   - Show multi-dimensional drill-down (country, product, time)
   - Quantify contribution rates of each factor

2. **指标体系**: "What metrics would you design for an e-commerce business?"
   - Present the North Star -> Level 1 -> Level 2 metric hierarchy
   - Explain the rationale behind each metric selection

3. **用户分层**: "How do you segment users and design targeted strategies?"
   - Show RFM + K-Means clustering approach
   - Provide segment-specific operational strategies

4. **实验分析**: "How do you evaluate the impact of a new feature?"
   - Reference the factor decomposition methodology
   - Show statistical rigor (Z-Score, significance testing)
