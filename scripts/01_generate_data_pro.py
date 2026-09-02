from pathlib import Path
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random
import uuid

# Set seed for reproducibility
np.random.seed(42)
random.seed(42)

ROOT = Path(__file__).resolve().parent.parent  # northpeak-pro/
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

# Configuration
N_USERS = 10000
START_DATE = datetime(2025, 1, 1)
END_DATE = datetime(2026, 6, 30)  # 1.5 years of data
TOTAL_DAYS = (END_DATE - START_DATE).days

CHANNELS = ["Organic Search", "Paid Social", "Referral", "Content/SEO", "Paid Search", "Partnership", "Direct"]
CHANNEL_WEIGHTS = [0.25, 0.20, 0.15, 0.12, 0.13, 0.05, 0.10]
CHANNEL_CAC = {
    "Organic Search": 5, "Paid Social": 45, "Referral": 15,
    "Content/SEO": 12, "Paid Search": 35, "Partnership": 25, "Direct": 0
}
CHANNEL_QUALITY = {
    "Organic Search": 1.1, "Paid Social": 0.75, "Referral": 1.4,
    "Content/SEO": 1.2, "Paid Search": 0.8, "Partnership": 1.0, "Direct": 0.9
}

REGIONS = ["North America", "Europe", "Asia Pacific", "Latin America", "Middle East/Africa"]
REGION_WEIGHTS = [0.40, 0.25, 0.20, 0.10, 0.05]

PLANS = ["Free", "Starter", "Growth", "Pro", "Enterprise"]
PLAN_PRICE = {"Free": 0, "Starter": 29, "Growth": 79, "Pro": 149, "Enterprise": 499}
PLAN_WEIGHTS = [0.40, 0.30, 0.15, 0.10, 0.05]

# ---------- USERS ----------
def generate_users(n):
    users = []
    for i in range(n):
        uid = str(uuid.uuid4())[:8]
        # Seasonal signup trend
        day_offset = int(np.clip(np.random.beta(2, 1.5) * TOTAL_DAYS, 0, TOTAL_DAYS - 1))
        signup_date = START_DATE + timedelta(days=day_offset)
        channel = np.random.choice(CHANNELS, p=CHANNEL_WEIGHTS)
        region = np.random.choice(REGIONS, p=REGION_WEIGHTS)
        company_size = np.random.choice(
            ["1-10", "11-50", "51-200", "201-1000", "1000+"],
            p=[0.35, 0.30, 0.20, 0.10, 0.05]
        )
        users.append({
            "user_id": uid,
            "signup_date": signup_date,
            "acquisition_channel": channel,
            "region": region,
            "company_size": company_size,
            "cac": CHANNEL_CAC[channel] * np.random.uniform(0.8, 1.2)
        })
    return pd.DataFrame(users)

users_df = generate_users(N_USERS)

# ---------- SUBSCRIPTIONS & CHURN ----------
def simulate_lifecycle(users):
    lifecycle = []
    for _, u in users.iterrows():
        current_plan = np.random.choice(PLANS, p=PLAN_WEIGHTS)
        status = "active"
        start = u.signup_date
        days_observed = (END_DATE - start).days
        
        # Base churn hazard
        plan_factor = {"Free": 0.15, "Starter": 0.08, "Growth": 0.04, "Pro": 0.02, "Enterprise": 0.01}[current_plan]
        channel_factor = 1 / CHANNEL_QUALITY[u.acquisition_channel]
        size_factor = {"1-10": 1.3, "11-50": 1.1, "51-200": 0.9, "201-1000": 0.7, "1000+": 0.5}[u.company_size]
        base_hazard = plan_factor * channel_factor * size_factor
        
        t = 0
        churn_date = None
        plan_history = [(start, current_plan)]
        
        while t < days_observed:
            step = min(30, days_observed - t)
            t += step
            
            # Random events
            if status == "active":
                # Upgrade/Downgrade
                if np.random.rand() < 0.03:
                    idx = PLANS.index(current_plan)
                    if np.random.rand() < 0.7 and idx < len(PLANS) - 1:
                        current_plan = PLANS[idx + 1]
                        plan_history.append((start + timedelta(days=t), current_plan))
                        base_hazard *= 0.8
                    elif idx > 0:
                        current_plan = PLANS[idx - 1]
                        plan_history.append((start + timedelta(days=t), current_plan))
                        base_hazard *= 1.2
                
                # Churn check
                if np.random.rand() < base_hazard:
                    status = "churned"
                    churn_date = start + timedelta(days=t)
                    break
        
        lifecycle.append({
            "user_id": u.user_id,
            "final_plan": current_plan,
            "status": status,
            "churn_date": churn_date,
            "tenure_days": (churn_date - start).days if churn_date else days_observed,
            "total_plan_changes": len(plan_history) - 1
        })
    return pd.DataFrame(lifecycle)

lifecycle_df = simulate_lifecycle(users_df)
users_full = users_df.merge(lifecycle_df, on="user_id")

# ---------- EVENTS ----------
FEATURES = ["dashboard_view", "report_run", "api_call", "user_invite", "setting_change", "export", "support_ticket"]

def generate_events(users):
    events = []
    for _, u in users.iterrows():
        tenure = max(u.tenure_days, 1)
        # Engagement level based on plan and status
        engagement = np.random.uniform(0.2, 1.5)
        if u.status == "churned":
            engagement *= 0.5
        
        n_sessions = int(np.clip(np.random.poisson(engagement * (tenure / 5)), 1, tenure * 2))
        session_days = np.random.choice(range(tenure), size=min(n_sessions, tenure), replace=False)
        
        for d in session_days:
            session_date = u.signup_date + timedelta(days=int(d))
            n_actions = np.random.poisson(3) + 1
            for _ in range(n_actions):
                events.append({
                    "event_id": str(uuid.uuid4())[:12],
                    "user_id": u.user_id,
                    "timestamp": session_date + timedelta(minutes=random.randint(0, 1440)),
                    "feature": np.random.choice(FEATURES, p=[0.4, 0.2, 0.15, 0.1, 0.05, 0.05, 0.05]),
                    "session_id": str(uuid.uuid4())[:8]
                })
    return pd.DataFrame(events)

events_df = generate_events(users_full)

# ---------- TRANSACTIONS ----------
def generate_transactions(users):
    txns = []
    for _, u in users.iterrows():
        if u.final_plan == "Free" and u.total_plan_changes == 0:
            continue
        
        n_months = max(1, int(u.tenure_days / 30))
        price = PLAN_PRICE[u.final_plan]
        if price == 0: continue
        
        for i in range(n_months):
            txn_date = u.signup_date + timedelta(days=i*30 + random.randint(0, 5))
            if txn_date > END_DATE: break
            
            txns.append({
                "txn_id": str(uuid.uuid4())[:10],
                "user_id": u.user_id,
                "date": txn_date,
                "amount": price,
                "type": "subscription"
            })
    return pd.DataFrame(txns)

txns_df = generate_transactions(users_full)

# Save
users_full.to_csv(RAW / "users.csv", index=False)
events_df.to_csv(RAW / "events.csv", index=False)
txns_df.to_csv(RAW / "transactions.csv", index=False)

print(f"Generated {len(users_full)} users, {len(events_df)} events, {len(txns_df)} transactions.")
