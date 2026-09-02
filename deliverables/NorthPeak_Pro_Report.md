# NorthPeak Pro Analytics: Executive Summary Report

## 1. Introduction

This report details the NorthPeak Pro analytics platform — an advanced SaaS analytics stack covering high-fidelity data simulation, DuckDB SQL analytics, statistical validation, cohort & funnel analysis, and a Gradient Boosting churn model. Insights are delivered via an interactive dashboard, this written report, and an Excel workbook.

## 2. Data Foundation

The simulation covers **10,000 users** over an **18-month window** (Jan 2025 – Jun 2026), with realistic subscription lifecycles, plan changes, and product usage events. Raw event volume is large enough to support both descriptive and predictive work.

## 3. Key Business Metrics & Trends

### Monthly Recurring Revenue (MRR)

Headline figures use the **last complete month** (2026-05). The final calendar month in the simulation is a partial boundary month and is excluded from growth claims.

| Metric | Value |
| :--- | ---: |
| Latest complete MRR | **$529,000** |
| Net new MRR (that month) | **$27,410** |
| MoM growth | **5.5%** |
| Paying users | **4,143** |

Overall trajectory through the complete months shows sustained growth with normal month-to-month variation.

### Customer Lifetime Value (LTV) & Customer Acquisition Cost (CAC)

Average LTV/CAC across **paid channels** is **32.07x**. The strongest channel is **Organic Search** at **86.41x**.

**Direct** traffic (1,015 users, avg LTV $429) has **$0 measurable CAC** (organic / non-paid). Its LTV/CAC ratio is therefore **N/A — organic channel**, not a data error.

### User Engagement Segmentation

Users are segmented by share of tenure days with activity:

| Segment | Definition | Users | Share |
| :--- | :--- | ---: | ---: |
| Power User | ≥ 20% of tenure days active | 2,072 | 20.7% |
| Regular User | ≥ 8% of tenure days active | 4,664 | 46.6% |
| Casual User | below Regular threshold | 3,264 | 32.6% |

Power Users show substantially higher event and session volume and are the primary target for expansion and advocacy programs.

## 4. Statistical Analysis & Cohort Insights

### Cohort Retention

Monthly cohort retention matrices (see dashboard & workbook) show stickiness by signup month and allow identification of weaker onboarding periods.

### Statistical Tests

1. **ANOVA — Plan Type vs LTV**  
   F-statistic = **5637.09**, p-value = **0.0000**.  
   Plan type is a strong determinant of lifetime value.

2. **Point-Biserial — Churn vs Event Count**  
   Correlation = **-0.464**, p-value = **0.0000**.  
   Higher engagement is associated with lower churn probability.

## 5. Churn Prediction (Machine Learning)

Gradient Boosting Classifier performance:

| Metric | Value |
| :--- | ---: |
| ROC-AUC | **0.982** |
| Brier Score | **0.045** |

### Top Churn Predictors

| Feature | Importance |
| :-------------------- | :--------- |
| days_since_last_event | 0.8568 |
| tenure_days | 0.0486 |
| ltv | 0.0289 |
| cac | 0.0179 |
| total_events | 0.0156 |

**days_since_last_event** is the single most influential signal. The model scores all currently active accounts; the top **100** highest-risk users are exported for proactive retention outreach.

## 6. Actionable Recommendations

1. **Double down on high-efficiency paid channels** (especially Organic Search) while protecting organic Direct volume.
2. **Improve activation for Casual Users** with guided onboarding and early feature milestones to move them toward Regular / Power segments.
3. **Act on the at-risk list** with personalized save offers and success outreach before churn materializes.
4. **Promote high-value under-adopted features** to lift engagement and reduce predicted churn risk.

## 7. Conclusion

NorthPeak Pro provides a reproducible, end-to-end analytics pipeline: realistic data generation → SQL unit economics → statistical validation → predictive churn scoring → executive-ready dashboard, report, and workbook.

## References

- NorthPeak Pro Analytics Dashboard (`deliverables/Dashboard_Pro.html`)
- NorthPeak Pro Data Workbook (`deliverables/NorthPeak_Pro_Workbook.xlsx`)
- Processed metrics under `data/processed/`
