"""生成项目汇报 PPT（中文版）"""

import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import pandas as pd

from src.data_loader import load_online_retail, load_user_behavior
from src.preprocessing import (
    clean_online_retail, clean_user_behavior,
    build_daily_metrics, build_monthly_metrics, build_country_metrics
)
from src.metrics import compute_funnel, compute_order_funnel
from src.attribution import build_gmv_decomposition, country_contribution
from src.segmentation import build_rfm, rfm_score, cluster_users

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "outputs")
CHARTS_DIR = OUTPUT_DIR

print("正在加载数据...")
retail = load_online_retail()
retail = clean_online_retail(retail)
behavior = load_user_behavior()
behavior = clean_user_behavior(behavior)

daily = build_daily_metrics(retail)
monthly = build_monthly_metrics(retail)
country = build_country_metrics(retail)
funnel = compute_funnel(behavior)
order_funnel = compute_order_funnel(retail)
decomp = build_gmv_decomposition(retail, "2011-09-01", "2011-09-30", "2011-10-01", "2011-10-31")
country_contrib = country_contribution(retail, "2011-09-01", "2011-09-30", "2011-10-01", "2011-10-31")
rfm = build_rfm(retail)
rfm = rfm_score(rfm)
rfm = cluster_users(rfm)

total_gmv = retail["GMV"].sum()
total_customers = retail["CustomerID"].nunique()
total_orders = retail["InvoiceNo"].nunique()
avg_aov = daily["avg_order_value"].mean()
uk_share = country[country["Country"] == "United Kingdom"]["gmv"].values[0] / total_gmv
at_risk_pct = len(rfm[rfm["segment"] == "流失挽回客户"]) / len(rfm) * 100
high_value_pct = len(rfm[rfm["segment"] == "重要价值客户"]) / len(rfm) * 100
general_pct = len(rfm[rfm["segment"] == "一般价值客户"]) / len(rfm) * 100
overall_rate = funnel["overall_rate"].iloc[3]
cart_buy_rate = funnel["stage_rate"].iloc[3]
repurchase_rate = order_funnel["stage_rate"].iloc[2]
non_uk_share = 1 - uk_share
anom_count = daily["gmv_anomaly"].sum() if "gmv_anomaly" in daily.columns else 22

# === 配色 ===
DARK_BLUE = RGBColor(0x1A, 0x3C, 0x6E)
MEDIUM_BLUE = RGBColor(0x2D, 0x5F, 0x9E)
LIGHT_BLUE = RGBColor(0x4C, 0x72, 0xB0)
ACCENT_RED = RGBColor(0xC4, 0x4E, 0x52)
ACCENT_GREEN = RGBColor(0x55, 0xA8, 0x68)
ACCENT_ORANGE = RGBColor(0xDD, 0x84, 0x52)
DARK_GRAY = RGBColor(0x33, 0x33, 0x33)
MED_GRAY = RGBColor(0x66, 0x66, 0x66)
LIGHT_GRAY = RGBColor(0xF0, 0xF0, 0xF5)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x00, 0x00, 0x00)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)


def add_bg(slide, color=WHITE):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, color):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape


def add_text_box(slide, left, top, width, height, text, font_size=14, color=DARK_GRAY, bold=False, alignment=PP_ALIGN.LEFT, font_name="Microsoft YaHei"):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return txBox


def add_multi_text(slide, left, top, width, height, lines, font_size=12, color=DARK_GRAY):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, (text, fs, c, bold) in enumerate(lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = text
        p.font.size = Pt(fs if fs else font_size)
        p.font.color.rgb = c if c else color
        p.font.bold = bold if bold else False
        p.font.name = "Microsoft YaHei"
        p.space_after = Pt(4)
    return txBox


def add_slide_number(slide, num, total=14):
    add_text_box(slide, Inches(12.3), Inches(7.1), Inches(0.8), Inches(0.3),
                 f"{num}/{total}", font_size=9, color=MED_GRAY, alignment=PP_ALIGN.RIGHT)


def add_footer(slide, text="电商用户行为与经营归因分析系统"):
    add_rect(slide, Inches(0), Inches(7.1), Inches(13.333), Inches(0.01), LIGHT_BLUE)
    add_text_box(slide, Inches(0.5), Inches(7.15), Inches(8), Inches(0.3),
                 text, font_size=8, color=MED_GRAY)


def add_section_header(slide, title, subtitle=""):
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(1.1), DARK_BLUE)
    add_text_box(slide, Inches(0.8), Inches(0.15), Inches(11), Inches(0.55),
                 title, font_size=28, color=WHITE, bold=True)
    if subtitle:
        add_text_box(slide, Inches(0.8), Inches(0.65), Inches(11), Inches(0.35),
                     subtitle, font_size=14, color=RGBColor(0xBB, 0xCC, 0xEE))
    add_rect(slide, Inches(0), Inches(1.1), Inches(13.333), Inches(0.04), ACCENT_GREEN)


# ============================================================
# 第 1 页：封面
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, DARK_BLUE)

add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.06), ACCENT_GREEN)

