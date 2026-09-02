"""
03 — Cohort retention, statistical tests, funnel analysis
Path-independent.
"""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
PROCESSED.mkdir(parents=True, exist_ok=True)

users = pd.read_csv(RAW / "users.csv")
events = pd.read_csv(RAW / "events.csv")
txns = pd.read_csv(RAW / "transactions.csv")

# 1. Cohort Analysis (Monthly)
users["signup_month"] = pd.to_datetime(users["signup_date"]).dt.to_period("M")
events["event_month"] = pd.to_datetime(events["timestamp"]).dt.to_period("M")

cohort_data = users.merge(events, on="user_id")
cohort_data["month_offset"] = (
    cohort_data["event_month"].astype(int) - cohort_data["signup_month"].astype(int)
)

cohort_pivot = cohort_data.pivot_table(
    index="signup_month",
    columns="month_offset",
    values="user_id",
    aggfunc=pd.Series.nunique,
)

cohort_size = cohort_pivot.iloc[:, 0]
retention_matrix = cohort_pivot.divide(cohort_size, axis=0)
retention_matrix.to_csv(PROCESSED / "cohort_retention.csv")

# 2. Statistical tests
user_ltv = (
    txns.groupby("user_id")["amount"]
    .sum()
    .reset_index()
    .rename(columns={"amount": "ltv"})
)
users_with_ltv = users.merge(user_ltv, on="user_id", how="left").fillna({"ltv": 0})

plan_groups = [
    group["ltv"].values for _, group in users_with_ltv.groupby("final_plan")
]
f_stat, p_val_anova = stats.f_oneway(*plan_groups)

user_events = events.groupby("user_id").size().reset_index(name="event_count")
users_stats = users.merge(user_events, on="user_id", how="left").fillna(
    {"event_count": 0}
)
users_stats["is_churned"] = (users_stats["status"] == "churned").astype(int)
corr_stat, p_val_corr = stats.pointbiserialr(
    users_stats["is_churned"], users_stats["event_count"]
)

stats_summary = pd.DataFrame(
    [
        {
            "test": "ANOVA: Plan Type vs LTV",
            "statistic": f_stat,
            "p_value": p_val_anova,
        },
        {
            "test": "Point-Biserial: Churn vs Event Count",
            "statistic": corr_stat,
            "p_value": p_val_corr,
        },
    ]
)
stats_summary.to_csv(PROCESSED / "stats_summary.csv", index=False)

# 3. Funnel Analysis
user_funnel = pd.DataFrame({"user_id": users["user_id"]})
user_funnel["signup"] = 1
user_funnel["first_session"] = (
    user_funnel["user_id"].isin(events["user_id"].unique()).astype(int)
)
user_funnel["active_5_plus"] = (
    user_funnel["user_id"]
    .isin(user_events[user_events["event_count"] >= 5]["user_id"])
    .astype(int)
)
user_funnel["invited_user"] = (
    user_funnel["user_id"]
    .isin(events[events["feature"] == "user_invite"]["user_id"].unique())
    .astype(int)
)
user_funnel["is_paid"] = (
    user_funnel["user_id"].isin(txns["user_id"].unique()).astype(int)
)

funnel_summary = (
    user_funnel[["signup", "first_session", "active_5_plus", "invited_user", "is_paid"]]
    .sum()
    .reset_index()
)
funnel_summary.columns = ["step", "user_count"]
funnel_summary["conversion_rate"] = (
    funnel_summary["user_count"] / funnel_summary["user_count"].shift(1)
)
funnel_summary.to_csv(PROCESSED / "funnel_analysis.csv", index=False)

print("Stats and Cohort Analysis completed.")
print(stats_summary.to_string(index=False))
