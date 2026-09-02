"""
07 — Multi-sheet Excel workbook
Path-independent.
"""
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.worksheet.table import Table, TableStyleInfo

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
DELIVERABLES = ROOT / "deliverables"
DELIVERABLES.mkdir(parents=True, exist_ok=True)

NAVY = "0B1F3A"
BLUE = "4C8BF5"
WHITE = "FFFFFF"
FONT_NAME = "Arial"

wb = Workbook()
wb.remove(wb.active)


def style_header_row_range(ws, row, c1, c2):
    for c in range(c1, c2 + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = Font(name=FONT_NAME, bold=True, color=WHITE, size=10)
        cell.fill = PatternFill("solid", fgColor=NAVY)
        cell.alignment = Alignment(
            horizontal="center", vertical="center", wrap_text=True
        )


def autosize(ws, df, start_col=1):
    for i, col in enumerate(df.columns):
        lens = df[col].apply(lambda v: len(str(v)) if pd.notna(v) else 0)
        max_len = max(len(str(col)), int(lens.max()) if len(df) else 0)
        ws.column_dimensions[get_column_letter(start_col + i)].width = min(
            max(max_len + 3, 10), 45
        )


def write_df(ws, df, start_row=1, start_col=1, title=None):
    r = start_row
    if title:
        ws.cell(row=r, column=start_col, value=title).font = Font(
            name=FONT_NAME, bold=True, size=13, color=NAVY
        )
        r += 2
    header_row = r
    for j, col in enumerate(df.columns):
        ws.cell(row=r, column=start_col + j, value=str(col).replace("_", " ").title())
    style_header_row_range(ws, header_row, start_col, start_col + len(df.columns) - 1)
    for i, (_, row) in enumerate(df.iterrows()):
        for j, val in enumerate(row):
            # Present null LTV/CAC as "N/A — organic"
            if (
                df.columns[j] == "ltv_cac_ratio"
                and (pd.isna(val) or val is None)
            ):
                display = "N/A — organic"
            else:
                display = val
            cell = ws.cell(
                row=header_row + 1 + i, column=start_col + j, value=display
            )
            cell.font = Font(name=FONT_NAME, size=10)
            if i % 2 == 1:
                cell.fill = PatternFill("solid", fgColor="F2F4F8")
    autosize(ws, df, start_col)
    return header_row + 1 + len(df)


# Overview
ov = wb.create_sheet("Overview")
ov.sheet_view.showGridLines = False
ov["B2"] = "NorthPeak Pro Analytics — Advanced Analysis Workbook"
ov["B2"].font = Font(name=FONT_NAME, bold=True, size=18, color=NAVY)
ov["B3"] = "Enterprise-Grade SaaS Insights & Predictive Modeling"
ov["B3"].font = Font(name=FONT_NAME, italic=True, size=11, color="666666")
ov["B5"] = "Contents"
ov["B5"].font = Font(name=FONT_NAME, bold=True, size=12, color=BLUE)

sheets_desc = [
    ("Users (raw)", "Full 10,000-user dataset: signup, plan, channel, churn, tenure, CAC"),
    ("MRR Trends", "Monthly Recurring Revenue, Net New MRR, Growth Rates"),
    ("LTV-CAC Analysis", "LTV and CAC by channel (Direct = N/A organic)"),
    ("Engagement Segments", "Power / Regular / Casual by activity share of tenure"),
    ("Feature Adoption", "Adoption rates for key product features"),
    ("Cohort Retention", "Monthly retention matrix by signup cohort"),
    ("Statistical Tests", "ANOVA and Point-Biserial results"),
    ("Churn Model", "Performance, feature importance, top at-risk users"),
    ("Funnel Analysis", "Conversion funnel with step counts"),
]
r = 6
for name, desc in sheets_desc:
    ov.cell(row=r, column=2, value=name).font = Font(
        name=FONT_NAME, bold=True, size=10.5, color=NAVY
    )
    ov.cell(row=r, column=3, value=desc).font = Font(
        name=FONT_NAME, size=10, color="333333"
    )
    r += 1
ov.column_dimensions["B"].width = 28
ov.column_dimensions["C"].width = 90

# Users
users = pd.read_csv(RAW / "users.csv")
ws = wb.create_sheet("Users (raw)")
last_row = write_df(ws, users)
tab = Table(
    displayName="UsersTable",
    ref=f"A1:{get_column_letter(len(users.columns))}{last_row}",
)
tab.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
ws.add_table(tab)
ws.freeze_panes = "A2"

# MRR
mrr_trends = pd.read_csv(PROCESSED / "mrr_trends.csv")
ws = wb.create_sheet("MRR Trends")
write_df(ws, mrr_trends, title="Monthly Recurring Revenue and Growth")
chart_mrr = LineChart()
chart_mrr.title = "Monthly Recurring Revenue"
chart_mrr.y_axis.title = "MRR"
chart_mrr.x_axis.title = "Month"
data_mrr = Reference(ws, min_col=2, min_row=3, max_col=2, max_row=3 + len(mrr_trends))
cats_mrr = Reference(ws, min_col=1, min_row=4, max_row=3 + len(mrr_trends))
chart_mrr.add_data(data_mrr, titles_from_data=True)
chart_mrr.set_categories(cats_mrr)
chart_mrr.width, chart_mrr.height = 16, 9
ws.add_chart(chart_mrr, "F3")

# LTV-CAC
ltv_cac = pd.read_csv(PROCESSED / "ltv_cac_analysis.csv")
ws = wb.create_sheet("LTV-CAC Analysis")
write_df(ws, ltv_cac, title="Customer Lifetime Value and CAC by Channel")
ltv_paid = ltv_cac.dropna(subset=["ltv_cac_ratio"])
if len(ltv_paid):
    chart_ltv = BarChart()
    chart_ltv.title = "LTV/CAC Ratio by Channel (paid)"
    chart_ltv.y_axis.title = "Ratio"
    # Chart only paid rows — write a helper range or just chart from full sheet carefully
    # Simpler: chart the non-null rows if they are contiguous after sort
    data_ltv = Reference(
        ws, min_col=5, min_row=3, max_col=5, max_row=3 + len(ltv_cac)
    )
    cats_ltv = Reference(ws, min_col=1, min_row=4, max_row=3 + len(ltv_cac))
    chart_ltv.add_data(data_ltv, titles_from_data=True)
    chart_ltv.set_categories(cats_ltv)
    chart_ltv.width, chart_ltv.height = 16, 9
    ws.add_chart(chart_ltv, "F3")

# Engagement
engagement = pd.read_csv(PROCESSED / "engagement_segments.csv")
ws = wb.create_sheet("Engagement Segments")
write_df(ws, engagement, title="User Engagement Segmentation")

# Feature adoption
feature_adoption = pd.read_csv(PROCESSED / "feature_adoption.csv")
ws = wb.create_sheet("Feature Adoption")
write_df(ws, feature_adoption, title="Product Feature Adoption Rates")

# Cohort
cohort = pd.read_csv(PROCESSED / "cohort_retention.csv", index_col=0)
ws = wb.create_sheet("Cohort Retention")
write_df(ws, cohort.reset_index(), title="Monthly Retention Cohorts")

# Stats
stats_summary = pd.read_csv(PROCESSED / "stats_summary.csv")
ws = wb.create_sheet("Statistical Tests")
write_df(ws, stats_summary, title="Advanced Statistical Hypothesis Tests")

# Churn model
ml_performance = pd.read_csv(PROCESSED / "ml_performance.csv")
ml_feat = pd.read_csv(PROCESSED / "ml_feature_importance.csv")
at_risk = pd.read_csv(PROCESSED / "ml_at_risk_users.csv")
ws = wb.create_sheet("Churn Model")
next_row = write_df(
    ws, ml_performance, title="Gradient Boosting Churn Model — Performance Summary"
)
next_row = write_df(ws, ml_feat, start_row=next_row + 2, title="Feature Importance")
write_df(
    ws,
    at_risk,
    start_row=next_row + 2,
    title="Top At-Risk Active Users (by predicted churn probability)",
)

# Funnel
funnel = pd.read_csv(PROCESSED / "funnel_analysis.csv")
ws = wb.create_sheet("Funnel Analysis")
write_df(ws, funnel, title="User Conversion Funnel")
chart_funnel = BarChart()
chart_funnel.type = "col"
chart_funnel.title = "User Conversion Funnel"
chart_funnel.y_axis.title = "User Count"
data_funnel = Reference(ws, min_col=2, min_row=3, max_row=3 + len(funnel))
cats_funnel = Reference(ws, min_col=1, min_row=4, max_row=3 + len(funnel))
chart_funnel.add_data(data_funnel, titles_from_data=True)
chart_funnel.set_categories(cats_funnel)
chart_funnel.width, chart_funnel.height = 16, 9
ws.add_chart(chart_funnel, "D3")

wb.move_sheet("Overview", offset=-len(wb.sheetnames))
out = DELIVERABLES / "NorthPeak_Pro_Workbook.xlsx"
wb.save(out)
print(f"Professional Workbook saved → {out}")
