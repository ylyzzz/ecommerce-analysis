"""项目配置"""

import os

# 路径配置
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_RAW = os.path.join(PROJECT_ROOT, "data", "raw")
DATA_PROCESSED = os.path.join(PROJECT_ROOT, "data", "processed")
OUTPUTS = os.path.join(PROJECT_ROOT, "outputs")

# === 数据集 1: UCI Online Retail (主营分析数据) ===
ONLINE_RETAIL_FILE = os.path.join(DATA_RAW, "Online Retail.xlsx")

# === 数据集 2: 淘宝用户行为 (用户行为漏斗数据) ===
USER_BEHAVIOR_FILE = os.path.join(DATA_RAW, "UserBehavior.csv")
RAW_COLUMNS = ["user_id", "item_id", "category_id", "behavior_type", "timestamp"]

# 行为类型映射
BEHAVIOR_MAP = {"pv": 1, "fav": 2, "cart": 3, "buy": 4}
BEHAVIOR_LABELS = {1: "浏览", 2: "收藏", 3: "加购", 4: "支付"}

# 漏斗环节
FUNNEL_STAGES = ["pv", "fav", "cart", "buy"]
FUNNEL_LABELS = ["浏览(PV)", "收藏(Fav)", "加购(Cart)", "支付(Buy)"]

# 处理后数据文件
RETAIL_CLEAN_FILE = os.path.join(DATA_PROCESSED, "online_retail_clean.parquet")
BEHAVIOR_CLEAN_FILE = os.path.join(DATA_PROCESSED, "user_behavior_clean.parquet")
DAILY_METRICS_FILE = os.path.join(DATA_PROCESSED, "daily_metrics.csv")
COUNTRY_METRICS_FILE = os.path.join(DATA_PROCESSED, "country_metrics.csv")
USER_RFM_FILE = os.path.join(DATA_PROCESSED, "user_rfm.csv")

# 随机种子
RANDOM_SEED = 42

# 归因分析配置
ANOMALY_THRESHOLD_STD = 1.5

# RFM 配置
RFM_K_CLUSTERS = 5

os.makedirs(DATA_PROCESSED, exist_ok=True)
os.makedirs(OUTPUTS, exist_ok=True)
