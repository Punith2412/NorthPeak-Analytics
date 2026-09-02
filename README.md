# NorthPeak Pro: Enterprise SaaS Analytics & Predictive Modeling

<p align="center">
  <img src="docs/banner.svg" alt="NorthPeak Pro — Enterprise SaaS Analytics Dashboard Preview" width="100%" />
</p>

## Why "NorthPeak Pro"
In a crowded market of basic reporting tools, NorthPeak Pro represents the "peak" of analytical maturity. It is designed to move beyond descriptive statistics into the realm of predictive intelligence. By bridging the gap between raw event logs and strategic business decisions, it serves as a high-fidelity blueprint for modern SaaS growth engineering.

## The Idea
The core concept was to build a platform that doesn't just show what happened, but explains *why* it happened and *what* will happen next. Most analytics projects stop at a static dashboard; NorthPeak Pro is built as a living pipeline. The idea is to treat user behavior as a time-series puzzle, where every login, report, and plan change is a signal that can be decoded to predict long-term customer value and churn risk.

## What's Implemented
This platform features a full-cycle analytical stack:

*   **High-Fidelity Data Synthesis**: Simulates 18 months of time-series event data for 10,000+ users, capturing nuanced subscription lifecycles and product usage patterns.
*   **Enterprise SQL Layer**: DuckDB-powered transformations for MRR/ARR tracking and granular LTV/CAC unit economics.
*   **Predictive Churn Engine**: Gradient Boosting Classifier with strong ROC-AUC, providing risk scoring for every active account.
*   **Statistical Validation**: ANOVA and Point-Biserial correlation to ground insights in significance testing.
*   **Interactive Analytics Console**: Dark-themed dashboard (Plotly + Bootstrap) for revenue, retention, and predictive metrics.
*   **Automated Reporting Pipeline**: Programmatic Markdown executive report and multi-sheet Excel workbook.

## Repo Layout
```text
northpeak-pro/
├── data/
│   ├── raw/            # users, events, transactions (generated)
│   └── processed/      # analytics outputs (CSV)
├── scripts/            # Pipeline 01–07 (path-independent)
│   ├── 01_generate_data_pro.py
│   ├── 02_sql_analytics_pro.py
│   ├── 03_stats_cohort_pro.py
│   ├── 04_churn_ml_pro.py
│   ├── 05_build_dashboard_pro.py
│   ├── 06_generate_report_pro.py
│   └── 07_build_workbook_pro.py
├── charts/             # Interactive Plotly HTML visualizations
├── deliverables/       # Dashboard, Report, Workbook
└── README.md
```

## How to Run (reproducible)

Scripts resolve all paths relative to their own location, so you can run them from **anywhere**.

**This repo already ships with pre-generated raw data** under `data/raw/` (users, events, transactions). You do **not** need to run script 01 unless you want a fresh simulation.

```bash
# 1. Install dependencies
pip install pandas numpy duckdb scipy scikit-learn plotly openpyxl

# 2. (Optional) Regenerate raw data — only if you want a fresh simulation
python scripts/01_generate_data_pro.py

# 3. Run the analytics pipeline in order (02 → 07)
python scripts/02_sql_analytics_pro.py
python scripts/03_stats_cohort_pro.py
python scripts/04_churn_ml_pro.py
python scripts/05_build_dashboard_pro.py
python scripts/06_generate_report_pro.py
python scripts/07_build_workbook_pro.py
```

Outputs land in:
- `data/processed/` — metrics CSVs
- `charts/` — interactive Plotly HTML
- `deliverables/` — `Dashboard_Pro.html`, `NorthPeak_Pro_Report.md`, `NorthPeak_Pro_Workbook.xlsx`

## Notes on Metrics

- **MRR headlines** use the last *complete* month. The final month in the simulation window is a partial boundary month and is excluded from growth claims (still visible in charts for transparency).
- **Power User** = active on ≥ 20% of tenure days; **Regular** ≥ 8%; otherwise **Casual**.
- **Direct** acquisition has $0 CAC (organic). LTV/CAC is shown as **N/A — organic channel**, not a missing value.

## License
MIT License. Free to use, modify, and distribute with attribution.

---
*A professional-grade analytics showcase demonstrating mastery of the modern data stack.*
