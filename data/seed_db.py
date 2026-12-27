import os
import random
from datetime import date, timedelta
import duckdb
import pandas as pd

os.makedirs("data", exist_ok=True)
DB_PATH = "data/sample_analytics.duckdb"

def generate_data():
    random.seed(42)

    # 1. Dimension: Providers
    specialties = ["Cardiology", "Orthopedics", "Oncology", "Primary Care", "Radiology"]
    states = ["TX", "CA", "FL", "NY", "IL"]
    providers = []
    for i in range(1, 21):
        providers.append({
            "provider_id": f"PRV-{i:03d}",
            "provider_name": f"HealthGroup {i:02d}",
            "specialty": random.choice(specialties),
            "state": random.choice(states),
            "network_status": random.choice(["In-Network", "In-Network", "Out-of-Network"]),
        })
    dim_providers = pd.DataFrame(providers)

    # 2. Dimension: Denial Reasons
    dim_denial_reasons = pd.DataFrame([
        {"denial_code": "CO-16", "category": "Missing Info", "description": "Claim lacks required documentation or modifier"},
        {"denial_code": "CO-50", "category": "Medical Necessity", "description": "Service deemed not medically necessary"},
        {"denial_code": "CO-97", "category": "Bundling", "description": "Benefit included in payment for another service"},
        {"denial_code": "PR-1", "category": "Deductible", "description": "Patient deductible responsibility"},
        {"denial_code": "CO-29", "category": "Timely Filing", "description": "Time limit for filing claim has expired"},
    ])

    # 3. Dimension: Payers / Plans
    dim_plans = pd.DataFrame([
        {"plan_id": "PLN-PPO", "plan_name": "Commercial PPO", "segment": "Employer"},
        {"plan_id": "PLN-HMO", "plan_name": "Commercial HMO", "segment": "Employer"},
        {"plan_id": "PLN-MED", "plan_name": "Medicare Advantage", "segment": "Senior"},
    ])

    # 4. Fact: Claims (1,200 claims over the past 12 months)
    start_date = date(2025, 10, 1)
    claims = []
    for i in range(1, 1201):
        svc_date = start_date + timedelta(days=random.randint(0, 364))
        prov = random.choice(providers)
        billed = round(random.uniform(150.0, 8500.0), 2)
        is_denied = random.random() < 0.24
        if is_denied:
            status = "Denied"
            denial_code = random.choice(dim_denial_reasons["denial_code"].tolist())
            paid = 0.0
        else:
            status = "Paid"
            denial_code = None
            paid = round(billed * random.uniform(0.65, 0.92), 2)

        claims.append({
            "claim_id": f"CLM-{i:05d}",
            "provider_id": prov["provider_id"],
            "plan_id": random.choice(dim_plans["plan_id"].tolist()),
            "service_date": svc_date,
            "status": status,
            "denial_code": denial_code,
            "billed_amount": billed,
            "paid_amount": paid,
            "days_to_adjudicate": random.randint(3, 45),
        })
    fact_claims = pd.DataFrame(claims)

    return dim_providers, dim_denial_reasons, dim_plans, fact_claims

def build_db():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    dim_providers, dim_denial_reasons, dim_plans, fact_claims = generate_data()

    con = duckdb.connect(DB_PATH)
    con.execute("CREATE TABLE dim_providers AS SELECT * FROM dim_providers")
    con.execute("CREATE TABLE dim_denial_reasons AS SELECT * FROM dim_denial_reasons")
    con.execute("CREATE TABLE dim_plans AS SELECT * FROM dim_plans")
    con.execute("CREATE TABLE fact_claims AS SELECT * FROM fact_claims")

    print("Database created successfully:", DB_PATH)
    for tbl in ["dim_providers", "dim_denial_reasons", "dim_plans", "fact_claims"]:
        cnt = con.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
        print(f"  - {tbl}: {cnt} rows")
    con.close()

if __name__ == "__main__":
    build_db()