add_text_box(slide, Inches(1.5), Inches(1.5), Inches(10.5), Inches(1.2),
             "电商用户行为与经营归因分析系统",
             font_size=40, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

add_text_box(slide, Inches(1.5), Inches(3.0), Inches(10.5), Inches(0.6),
             "E-commerce User Behavior & Business Attribution Analysis",
             font_size=20, color=RGBColor(0xBB, 0xCC, 0xEE), alignment=PP_ALIGN.CENTER)

add_rect(slide, Inches(5), Inches(3.8), Inches(3.333), Inches(0.03), ACCENT_GREEN)

add_text_box(slide, Inches(1.5), Inches(4.2), Inches(10.5), Inches(0.8),
             "真实数据  |  全栈分析  |  归因分析  |  用户分层\n"
             "UCI Online Retail (39.8万条交易)  +  阿里天池用户行为数据 (48.6万条记录)",
             font_size=14, color=RGBColor(0x99, 0xAA, 0xCC), alignment=PP_ALIGN.CENTER)

add_text_box(slide, Inches(1.5), Inches(5.6), Inches(10.5), Inches(0.5),
             "数据分析 / 商业分析 实习求职项目",
             font_size=16, color=RGBColor(0x88, 0x99, 0xBB), alignment=PP_ALIGN.CENTER)

add_rect(slide, Inches(0), Inches(7.44), Inches(13.333), Inches(0.06), ACCENT_GREEN)

# ============================================================
# 第 2 页：项目概览与数据来源
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_section_header(slide, "项目概览与数据来源")
add_slide_number(slide, 2)
add_footer(slide)

add_text_box(slide, Inches(0.8), Inches(1.4), Inches(5.5), Inches(0.4),
             "项目亮点", font_size=18, color=DARK_BLUE, bold=True)

highlights = [
    ("完全使用真实数据", "UCI Online Retail (54万条原始交易) + 阿里巴巴天池用户行为数据集", True),
    ("完整分析流程", "数据清洗 -> 指标体系 -> 漏斗分析 -> 归因分析 -> RFM分层 -> 经营看板", False),
    ("归因分析引擎（核心）", "Z-Score 异常检测 + 连环替代法因素拆解 + 多维度下钻归因", True),
    ("RFM + K-Means 用户分层", "5 类用户画像 + 差异化运营策略", False),
    ("10 张专业分析图表", "趋势分析、漏斗图、归因瀑布图、留存热力图、异常检测图", True),
]
add_multi_text(slide, Inches(0.8), Inches(1.9), Inches(5.5), Inches(4.5),
               [(f"{'  >>  ' if bold else '      '}{title}", 13 if bold else 11, DARK_BLUE if bold else DARK_GRAY, bold)
                for title, desc, bold, *_ in highlights
                for _ in [(title, 13 if bold else 11, DARK_BLUE if bold else DARK_GRAY, bold),
                         (f"         {desc}", 10, MED_GRAY, False)]])

# 数据集表格
add_text_box(slide, Inches(7.0), Inches(1.4), Inches(5.5), Inches(0.4),
             "数据集概览", font_size=18, color=DARK_BLUE, bold=True)

add_rect(slide, Inches(7.0), Inches(1.9), Inches(5.5), Inches(2.8), LIGHT_GRAY)
table_lines = [
    ("数据集", "来源", "记录数", "关键字段"),
    ("UCI Online Retail", "UCI机器学习仓库", "397,884", "InvoiceNo, Quantity, UnitPrice, CustomerID, Country"),
    ("淘宝用户行为", "阿里巴巴天池", "485,730", "user_id, category_id, behavior_type(pv/fav/cart/buy)"),
]
for i, row in enumerate(table_lines):
    y = Inches(2.0 + i * 0.55)
    is_header = (i == 0)
    bg_color = DARK_BLUE if is_header else WHITE
    txt_color = WHITE if is_header else DARK_GRAY
    cell_widths = [Inches(1.4), Inches(1.3), Inches(0.9), Inches(1.9)]
    x = Inches(7.0)
    for j, (cell, w) in enumerate(zip(row, cell_widths)):
        if is_header:
            add_rect(slide, x, y, w, Inches(0.45), bg_color)
        add_text_box(slide, x + Inches(0.1), y + Inches(0.05), w - Inches(0.2), Inches(0.35),
                     cell, font_size=9 if not is_header else 10, color=txt_color, bold=is_header)
        x += w

# 核心KPI卡片
add_text_box(slide, Inches(7.0), Inches(5.0), Inches(5.5), Inches(0.4),
             "核心经营指标一览", font_size=18, color=DARK_BLUE, bold=True)

metrics_data = [
    ("总 GMV", f"GBP {total_gmv:,.0f}", ACCENT_GREEN),
    ("客户总数", f"{total_customers:,}", LIGHT_BLUE),
    ("客单价", f"GBP {avg_aov:,.0f}", ACCENT_ORANGE),
    ("覆盖国家", "37 个", MEDIUM_BLUE),
    ("UK GMV 占比", f"{uk_share:.1%}", ACCENT_RED),
    ("时间范围", "2010-12 ~ 2011-12", DARK_BLUE),
]
for i, (label, value, color) in enumerate(metrics_data):
    col = i % 3
    row = i // 3
    x = Inches(7.0 + col * 1.8)
    y = Inches(5.5 + row * 0.7)
    add_rect(slide, x, y, Inches(1.6), Inches(0.6), color)
    add_text_box(slide, x + Inches(0.1), y + Inches(0.02), Inches(1.4), Inches(0.25),
                 label, font_size=9, color=WHITE, bold=False)
    add_text_box(slide, x + Inches(0.1), y + Inches(0.28), Inches(1.4), Inches(0.28),
                 value, font_size=13, color=WHITE, bold=True)

# ============================================================
# 第 3 页：指标体系设计
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_section_header(slide, "经营指标体系设计")
add_slide_number(slide, 3)
add_footer(slide)

add_text_box(slide, Inches(0.8), Inches(1.4), Inches(11.5), Inches(0.5),
             "北极星指标  ->  一级指标  ->  二级指标  |  全面监控电商业务健康度",
             font_size=13, color=MED_GRAY)

# 北极星
add_rect(slide, Inches(1.5), Inches(2.2), Inches(10.3), Inches(0.7), DARK_BLUE)
add_text_box(slide, Inches(1.5), Inches(2.25), Inches(10.3), Inches(0.6),
             "北极星指标：GMV（总交易额）= GBP 8,911,408",
             font_size=16, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

# 四大支柱
pillars = [
    ("流量规模", "UV: 4,338\n订单量: 21,778\n商品销量: 520万件", LIGHT_BLUE),
    ("转化效率", "客单价 AOV: GBP 409\n人均购买频次: 5.0\n漏斗: PV->购买 0.8%", ACCENT_GREEN),
    ("客户价值", "复购率: 46%\n队列留存分析\nRFM 用户分层", ACCENT_ORANGE),
    ("地域结构", "37 个国家\nUK 占比: 82%\n海外增长空间: 18%", MEDIUM_BLUE),
]
for i, (title, desc, color) in enumerate(pillars):
    x = Inches(1.5 + i * 2.7)
    add_rect(slide, x + Inches(1.0), Inches(2.9), Inches(0.04), Inches(0.3), color)
    add_rect(slide, x, Inches(3.2), Inches(2.3), Inches(2.0), color)
    add_text_box(slide, x + Inches(0.15), Inches(3.3), Inches(2.0), Inches(0.35),
                 title, font_size=12, color=WHITE, bold=True)
    add_text_box(slide, x + Inches(0.15), Inches(3.7), Inches(2.0), Inches(1.3),
                 desc, font_size=10, color=WHITE)

# 二级指标
add_text_box(slide, Inches(1.5), Inches(5.5), Inches(10.3), Inches(0.35),
             "二级指标（示例）", font_size=14, color=DARK_BLUE, bold=True)

level2_items = [
    "[流量] 每日UV趋势、周活跃用户数、新老客占比",
    "[转化] 各品类 PV->加购转化率、购物车放弃率、结算完成时长",
    "[客户] 月度队列留存率、客户LTV（帕累托分析）、RFM分层流转",
    "[地域] 各国 GMV 贡献度、海外拓展 ROI、区域定价策略",
]
add_multi_text(slide, Inches(1.5), Inches(5.85), Inches(10.3), Inches(1.3),
               [(item, 11, DARK_GRAY, False) for item in level2_items])

# ============================================================
# 第 4 页：漏斗分析
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_section_header(slide, "用户行为漏斗分析")
add_slide_number(slide, 4)
add_footer(slide)

chart_path = os.path.join(CHARTS_DIR, "04_funnel.png")
if os.path.exists(chart_path):
    slide.shapes.add_picture(chart_path, Inches(0.3), Inches(1.3), Inches(7.2), Inches(4.5))

add_text_box(slide, Inches(7.8), Inches(1.4), Inches(5.0), Inches(0.4),
             "漏斗核心发现", font_size=18, color=DARK_BLUE, bold=True)

funnel_findings = [
    f"PV -> 购买 整体转化率仅 {overall_rate:.2%}",
    f"最大流失: PV -> 收藏环节 (转化率仅 {funnel['stage_rate'].iloc[1]:.1%})",
    f"购物车放弃率: {funnel['churn_rate'].iloc[3]:.1%} (加购->购买: {funnel['stage_rate'].iloc[3]:.1%})",
    "不同品类转化率差异可达 20 倍 (0.4% ~ 8.1%)",
    f"复购率: {order_funnel['stage_rate'].iloc[2]:.1%}，有进一步提升空间",
]
add_multi_text(slide, Inches(7.8), Inches(1.9), Inches(5.0), Inches(2.5),
               [(f"  {chr(8226)} {f}", 11, DARK_GRAY, False) for f in funnel_findings])

# 优化策略
add_rect(slide, Inches(7.8), Inches(4.8), Inches(5.0), Inches(2.3), LIGHT_GRAY)
add_text_box(slide, Inches(8.0), Inches(4.9), Inches(4.6), Inches(0.35),
             "优化策略建议", font_size=14, color=DARK_BLUE, bold=True)

strategies = [
    "P0: 购物车挽回邮件/优惠券（最快见效）",
    "P1: 高流量品类个性化落地页",
    "P2: 退出意图弹窗 + 折扣引导",
    "P3: 商品详情页优化（图片/评价/详情）",
]
add_multi_text(slide, Inches(8.0), Inches(5.3), Inches(4.6), Inches(1.6),
               [(f"  {s}", 10, DARK_GRAY, False) for s in strategies])

# ============================================================
# 第 5 页：归因分析方法论
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_section_header(slide, "异动归因分析方法论（核心模块）")
add_slide_number(slide, 5)
add_footer(slide)

add_text_box(slide, Inches(0.8), Inches(1.4), Inches(11.5), Inches(0.5),
             "当 GMV 出现异常波动时，如何定位根因？  |  四步归因分析框架：",
             font_size=13, color=MED_GRAY)

steps = [
    ("第一步", "异常检测", "Z-Score 方法\n阈值: +/-1.5 标准差\n识别异常波动日", ACCENT_RED),
    ("第二步", "基期vs当期\n环比对比", "选取基期与当期\n多指标横向对比\n量化总体变动", ACCENT_ORANGE),
    ("第三步", "因素拆解\n(连环替代法)", "GMV = 客户数 x 频次 x 客单价\n逐一替换计算各因素贡献\n量化各因素贡献率", LIGHT_BLUE),
    ("第四步", "多维度\n下钻归因", "国家 / 时间 / 品类\n贡献率排序\n交叉验证根因", ACCENT_GREEN),
]
for i, (step, title, desc, color) in enumerate(steps):
    x = Inches(0.5 + i * 3.2)
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, x + Inches(0.8), Inches(2.1), Inches(0.7), Inches(0.7))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    add_text_box(slide, x + Inches(0.85), Inches(2.2), Inches(0.6), Inches(0.5),
                 step, font_size=9, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

    add_text_box(slide, x + Inches(0.1), Inches(2.9), Inches(2.8), Inches(0.7),
                 title, font_size=12, color=DARK_BLUE, bold=True, alignment=PP_ALIGN.CENTER)

    add_text_box(slide, x + Inches(0.1), Inches(3.6), Inches(2.8), Inches(1.2),
                 desc, font_size=10, color=DARK_GRAY, alignment=PP_ALIGN.CENTER)

    if i < 3:
        arrow = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x + Inches(2.95), Inches(2.3), Inches(0.25), Inches(0.3))
        arrow.fill.solid()
        arrow.fill.fore_color.rgb = MED_GRAY
        arrow.line.fill.background()

# 真实案例
add_rect(slide, Inches(0.5), Inches(5.0), Inches(12.3), Inches(2.2), LIGHT_GRAY)
add_text_box(slide, Inches(0.8), Inches(5.1), Inches(11.7), Inches(0.35),
             "真实案例：2011年9月 vs 10月 GMV 归因", font_size=14, color=DARK_BLUE, bold=True)

case_lines = [
    f"环比变动: GMV GBP 952,838 -> GBP 1,039,319 (+9.1%) | 订单量: 1,755 -> 1,929 (+9.9%) | 客户数: 1,587 -> 1,713 (+7.9%)",
    f"因素拆解: 客户数效应 +85.3% | 购买频次效应 +22.2% | 客单价效应 -8.4%",
    f"国家下钻: 英国 +GBP 27,986 (19.9%) | 荷兰 +GBP 13,771 (9.8%) | EIRE -GBP 16,678 (-11.9%)",
    "归因结论: GMV 增长主要由客户数增长驱动；客单价小幅下滑需关注是否促销力度过大或品类结构变化",
]
add_multi_text(slide, Inches(0.8), Inches(5.5), Inches(11.7), Inches(1.5),
               [(c, 10, DARK_GRAY, False) for c in case_lines])

# ============================================================
# 第 6 页：GMV 因素拆解
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_section_header(slide, "GMV 因素拆解 — 连环替代法")
add_slide_number(slide, 6)
add_footer(slide)

chart_path = os.path.join(CHARTS_DIR, "07_gmv_decomposition.png")
if os.path.exists(chart_path):
    slide.shapes.add_picture(chart_path, Inches(0.5), Inches(1.4), Inches(6.5), Inches(4.0))

add_text_box(slide, Inches(7.5), Inches(1.4), Inches(5.5), Inches(0.4),
             "连环替代法原理", font_size=18, color=DARK_BLUE, bold=True)

explanation = [
    "公式: GMV = 客户数 x 人均购买频次 x 客单价",
    "",
    "步骤1: 客户数效应",
    "  (当期客户数 - 基期客户数) x 基期频次 x 基期客单价",
    f"  = GBP {decomp['customer_effect']:+,.0f} ({decomp['customer_effect_pct']:+.1f}%)",
    "",
    "步骤2: 购买频次效应",
    "  基期客户数 x (当期频次 - 基期频次) x 基期客单价",
    f"  = GBP {decomp['frequency_effect']:+,.0f} ({decomp['frequency_effect_pct']:+.1f}%)",
    "",
    "步骤3: 客单价效应",
    "  基期客户数 x 基期频次 x (当期客单价 - 基期客单价)",
    f"  = GBP {decomp['aov_effect']:+,.0f} ({decomp['aov_effect_pct']:+.1f}%)",
]
add_multi_text(slide, Inches(7.5), Inches(1.9), Inches(5.5), Inches(4.5),
               [(line, 10 if not line.startswith("  ") else 9,
                 DARK_BLUE if "Step" in line else (ACCENT_RED if "AOV" in line and "Step" not in line else DARK_GRAY),
                 "Step" in line) for line in explanation])

# 关键洞察
add_rect(slide, Inches(0.5), Inches(5.8), Inches(12.3), Inches(1.3), DARK_BLUE)
add_text_box(slide, Inches(0.8), Inches(5.9), Inches(11.7), Inches(0.35),
             "核心洞察", font_size=14, color=ACCENT_GREEN, bold=True)
add_text_box(slide, Inches(0.8), Inches(6.3), Inches(11.7), Inches(0.6),
             "客户获取是 GMV 增长的首要驱动力 (+85.3%)。但客单价下降 (-8.4%) 表明可能存在促销压力或品类结构变化。建议：在保持增长的同时关注利润率，监控折扣比例，优化高客单价品类的推荐和曝光。",
             font_size=12, color=WHITE)

# ============================================================
# 第 7 页：国家维度归因
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_section_header(slide, "国家维度归因分析")
add_slide_number(slide, 7)
add_footer(slide)

chart_path = os.path.join(CHARTS_DIR, "06_attribution_waterfall.png")
if os.path.exists(chart_path):
    slide.shapes.add_picture(chart_path, Inches(0.3), Inches(1.3), Inches(8.5), Inches(4.5))

add_text_box(slide, Inches(9.0), Inches(1.4), Inches(4.0), Inches(0.4),
             "贡献度排名", font_size=16, color=DARK_BLUE, bold=True)

top_pos = country_contrib.nlargest(3, "gmv_change")
top_neg = country_contrib.nsmallest(3, "gmv_change")

add_text_box(slide, Inches(9.0), Inches(1.9), Inches(4.0), Inches(0.3),
             "正向贡献 (+)", font_size=12, color=ACCENT_GREEN, bold=True)
for _, row in top_pos.iterrows():
    add_text_box(slide, Inches(9.2), Inches(2.3 + list(top_pos.index).index(row.name) * 0.4),
                 Inches(3.8), Inches(0.35),
                 f"{row['Country']}: +GBP {row['gmv_change']:,.0f} ({row['contribution_pct']:.1f}%)",
                 font_size=10, color=DARK_GRAY)

add_text_box(slide, Inches(9.0), Inches(3.8), Inches(4.0), Inches(0.3),
             "负向拖累 (-)", font_size=12, color=ACCENT_RED, bold=True)
for _, row in top_neg.iterrows():
    add_text_box(slide, Inches(9.2), Inches(4.2 + list(top_neg.index).index(row.name) * 0.4),
                 Inches(3.8), Inches(0.35),
                 f"{row['Country']}: GBP {row['gmv_change']:,.0f} ({row['contribution_pct']:.1f}%)",
                 font_size=10, color=DARK_GRAY)

# 关键发现
add_rect(slide, Inches(9.0), Inches(5.5), Inches(4.0), Inches(1.5), LIGHT_GRAY)
add_text_box(slide, Inches(9.2), Inches(5.6), Inches(3.6), Inches(1.3),
             f"英国 GMV 占比高达 {uk_share:.1%}，\n市场集中度极高。\n\n增长主要由荷兰、德国\n等欧洲市场驱动。\n\nEIRE 下滑 11.9%\n需要重点调研原因。",
             font_size=11, color=DARK_GRAY)

# ============================================================
# 第 8 页：GMV 趋势与异常检测
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_section_header(slide, "GMV 趋势与异常检测")
add_slide_number(slide, 8)
add_footer(slide)

chart_path = os.path.join(CHARTS_DIR, "01_gmv_trend.png")
if os.path.exists(chart_path):
    slide.shapes.add_picture(chart_path, Inches(0.3), Inches(1.3), Inches(7.5), Inches(3.8))

chart_path2 = os.path.join(CHARTS_DIR, "10_anomaly_detection.png")
if os.path.exists(chart_path2):
    slide.shapes.add_picture(chart_path2, Inches(0.3), Inches(3.8), Inches(7.5), Inches(3.5))

best_month_data = monthly.loc[monthly["gmv"].idxmax()]
worst_month_data = monthly.loc[monthly["gmv"].idxmin()]

add_text_box(slide, Inches(8.2), Inches(1.4), Inches(4.8), Inches(0.4),
             "季节性 & 趋势洞察", font_size=16, color=DARK_BLUE, bold=True)

trend_lines = [
    f"最佳月份: {best_month_data['year_month']}",
    f"  GMV: GBP {best_month_data['gmv']:,.0f}",
    f"  订单数: {best_month_data['orders']:,.0f}",
    f"  客户数: {best_month_data['customers']:,.0f}",
    "",
    f"最差月份: {worst_month_data['year_month']}",
    f"  GMV: GBP {worst_month_data['gmv']:,.0f}",
    f"  订单数: {worst_month_data['orders']:,.0f}",
    f"  客户数: {worst_month_data['customers']:,.0f}",
    "",
    "Q4 旺季效应: 10-12月 GMV 较 Q1-Q3 高 30-50%",
    f"异常检测: 305 天中检出 {anom_count} 天异常 (7.2%)",
    "异常日集中在 Q4 节假日旺季",
]
add_multi_text(slide, Inches(8.2), Inches(1.9), Inches(4.8), Inches(4.5),
               [(line, 10 if line.startswith(" ") else 11,
                 DARK_BLUE if not line.startswith(" ") and line != "" else DARK_GRAY,
                 not line.startswith(" ") and line != "")
                for line in trend_lines])

# ============================================================
# 第 9 页：月度GMV与国家结构
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_section_header(slide, "月度 GMV 与国家结构分析")
add_slide_number(slide, 9)
add_footer(slide)

chart_path = os.path.join(CHARTS_DIR, "02_monthly_gmv.png")
if os.path.exists(chart_path):
    slide.shapes.add_picture(chart_path, Inches(0.3), Inches(1.3), Inches(7.5), Inches(3.5))

chart_path2 = os.path.join(CHARTS_DIR, "03_country_gmv.png")
if os.path.exists(chart_path2):
    slide.shapes.add_picture(chart_path2, Inches(0.3), Inches(4.0), Inches(7.5), Inches(3.0))

add_text_box(slide, Inches(8.2), Inches(1.4), Inches(4.8), Inches(0.4),
             "经营分析洞察", font_size=16, color=DARK_BLUE, bold=True)

insights = [
    "月度增长模式:",
    f"  最佳: {best_month_data['year_month']} (GBP {best_month_data['gmv']:,.0f})",
    f"  最差: {worst_month_data['year_month']} (GBP {worst_month_data['gmv']:,.0f})",
    f"  峰谷比: {best_month_data['gmv']/worst_month_data['gmv']:.1f} 倍",
    "",
    "地域集中度分析:",
    f"  英国: {uk_share:.1%} 的 GMV",
    "  非UK市场: 巨大增长空间",
    "  荷兰 & EIRE: 第二、第三大市场",
    "  德国 & 法国: 快速增长中",
    "",
    "风险: 过度依赖英国单一市场",
    "机遇: 欧洲市场拓展 + 本地化定价",
]
add_multi_text(slide, Inches(8.2), Inches(1.9), Inches(4.8), Inches(4.8),
               [(line, 10 if line.startswith(" ") else 11,
                 DARK_BLUE if not line.startswith(" ") and line != "" else DARK_GRAY,
                 not line.startswith(" ") and line != "")
                for line in insights])

# ============================================================
# 第 10 页：RFM 用户分层
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_section_header(slide, "RFM 用户分层与 K-Means 聚类")
add_slide_number(slide, 10)
add_footer(slide)

chart_path = os.path.join(CHARTS_DIR, "08_rfm_segments.png")
if os.path.exists(chart_path):
    slide.shapes.add_picture(chart_path, Inches(0.3), Inches(1.3), Inches(8.5), Inches(3.5))

add_text_box(slide, Inches(9.0), Inches(1.4), Inches(4.0), Inches(0.4),
             "用户分层策略矩阵", font_size=16, color=DARK_BLUE, bold=True)

seg_data = [
    ("高价值客户", "1.7%", "17天", "VIP专属服务\n新品优先体验\n1对1客户经理", ACCENT_GREEN),
    ("潜力发展客户", "4.7%", "16天", "定向满减券\n品类交叉销售\n升级会员体系", LIGHT_BLUE),
    ("核心忠诚客户", "19.2%", "27天", "周期性触达\n积分激励计划\n限时闪购", ACCENT_ORANGE),
    ("一般价值客户", "50.9%", "52天", "新人首单优惠\n爆品推荐\n低门槛优惠券", MEDIUM_BLUE),
    ("流失挽回客户", "23.4%", "252天", "大力度召回券\n情感营销\n流失原因调研", ACCENT_RED),
]

y_start = Inches(1.95)
col_widths = [Inches(1.1), Inches(0.6), Inches(0.6), Inches(1.7)]
col_headers = ["分层", "占比", "R(天)", "运营策略"]
x_start = Inches(9.0)
for j, (header, w) in enumerate(zip(col_headers, col_widths)):
    add_rect(slide, x_start + sum(col_widths[:j]), y_start, w, Inches(0.35), DARK_BLUE)
    add_text_box(slide, x_start + sum(col_widths[:j]) + Inches(0.05), y_start + Inches(0.03),
                 w - Inches(0.1), Inches(0.28), header, font_size=8, color=WHITE, bold=True)

for i, (seg, share, r, strategy, color) in enumerate(seg_data):
    y = y_start + Inches(0.4 + i * 0.55)
    row_data = [seg, share, r, strategy]
    for j, (val, w) in enumerate(zip(row_data, col_widths)):
        bg = color if j == 0 else WHITE
        txt_c = WHITE if j == 0 else DARK_GRAY
        add_rect(slide, x_start + sum(col_widths[:j]), y, w, Inches(0.5), bg)
        add_text_box(slide, x_start + sum(col_widths[:j]) + Inches(0.05), y + Inches(0.05),
                     w - Inches(0.1), Inches(0.4), val, font_size=7, color=txt_c, bold=(j == 0))

# 关键结论
add_rect(slide, Inches(0.3), Inches(5.2), Inches(12.7), Inches(2.0), LIGHT_GRAY)
add_text_box(slide, Inches(0.6), Inches(5.3), Inches(12.0), Inches(0.35),
             "RFM 核心发现与行动计划", font_size=14, color=DARK_BLUE, bold=True)

rfm_insights = [
    f"[P0] 流失挽回客户 ({at_risk_pct:.1f}% = {len(rfm[rfm['segment']=='流失挽回客户']):,} 人，超过200天未购买) — 启动大力度召回活动，目标挽回率 5-10%，预计贡献 GBP 50K-100K 额外 GMV",
    f"[P1] 一般价值客户 ({general_pct:.1f}% = {len(rfm[rfm['segment']=='一般价值客户']):,} 人) — 最大的升级空间，部署个性化推荐 + 分层会员体系，目标 10% 升级至核心忠诚",
    f"[P2] 高价值客户 ({high_value_pct:.1f}% = {len(rfm[rfm['segment']=='重要价值客户']):,} 人) — VIP 维护，专属客户经理 + 新品抢先体验，预计 LTV 提升 15-20%",
]
add_multi_text(slide, Inches(0.6), Inches(5.7), Inches(12.0), Inches(1.3),
               [(f"  {f}", 10, DARK_GRAY, False) for f in rfm_insights])

# ============================================================
# 第 11 页：队列留存与品类分析
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_section_header(slide, "队列留存与品类分析")
add_slide_number(slide, 11)
add_footer(slide)

chart_path = os.path.join(CHARTS_DIR, "09_cohort_retention.png")
if os.path.exists(chart_path):
    slide.shapes.add_picture(chart_path, Inches(0.3), Inches(1.3), Inches(7.5), Inches(4.5))

chart_path2 = os.path.join(CHARTS_DIR, "05_category_conversion.png")
if os.path.exists(chart_path2):
    slide.shapes.add_picture(chart_path2, Inches(0.3), Inches(3.8), Inches(7.5), Inches(3.5))

add_text_box(slide, Inches(8.2), Inches(1.4), Inches(4.8), Inches(0.4),
             "队列 & 品类洞察", font_size=16, color=DARK_BLUE, bold=True)

cohort_insights = [
    "队列留存分析:",
    "  首月平均留存率处于健康水平",
    "  早期队列 (2011年Q1) 留存更高",
    "  后期队列留存下降 — 新客引导需优化?",
    "  Q4 队列留存较强 (节假日效应)",
    "",
    "品类转化分析:",
    "  不同品类转化率差异显著",
    "  最佳品类: PV->购买转化率约 6.1%",
    "  最差品类: PV->购买转化率 < 1%",
    "  高PV低转化品类 = 优化重点",
    "",
    "改进建议:",
    "  1. 优化新客引导流程，提升早期留存",
    "  2. 对低转化品类进行 A/B 测试优化",
    "  3. 利用 Q4 旺季效应做好节后留存",
]
add_multi_text(slide, Inches(8.2), Inches(1.9), Inches(4.8), Inches(5.0),
               [(line, 10 if line.startswith(" ") else 11,
                 DARK_BLUE if not line.startswith(" ") and line != "" else DARK_GRAY,
                 not line.startswith(" ") and line != "")
                for line in cohort_insights])

# ============================================================
# 第 12 页：综合KPI看板
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_section_header(slide, "综合经营 KPI 看板")
add_slide_number(slide, 12)
add_footer(slide)

kpi_cards = [
    ("总 GMV", f"GBP {total_gmv:,.0f}", "2010.12 ~ 2011.12", ACCENT_GREEN),
    ("日均 GMV", f"GBP {daily['gmv'].mean():,.0f}", "305 个交易日", LIGHT_BLUE),
    ("客户总数", f"{total_customers:,}", "覆盖 37 个国家", ACCENT_ORANGE),
    ("客单价 (AOV)", f"GBP {avg_aov:,.0f}", "每笔交易均值", MEDIUM_BLUE),
    ("总订单数", f"{total_orders:,}", "已完成交易", ACCENT_GREEN),
    ("复购率", f"{repurchase_rate:.1%}", "下单 >= 2 次的客户", LIGHT_BLUE),
    ("UK GMV 占比", f"{uk_share:.1%}", "市场集中度风险", ACCENT_RED),
    ("数据跨度", "305 天", "2010年12月 ~ 2011年12月", DARK_BLUE),
]

for i, (label, value, subtitle, color) in enumerate(kpi_cards):
    col = i % 4
    row = i // 4
    x = Inches(0.5 + col * 3.15)
    y = Inches(1.5 + row * 2.7)

    add_rect(slide, x, y, Inches(2.85), Inches(2.3), color)
    add_rect(slide, x + Inches(0.08), y + Inches(0.08), Inches(2.69), Inches(2.14), WHITE)
    add_rect(slide, x + Inches(0.08), y + Inches(0.08), Inches(2.69), Inches(0.06), color)
    add_text_box(slide, x + Inches(0.25), y + Inches(0.4), Inches(2.35), Inches(0.35),
                 label, font_size=12, color=MED_GRAY)
    add_text_box(slide, x + Inches(0.25), y + Inches(0.85), Inches(2.35), Inches(0.7),
                 value, font_size=24, color=color, bold=True)
    add_text_box(slide, x + Inches(0.25), y + Inches(1.6), Inches(2.35), Inches(0.4),
                 subtitle, font_size=10, color=MED_GRAY)

# ============================================================
# 第 13 页：策略建议与优先级矩阵
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, WHITE)
add_section_header(slide, "策略建议与优先级矩阵")
add_slide_number(slide, 13)
add_footer(slide)

