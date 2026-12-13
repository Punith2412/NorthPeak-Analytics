# NorthPeak Pro: Enterprise SaaS Analytics & Predictive Modeling

<p align="center">
  <img src="docs/banner.svg" alt="NorthPeak Pro - Enterprise SaaS Analytics Dashboard Preview" width="100%" />
</p>

**Live Showcase:** [https://punith2412.github.io/NorthPeak-Analytics/](https://punith2412.github.io/NorthPeak-Analytics/)

![App Preview](docs/preview.svg)

## Why "NorthPeak Pro"
In a crowded market of basic reporting tools, NorthPeak Pro represents the "peak" of analytical maturity. It is designed to move beyond descriptive statistics into the realm of predictive intelligence. By bridging the gap between raw event logs and strategic business decisions, it serves as a high-fidelity blueprint for modern SaaS growth engineering.

## The Idea
The core concept was to build a platform that doesn't just show what happened, but explains *why* it happened and *what* will happen next. NorthPeak Pro is built as a living pipeline that treats user behavior as a time-series puzzle, where every login, report, and plan change is a signal that can be decoded to predict long-term customer value and churn risk.

## What's Implemented
This platform features a full-cycle analytical stack:
* **High-Fidelity Data Synthesis**: Simulates 18 months of time-series event data for 10,000+ users, capturing nuanced subscription lifecycles and product usage patterns.
* **Enterprise SQL Layer**: DuckDB-powered transformations for MRR/ARR tracking and granular LTV/CAC unit economics.
* **Predictive Churn Engine**: Gradient Boosting Classifier with strong ROC-AUC, providing risk scoring for every active account.
* **Statistical Validation**: ANOVA and Point-Biserial correlation to ground insights in significance testing.
* **Interactive Analytics Console**: Dark-themed dashboard (Plotly + Bootstrap) for revenue, retention, and predictive metrics.
* **Automated Reporting Pipeline**: Programmatic Markdown executive report and multi-sheet Excel workbook.

## Quick Start
```bash
pip install pandas numpy duckdb scipy scikit-learn plotly openpyxl
```
