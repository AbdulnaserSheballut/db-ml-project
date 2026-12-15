import time
import pandas as pd
from sqlalchemy import create_engine, text
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, precision_score,
                             recall_score, f1_score, confusion_matrix)

engine = create_engine("postgresql+psycopg2://admin:admin123@localhost:5432/mldb")

# 1) VERİYİ VERİTABANINDAN ÇEK (SQL sorgusu)
query = """
SELECT customer_id, gender, senior_citizen, tenure, contract,
       internet_service, payment_method, monthly_charges,
       total_charges, churn
FROM customers
WHERE total_charges IS NOT NULL;
"""
t0 = time.time()
df = pd.read_sql(query, engine)
query_time = time.time() - t0
print(f"DB'den çekildi: {len(df)} satır, süre: {query_time:.3f} sn")

# 2) ÖN İŞLEME
y = (df["churn"] == "Yes").astype(int)
X = df.drop(columns=["churn", "customer_id"])

num_cols = ["tenure", "monthly_charges", "total_charges"]
cat_cols = ["gender", "contract", "internet_service", "payment_method"]

preprocess = ColumnTransformer([
    ("num", StandardScaler(), num_cols),
    ("cat", OneHotEncoder(handle_unknown="ignore"), cat_cols),
], remainder="passthrough")

# 3) TRAIN / TEST AYIRMA
X_train, X_test, y_train, y_test, id_train, id_test = train_test_split(
    X, y, df["customer_id"], test_size=0.2, random_state=42, stratify=y
)

# 4) MODELLER
models = {
    "RandomForest": RandomForestClassifier(n_estimators=200, random_state=42),
    "LogisticRegression": LogisticRegression(max_iter=1000),
}

# Eski sonuçları temizle (script tekrar çalışırsa çift kayıt olmasın)
with engine.begin() as conn:
    conn.execute(text("TRUNCATE predictions, model_metrics RESTART IDENTITY"))

# 5) EĞİT, TEST ET, DB'YE YAZ
for name, clf in models.items():
    pipe = Pipeline([("prep", preprocess), ("clf", clf)])

    t0 = time.time()
    pipe.fit(X_train, y_train)
    train_time = time.time() - t0

    y_pred = pipe.predict(X_test)
    y_proba = pipe.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)

    print(f"\n=== {name} ===")
    print(f"Accuracy : {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall   : {rec:.4f}")
    print(f"F1-score : {f1:.4f}")
    print(f"Eğitim süresi: {train_time:.3f} sn")
    print("Confusion matrix:\n", confusion_matrix(y_test, y_pred))

    # Tahminleri DB'ye yaz
    pred_df = pd.DataFrame({
        "customer_id": id_test.values,
        "model_name": name,
        "predicted_churn": y_pred,
        "churn_probability": y_proba.round(4),
    })
    pred_df.to_sql("predictions", engine, if_exists="append", index=False)

    # Metrikleri DB'ye yaz
    with engine.begin() as conn:
        conn.execute(text("""
            INSERT INTO model_metrics
            (model_name, accuracy, precision_, recall, f1_score, train_time_sec)
            VALUES (:n, :a, :p, :r, :f, :t)
        """), {"n": name, "a": float(acc), "p": float(prec),
               "r": float(rec), "f": float(f1), "t": float(train_time)})

print("\nTamamlandı: tahminler ve metrikler veritabanına yazıldı.")