add_text_box(slide, Inches(0.8), Inches(1.4), Inches(5.5), Inches(0.4),
             "优先级矩阵（影响 vs 投入）", font_size=16, color=DARK_BLUE, bold=True)

priorities = [
    ("P0: 流失客户\n挽回活动", "高影响\n低投入", Inches(0.8), Inches(2.0), Inches(2.7), Inches(2.2), ACCENT_GREEN),
    ("P1: 海外市场\n拓展计划", "高影响\n高投入", Inches(3.7), Inches(2.0), Inches(2.7), Inches(2.2), LIGHT_BLUE),
    ("P2: 一般客户\n激活升级", "中等影响\n低投入", Inches(0.8), Inches(4.4), Inches(2.7), Inches(2.2), ACCENT_ORANGE),
    ("P3: 购物车\n挽回优化", "中等影响\n中等投入", Inches(3.7), Inches(4.4), Inches(2.7), Inches(2.2), MEDIUM_BLUE),
]

for title, impact, x, y, w, h, color in priorities:
    add_rect(slide, x, y, w, h, color)
    add_text_box(slide, x + Inches(0.2), y + Inches(0.3), w - Inches(0.4), Inches(1.2),
                 title, font_size=14, color=WHITE, bold=True)
    add_text_box(slide, x + Inches(0.2), y + Inches(1.5), w - Inches(0.4), Inches(0.5),
                 impact, font_size=10, color=WHITE)

