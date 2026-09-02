"""
05 — Interactive Plotly charts + main Dashboard HTML
Path-independent.
Headline KPIs use the last *complete* month (excludes partial final month).
"""
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / "data" / "processed"
CHARTS = ROOT / "charts"
DELIVERABLES = ROOT / "deliverables"
CHARTS.mkdir(parents=True, exist_ok=True)
DELIVERABLES.mkdir(parents=True, exist_ok=True)

mrr_trends = pd.read_csv(PROCESSED / "mrr_trends.csv")
ltv_cac = pd.read_csv(PROCESSED / "ltv_cac_analysis.csv")
engagement = pd.read_csv(PROCESSED / "engagement_segments.csv")
funnel = pd.read_csv(PROCESSED / "funnel_analysis.csv")
ml_feat = pd.read_csv(PROCESSED / "ml_feature_importance.csv")
at_risk = pd.read_csv(PROCESSED / "ml_at_risk_users.csv")
ml_perf = pd.read_csv(PROCESSED / "ml_performance.csv")
cohort = pd.read_csv(PROCESSED / "cohort_retention.csv", index_col=0)

# Last complete month = second-to-last row (June 2026 is partial in the simulation window)
mrr_complete = mrr_trends.iloc[:-1].copy()
latest = mrr_complete.iloc[-1]
prev = mrr_complete.iloc[-2] if len(mrr_complete) > 1 else latest

# Paid-channel average LTV/CAC (exclude Direct / zero-CAC)
ltv_paid = ltv_cac[ltv_cac["avg_cac"] > 0]
avg_ltv_cac = ltv_paid["ltv_cac_ratio"].mean()

auc_val = float(ml_perf["auc"].iloc[0])

# 1. MRR Growth Chart (full series for transparency, annotation for partial month)
fig_mrr = px.line(
    mrr_trends,
    x="month",
    y="mrr",
    title="Monthly Recurring Revenue (MRR) Trend",
    template="plotly_dark",
    line_shape="spline",
    color_discrete_sequence=["#4C8BF5"],
)
fig_mrr.add_bar(x=mrr_trends["month"], y=mrr_trends["net_new_mrr"], name="Net New MRR")
fig_mrr.add_annotation(
    text="Note: final month is partial (simulation end boundary)",
    xref="paper",
    yref="paper",
    x=0.5,
    y=-0.18,
    showarrow=False,
    font=dict(size=11, color="#8891A8"),
)
fig_mrr.write_html(str(CHARTS / "mrr_trend.html"))

# 2. LTV/CAC by Channel — drop null ratios for chart
ltv_chart = ltv_cac.dropna(subset=["ltv_cac_ratio"])
fig_ltv = px.bar(
    ltv_chart,
    x="acquisition_channel",
    y="ltv_cac_ratio",
    title="LTV/CAC Ratio by Channel (paid channels)",
    template="plotly_dark",
    color="ltv_cac_ratio",
    color_continuous_scale="Viridis",
)
fig_ltv.write_html(str(CHARTS / "ltv_cac.html"))

# 3. Funnel
fig_funnel = go.Figure(
    go.Funnel(
        y=funnel["step"],
        x=funnel["user_count"],
        textinfo="value+percent initial",
        marker={
            "color": ["#4C8BF5", "#34D399", "#F5A623", "#F0555B", "#9B7BF0"]
        },
    )
)
fig_funnel.update_layout(title="User Conversion Funnel", template="plotly_dark")
fig_funnel.write_html(str(CHARTS / "funnel.html"))

# 4. Feature Importance
fig_ml = px.bar(
    ml_feat.head(10),
    x="importance",
    y="feature",
    orientation="h",
    title="Top Churn Predictors (Feature Importance)",
    template="plotly_dark",
    color="importance",
    color_continuous_scale="Blues",
)
fig_ml.write_html(str(CHARTS / "ml_importance.html"))

# 5. Cohort Heatmap
fig_cohort = px.imshow(
    cohort,
    text_auto=".1%",
    title="Monthly Retention Cohorts",
    template="plotly_dark",
    color_continuous_scale="RdYlGn",
)
fig_cohort.write_html(str(CHARTS / "cohort_heatmap.html"))

