import pandas as pd
from sqlalchemy import create_engine


engine = create_engine("postgresql+psycopg2://admin:admin123@localhost:5432/mldb")

df = pd.read_csv("data/telco_churn.csv")
df.columns = [c.lower() for c in df.columns]
df = df.rename(columns={
    "customerid": "customer_id",
    "seniorcitizen": "senior_citizen",
    "phoneservice": "phone_service",
    "internetservice": "internet_service",
    "paperlessbilling": "paperless_billing",
    "paymentmethod": "payment_method",
    "monthlycharges": "monthly_charges",
    "totalcharges": "total_charges",
})

# total_charges bazı satırlarda boş string, sayıya çevir
df["total_charges"] = pd.to_numeric(df["total_charges"], errors="coerce")

cols = ["customer_id", "gender", "senior_citizen", "partner", "dependents",
        "tenure", "phone_service", "internet_service", "contract",
        "paperless_billing", "payment_method", "monthly_charges",
        "total_charges", "churn"]

df[cols].to_sql("customers", engine, if_exists="append", index=False)
print("Yüklendi:", len(df), "satır")