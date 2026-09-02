"""
04 — Churn prediction (Gradient Boosting)
Path-independent.
"""
from pathlib import Path
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import roc_auc_score, brier_score_loss

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
PROCESSED.mkdir(parents=True, exist_ok=True)

users = pd.read_csv(RAW / "users.csv")
events = pd.read_csv(RAW / "events.csv")
txns = pd.read_csv(RAW / "transactions.csv")

# Feature engineering
event_counts = events.groupby("user_id").size().rename("total_events")
feature_diversity = events.groupby("user_id")["feature"].nunique().rename("unique_features")
session_counts = events.groupby("user_id")["session_id"].nunique().rename("total_sessions")

events["timestamp"] = pd.to_datetime(events["timestamp"])
last_event = events.groupby("user_id")["timestamp"].max().rename("last_event")
ref_date = events["timestamp"].max()
recency = (ref_date - last_event).dt.days.rename("days_since_last_event")

user_ltv = txns.groupby("user_id")["amount"].sum().rename("ltv")

df = (
    users.merge(event_counts, on="user_id", how="left")
    .merge(feature_diversity, on="user_id", how="left")
    .merge(session_counts, on="user_id", how="left")
    .merge(recency, on="user_id", how="left")
    .merge(user_ltv, on="user_id", how="left")
)

df = df.fillna(
    {
        "total_events": 0,
        "unique_features": 0,
        "total_sessions": 0,
        "days_since_last_event": df["tenure_days"].max(),
        "ltv": 0,
    }
)

cat_cols = ["acquisition_channel", "region", "final_plan", "company_size"]
for col in cat_cols:
    le = LabelEncoder()
    df[col + "_enc"] = le.fit_transform(df[col])

features = [
    "total_events",
    "unique_features",
    "total_sessions",
    "days_since_last_event",
    "ltv",
    "tenure_days",
    "cac",
    "total_plan_changes",
] + [c + "_enc" for c in cat_cols]

X = df[features]
y = (df["status"] == "churned").astype(int)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model = GradientBoostingClassifier(
    n_estimators=200, learning_rate=0.05, max_depth=5, random_state=42
)
model.fit(X_train, y_train)

y_prob = model.predict_proba(X_test)[:, 1]
auc = roc_auc_score(y_test, y_prob)
brier = brier_score_loss(y_test, y_prob)

importances = pd.DataFrame(
    {"feature": features, "importance": model.feature_importances_}
).sort_values("importance", ascending=False)

importances.to_csv(PROCESSED / "ml_feature_importance.csv", index=False)
pd.DataFrame([{"auc": auc, "brier_score": brier}]).to_csv(
    PROCESSED / "ml_performance.csv", index=False
)

active_users = df[df["status"] == "active"].copy()
active_users["churn_probability"] = model.predict_proba(active_users[features])[:, 1]
at_risk = (
    active_users.sort_values("churn_probability", ascending=False)[
        ["user_id", "final_plan", "ltv", "churn_probability"]
    ]
    .head(100)
)
at_risk.to_csv(PROCESSED / "ml_at_risk_users.csv", index=False)

print(f"ML Pipeline completed. ROC-AUC: {auc:.4f}  Brier: {brier:.4f}")
