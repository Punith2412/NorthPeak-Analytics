"""
06 — Executive Markdown report
Path-independent. Proper f-string rendering. Honest handling of partial month & organic CAC.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
DELIVERABLES = ROOT / "deliverables"
DELIVERABLES.mkdir(parents=True, exist_ok=True)

mrr_trends = pd.read_csv(PROCESSED / "mrr_trends.csv")
ltv_cac = pd.read_csv(PROCESSED / "ltv_cac_analysis.csv")
engagement = pd.read_csv(PROCESSED / "engagement_segments.csv")
funnel = pd.read_csv(PROCESSED / "funnel_analysis.csv")
ml_performance = pd.read_csv(PROCESSED / "ml_performance.csv")
ml_feat = pd.read_csv(PROCESSED / "ml_feature_importance.csv")
at_risk = pd.read_csv(PROCESSED / "ml_at_risk_users.csv")
stats_summary = pd.read_csv(PROCESSED / "stats_summary.csv")

# --- Safe metric extraction ---
# Exclude partial final month (simulation boundary artifact)
mrr_complete = mrr_trends.iloc[:-1]
latest_mrr = float(mrr_complete["mrr"].iloc[-1])
latest_net = float(mrr_complete["net_new_mrr"].iloc[-1])
latest_growth = float(mrr_complete["mrr_growth_pct"].iloc[-1])
latest_month = str(mrr_complete["month"].iloc[-1])[:7]
paying_users = int(mrr_complete["paying_users"].iloc[-1])

# Paid channels only for average ratio
ltv_paid = ltv_cac[ltv_cac["avg_cac"] > 0].copy()
avg_ratio = float(ltv_paid["ltv_cac_ratio"].mean())
best_channel = ltv_paid.iloc[0]["acquisition_channel"]
best_ratio = float(ltv_paid.iloc[0]["ltv_cac_ratio"])

# Engagement counts
power_count = int(
    engagement.loc[engagement["user_segment"] == "Power User", "user_count"].iloc[0]
)
regular_count = int(
    engagement.loc[engagement["user_segment"] == "Regular User", "user_count"].iloc[0]
)
casual_count = int(
    engagement.loc[engagement["user_segment"] == "Casual User", "user_count"].iloc[0]
)
total_users = power_count + regular_count + casual_count

anova_row = stats_summary[stats_summary["test"] == "ANOVA: Plan Type vs LTV"].iloc[0]
corr_row = stats_summary[
    stats_summary["test"] == "Point-Biserial: Churn vs Event Count"
].iloc[0]

auc = float(ml_performance["auc"].iloc[0])
brier = float(ml_performance["brier_score"].iloc[0])

feat_rows = "\n".join(
    f"| {row['feature']} | {row['importance']:.4f} |"
    for _, row in ml_feat.head(5).iterrows()
)
top_feature = ml_feat.iloc[0]["feature"]

# Direct channel note
direct_row = ltv_cac[ltv_cac["acquisition_channel"] == "Direct"]
direct_users = int(direct_row["total_users"].iloc[0]) if len(direct_row) else 0
direct_ltv = float(direct_row["avg_ltv"].iloc[0]) if len(direct_row) else 0.0

report_content = f"""# NorthPeak Pro Analytics: Executive Summary Report

## 1. Introduction

This report details the NorthPeak Pro analytics platform — an advanced SaaS analytics stack covering high-fidelity data simulation, DuckDB SQL analytics, statistical validation, cohort & funnel analysis, and a Gradient Boosting churn model. Insights are delivered via an interactive dashboard, this written report, and an Excel workbook.

## 2. Data Foundation

The simulation covers **10,000 users** over an **18-month window** (Jan 2025 – Jun 2026), with realistic subscription lifecycles, plan changes, and product usage events. Raw event volume is large enough to support both descriptive and predictive work.

## 3. Key Business Metrics & Trends

