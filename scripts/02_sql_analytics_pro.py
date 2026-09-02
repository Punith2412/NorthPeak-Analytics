"""
02 — SQL Analytics layer (DuckDB)
Path-independent. Safe to run from any working directory.
"""
from pathlib import Path
import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent  # northpeak-pro/
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
PROCESSED.mkdir(parents=True, exist_ok=True)

con = duckdb.connect()

users_csv = str(RAW / "users.csv")
txns_csv = str(RAW / "transactions.csv")
events_csv = str(RAW / "events.csv")

# 1. Monthly Recurring Revenue (MRR) and Growth Trends
q_mrr = f"""
WITH monthly_revenue AS (
    SELECT
        date_trunc('month', date) AS month,
        SUM(amount) AS mrr,
        COUNT(DISTINCT user_id) AS paying_users
    FROM read_csv_auto('{txns_csv}')
    GROUP BY 1
)
SELECT
    month,
    mrr,
    paying_users,
    mrr - LAG(mrr) OVER (ORDER BY month) AS net_new_mrr,
    ROUND(100.0 * (mrr - LAG(mrr) OVER (ORDER BY month)) / NULLIF(LAG(mrr) OVER (ORDER BY month), 0), 2) AS mrr_growth_pct
FROM monthly_revenue
ORDER BY month;
"""
mrr_trends = con.execute(q_mrr).df()

# 2. LTV / CAC by acquisition channel
# Direct has CAC = 0 → ratio becomes NULL (organic / non-paid)
q_ltv_cac = f"""
WITH user_revenue AS (
    SELECT
        user_id,
        SUM(amount) AS total_revenue
    FROM read_csv_auto('{txns_csv}')
    GROUP BY 1
),
user_base AS (
    SELECT
        u.user_id,
        u.acquisition_channel,
        u.cac,
        COALESCE(r.total_revenue, 0) AS ltv
    FROM read_csv_auto('{users_csv}') u
    LEFT JOIN user_revenue r ON u.user_id = r.user_id
)
SELECT
    acquisition_channel,
    COUNT(*) AS total_users,
    ROUND(AVG(cac), 2) AS avg_cac,
    ROUND(AVG(ltv), 2) AS avg_ltv,
    ROUND(AVG(ltv) / NULLIF(AVG(cac), 0), 2) AS ltv_cac_ratio
FROM user_base
GROUP BY 1
ORDER BY ltv_cac_ratio DESC NULLS LAST;
"""
ltv_cac_analysis = con.execute(q_ltv_cac).df()

# 3. User Engagement Segmentation
# Realistic thresholds for a simulated SaaS product:
#   Power User  = active on ≥ 20% of tenure days
#   Regular     = active on ≥ 8% of tenure days
#   Casual      = everyone else
q_engagement = f"""
WITH user_activity AS (
    SELECT
        user_id,
        COUNT(*) AS total_events,
        COUNT(DISTINCT date_trunc('day', timestamp)) AS active_days,
        COUNT(DISTINCT session_id) AS total_sessions
    FROM read_csv_auto('{events_csv}')
    GROUP BY 1
),
users AS (
    SELECT user_id, tenure_days FROM read_csv_auto('{users_csv}')
)
SELECT
    CASE
        WHEN a.active_days / NULLIF(u.tenure_days, 0) >= 0.20 THEN 'Power User'
        WHEN a.active_days / NULLIF(u.tenure_days, 0) >= 0.08 THEN 'Regular User'
        ELSE 'Casual User'
    END AS user_segment,
    COUNT(*) AS user_count,
    ROUND(AVG(a.total_events), 1) AS avg_events,
    ROUND(AVG(a.total_sessions), 1) AS avg_sessions
FROM users u
JOIN user_activity a ON u.user_id = a.user_id
GROUP BY 1
ORDER BY
    CASE
        WHEN user_segment = 'Power User' THEN 1
        WHEN user_segment = 'Regular User' THEN 2
        ELSE 3
    END;
"""
engagement_segments = con.execute(q_engagement).df()

# 4. Feature Adoption
q_feature_adoption = f"""
SELECT
    feature,
    COUNT(DISTINCT user_id) AS unique_users,
    ROUND(100.0 * COUNT(DISTINCT user_id) / (SELECT COUNT(*) FROM read_csv_auto('{users_csv}')), 2) AS adoption_rate_pct
FROM read_csv_auto('{events_csv}')
GROUP BY 1
ORDER BY unique_users DESC;
"""
feature_adoption = con.execute(q_feature_adoption).df()

# Persist
mrr_trends.to_csv(PROCESSED / "mrr_trends.csv", index=False)
ltv_cac_analysis.to_csv(PROCESSED / "ltv_cac_analysis.csv", index=False)
engagement_segments.to_csv(PROCESSED / "engagement_segments.csv", index=False)
feature_adoption.to_csv(PROCESSED / "feature_adoption.csv", index=False)

print("SQL Analytics completed.")
print("Engagement segments:")
print(engagement_segments.to_string(index=False))
print("\nLTV/CAC (Direct should show null ratio):")
print(ltv_cac_analysis.to_string(index=False))