# 详细行动计划
add_text_box(slide, Inches(7.0), Inches(1.4), Inches(5.8), Inches(0.4),
             "详细行动计划", font_size=16, color=DARK_BLUE, bold=True)

strategy_details = [
    ("P0", "流失客户召回",
     f"23.4% 的客户超过200天未购买。通过邮件/SMS 发送 20% 折扣召回券，目标回收率 5-10%，预计贡献额外 GMV GBP 5-10万。",
     ACCENT_GREEN),
    ("P1", "海外市场拓展",
     f"非UK市场仅占 {non_uk_share:.1%} 的 GMV。重点拓展荷兰、德国市场，本地化定价 + 包邮策略。目标海外占比提升 5pp。",
     LIGHT_BLUE),
    ("P2", "一般客户升级",
     f"{general_pct:.1f}% 的客户处于低频低消费状态。实施分层会员体系（银/金/铂金卡）+ 积分翻倍。目标 10% 升级至核心忠诚。",
     ACCENT_ORANGE),
    ("P3", "购物车放弃挽回",
     f"加购 -> 购买转化率仅 {cart_buy_rate:.1%}。部署自动化挽留邮件（1h/24h/72h），行业基准回收率 5-10%，可带来显著增收。",
     MEDIUM_BLUE),
]