# Main Dashboard
html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NorthPeak Pro | Advanced SaaS Analytics</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body {{ background-color: #0A0E1A; color: #E8ECF5; font-family: 'Inter', system-ui, sans-serif; }}
        .card {{ background-color: #111A2E; border: 1px solid #232D45; border-radius: 12px; margin-bottom: 24px; }}
        .header {{ padding: 40px 0; border-bottom: 1px solid #232D45; margin-bottom: 40px; }}
        .kpi-val {{ font-size: 2rem; font-weight: bold; color: #4C8BF5; }}
        .kpi-label {{ font-size: 0.8rem; text-transform: uppercase; color: #8891A8; }}
        .kpi-note {{ font-size: 0.7rem; color: #667085; margin-top: 4px; }}
        iframe {{ border: none; width: 100%; height: 450px; border-radius: 8px; }}
        .table {{ color: #E8ECF5; }}
        .table-hover tbody tr:hover {{ background-color: #1A2338; color: white; }}
    </style>
</head>
<body>
    <div class="header text-center">
        <h1>NorthPeak Pro</h1>
        <p class="text-muted">Enterprise-Grade SaaS Analytics & Predictive Insights</p>
    </div>

    <div class="container">
        <div class="row text-center mb-5">
            <div class="col-md-3">
                <div class="card p-3">
                    <div class="kpi-label">Latest Complete MRR</div>
                    <div class="kpi-val">${latest['mrr']:,.0f}</div>
                    <div class="kpi-note">as of {str(latest['month'])[:7]} (excludes partial final month)</div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card p-3">
                    <div class="kpi-label">Avg LTV/CAC (paid)</div>
                    <div class="kpi-val">{avg_ltv_cac:.2f}x</div>
                    <div class="kpi-note">Direct (organic) excluded — $0 CAC</div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card p-3">
                    <div class="kpi-label">Churn Model AUC</div>
                    <div class="kpi-val">{auc_val:.3f}</div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card p-3">
                    <div class="kpi-label">Paying Users</div>
                    <div class="kpi-val">{int(latest['paying_users']):,}</div>
                    <div class="kpi-note">last complete month</div>
                </div>
            </div>
        </div>

        <div class="row">
            <div class="col-md-8">
                <div class="card p-3">
                    <h5>Revenue Growth</h5>
                    <iframe src="../charts/mrr_trend.html"></iframe>
                </div>
            </div>
            <div class="col-md-4">
                <div class="card p-3">
                    <h5>Channel Efficiency</h5>
                    <iframe src="../charts/ltv_cac.html"></iframe>
                </div>
            </div>
        </div>

        <div class="row">
            <div class="col-md-6">
                <div class="card p-3">
                    <h5>Retention Cohorts</h5>
                    <iframe src="../charts/cohort_heatmap.html"></iframe>
                </div>
            </div>
            <div class="col-md-6">
                <div class="card p-3">
                    <h5>Conversion Funnel</h5>
                    <iframe src="../charts/funnel.html"></iframe>
                </div>
            </div>
        </div>

        <div class="row">
            <div class="col-md-7">
                <div class="card p-3">
                    <h5>Top Churn Predictors</h5>
                    <iframe src="../charts/ml_importance.html"></iframe>
                </div>
            </div>
            <div class="col-md-5">
                <div class="card p-3">
                    <h5>Top At-Risk Accounts</h5>
                    <table class="table table-sm table-hover">
                        <thead>
                            <tr>
                                <th>User ID</th>
                                <th>Plan</th>
                                <th>LTV</th>
                                <th>Risk</th>
                            </tr>
                        </thead>
                        <tbody>
                            {"".join([
                                f"<tr><td>{r.user_id}</td><td>{r.final_plan}</td>"
                                f"<td>${r.ltv:,.0f}</td>"
                                f"<td class='text-danger'>{r.churn_probability:.1%}</td></tr>"
                                for _, r in at_risk.head(10).iterrows()
                            ])}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    </div>

    <footer class="text-center py-5 text-muted">
        &copy; 2026 NorthPeak Pro Analytics Pipeline
    </footer>
</body>
</html>
"""

with open(DELIVERABLES / "Dashboard_Pro.html", "w", encoding="utf-8") as f:
    f.write(html_content)

print("Professional Dashboard generated.")