### Monthly Recurring Revenue (MRR)

Headline figures use the **last complete month** ({latest_month}). The final calendar month in the simulation is a partial boundary month and is excluded from growth claims.

| Metric | Value |
| :--- | ---: |
| Latest complete MRR | **${latest_mrr:,.0f}** |
| Net new MRR (that month) | **${latest_net:,.0f}** |
| MoM growth | **{latest_growth:.1f}%** |
| Paying users | **{paying_users:,}** |

Overall trajectory through the complete months shows sustained growth with normal month-to-month variation.

### Customer Lifetime Value (LTV) & Customer Acquisition Cost (CAC)

Average LTV/CAC across **paid channels** is **{avg_ratio:.2f}x**. The strongest channel is **{best_channel}** at **{best_ratio:.2f}x**.

**Direct** traffic ({direct_users:,} users, avg LTV ${direct_ltv:,.0f}) has **$0 measurable CAC** (organic / non-paid). Its LTV/CAC ratio is therefore **N/A — organic channel**, not a data error.

### User Engagement Segmentation

Users are segmented by share of tenure days with activity:

| Segment | Definition | Users | Share |
| :--- | :--- | ---: | ---: |
| Power User | ≥ 20% of tenure days active | {power_count:,} | {100 * power_count / total_users:.1f}% |
| Regular User | ≥ 8% of tenure days active | {regular_count:,} | {100 * regular_count / total_users:.1f}% |
| Casual User | below Regular threshold | {casual_count:,} | {100 * casual_count / total_users:.1f}% |

Power Users show substantially higher event and session volume and are the primary target for expansion and advocacy programs.

## 4. Statistical Analysis & Cohort Insights

### Cohort Retention

Monthly cohort retention matrices (see dashboard & workbook) show stickiness by signup month and allow identification of weaker onboarding periods.

### Statistical Tests

1. **ANOVA — Plan Type vs LTV**  
   F-statistic = **{anova_row['statistic']:.2f}**, p-value = **{anova_row['p_value']:.4f}**.  
   Plan type is a strong determinant of lifetime value.

2. **Point-Biserial — Churn vs Event Count**  
   Correlation = **{corr_row['statistic']:.3f}**, p-value = **{corr_row['p_value']:.4f}**.  
   Higher engagement is associated with lower churn probability.

## 5. Churn Prediction (Machine Learning)

Gradient Boosting Classifier performance:

| Metric | Value |
| :--- | ---: |
| ROC-AUC | **{auc:.3f}** |
| Brier Score | **{brier:.3f}** |

### Top Churn Predictors

| Feature | Importance |
| :-------------------- | :--------- |
{feat_rows}

**{top_feature}** is the single most influential signal. The model scores all currently active accounts; the top **{len(at_risk)}** highest-risk users are exported for proactive retention outreach.

## 6. Actionable Recommendations

1. **Double down on high-efficiency paid channels** (especially {best_channel}) while protecting organic Direct volume.
2. **Improve activation for Casual Users** with guided onboarding and early feature milestones to move them toward Regular / Power segments.
3. **Act on the at-risk list** with personalized save offers and success outreach before churn materializes.
4. **Promote high-value under-adopted features** to lift engagement and reduce predicted churn risk.

## 7. Conclusion

NorthPeak Pro provides a reproducible, end-to-end analytics pipeline: realistic data generation → SQL unit economics → statistical validation → predictive churn scoring → executive-ready dashboard, report, and workbook.

## References

- NorthPeak Pro Analytics Dashboard (`deliverables/Dashboard_Pro.html`)
- NorthPeak Pro Data Workbook (`deliverables/NorthPeak_Pro_Workbook.xlsx`)
- Processed metrics under `data/processed/`
"""

out_path = DELIVERABLES / "NorthPeak_Pro_Report.md"
out_path.write_text(report_content, encoding="utf-8")
print(f"Professional Report generated → {out_path}")