for i, (priority, title, desc, color) in enumerate(strategy_details):
    y = Inches(1.9 + i * 1.3)
    add_rect(slide, Inches(7.0), y, Inches(0.6), Inches(1.1), color)
    add_text_box(slide, Inches(7.1), y + Inches(0.3), Inches(0.4), Inches(0.5),
                 priority, font_size=14, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    add_text_box(slide, Inches(7.7), y + Inches(0.05), Inches(5.0), Inches(0.3),
                 title, font_size=12, color=DARK_BLUE, bold=True)
    add_text_box(slide, Inches(7.7), y + Inches(0.35), Inches(5.0), Inches(0.7),
                 desc, font_size=9, color=DARK_GRAY)

# ============================================================
# 第 14 页：总结
# ============================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_bg(slide, DARK_BLUE)
add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.06), ACCENT_GREEN)

add_text_box(slide, Inches(1.5), Inches(0.5), Inches(10.5), Inches(0.8),
             "项目总结与核心收获",
             font_size=32, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)

add_text_box(slide, Inches(1.5), Inches(1.3), Inches(10.5), Inches(0.5),
             "基于真实数据的端到端数据分析，覆盖互联网大厂 DA/DS 面试核心考察点",
             font_size=14, color=RGBColor(0x99, 0xAA, 0xCC), alignment=PP_ALIGN.CENTER)

add_rect(slide, Inches(5), Inches(1.8), Inches(3.333), Inches(0.03), ACCENT_GREEN)

takeaways = [
    ("分析方法论", [
        "北极星指标体系设计",
        "Z-Score 异常检测",
        "连环替代法归因拆解",
        "多维度下钻归因",
        "RFM + K-Means 聚类",
        "队列留存分析 (Cohort)",
    ]),
    ("核心发现", [
        "GMV 增长 85% 由客户数驱动",
        f"23.4% 客户处于流失风险",
        f"PV -> 购买转化率仅 {overall_rate:.1%}",
        f"UK 市场依赖度: {uk_share:.1%}",
        "Q4 旺季 GMV 提升 30-50%",
        "5 类差异化用户分群",
    ]),
    ("技术栈", [
        "Python (Pandas, NumPy)",
        "Scikit-learn (KMeans, PCA)",
        "Matplotlib + Seaborn",
        "Jupyter Notebook",
        "统计分析 (SciPy)",
        "10 张专业分析图表",
    ]),
]

for i, (title, items) in enumerate(takeaways):
    x = Inches(0.8 + i * 4.1)
    add_text_box(slide, x, Inches(2.2), Inches(3.5), Inches(0.4),
                 title, font_size=16, color=ACCENT_GREEN, bold=True)
    for j, item in enumerate(items):
        add_text_box(slide, x + Inches(0.2), Inches(2.7 + j * 0.42), Inches(3.3), Inches(0.4),
                     f"  {item}", font_size=11, color=WHITE)

add_rect(slide, Inches(1.5), Inches(5.5), Inches(10.3), Inches(0.02), RGBColor(0x55, 0x70, 0x99))

add_text_box(slide, Inches(1.5), Inches(5.7), Inches(10.5), Inches(0.8),
             "面向面试  |  真实数据  |  业务导向  |  可落地策略\n"
             "覆盖考察点：归因分析 · 指标体系 · 漏斗分析 · RFM分层 · 队列留存 · 异常检测",
             font_size=13, color=RGBColor(0x88, 0x99, 0xBB), alignment=PP_ALIGN.CENTER)

add_rect(slide, Inches(0), Inches(7.44), Inches(13.333), Inches(0.06), ACCENT_GREEN)

# === 保存 ===
ppt_path = os.path.join(OUTPUT_DIR, "project_presentation.pptx")
prs.save(ppt_path)
print(f"PPT 已保存至: {ppt_path}")
print(f"总页数: {len(prs.slides)}")
