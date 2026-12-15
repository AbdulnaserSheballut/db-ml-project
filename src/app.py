import streamlit as st
import pandas as pd
from sqlalchemy import create_engine

st.set_page_config(page_title="Churn Tahmin Paneli", layout="wide")

@st.cache_resource
def get_engine():
    return create_engine("postgresql+psycopg2://admin:admin123@localhost:5432/mldb")

engine = get_engine()

st.title("Müşteri Kaybı (Churn) Tahmin Paneli")
st.caption("Veri kaynağı: PostgreSQL | Modeller: Random Forest, Logistic Regression")

# --- 1) Genel özet ---
summary = pd.read_sql("""
    SELECT
        (SELECT COUNT(*) FROM customers)   AS toplam_musteri,
        (SELECT COUNT(*) FROM predictions) AS toplam_tahmin,
        (SELECT COUNT(*) FROM model_metrics) AS model_sayisi
""", engine)
c1, c2, c3 = st.columns(3)
c1.metric("Toplam müşteri", int(summary.toplam_musteri[0]))
c2.metric("Kayıtlı tahmin", int(summary.toplam_tahmin[0]))
c3.metric("Model sayısı", int(summary.model_sayisi[0]))

# --- 2) Model karşılaştırması ---
st.subheader("Model Performans Karşılaştırması")
metrics = pd.read_sql("""
    SELECT model_name AS model,
           accuracy, precision_ AS precision, recall, f1_score,
           train_time_sec AS egitim_suresi_sn
    FROM model_metrics
    ORDER BY f1_score DESC
""", engine)
st.dataframe(metrics, use_container_width=True)

chart_df = metrics.melt(id_vars="model",
                        value_vars=["accuracy", "precision", "recall", "f1_score"],
                        var_name="metrik", value_name="deger")
st.bar_chart(chart_df, x="metrik", y="deger", color="model", stack=False)

# --- 3) Yüksek riskli müşteriler ---
st.subheader("Yüksek Riskli Müşteriler")
col_a, col_b = st.columns(2)
model_choice = col_a.selectbox("Model", ["RandomForest", "LogisticRegression"])
threshold = col_b.slider("Risk eşiği", 0.0, 1.0, 0.7, 0.05)

risky = pd.read_sql("""
    SELECT p.customer_id, p.churn_probability AS risk_olasiligi,
           p.predicted_churn AS tahmin, c.churn AS gercek,
           c.contract AS sozlesme, c.tenure AS sure_ay,
           c.monthly_charges AS aylik_ucret
    FROM predictions p
    JOIN customers c USING (customer_id)
    WHERE p.model_name = %(m)s AND p.churn_probability >= %(t)s
    ORDER BY p.churn_probability DESC
    LIMIT 100
""", engine, params={"m": model_choice, "t": threshold})
st.write(f"{len(risky)} müşteri listelendi (en fazla 100)")
st.dataframe(metrics, width="stretch")

# --- 4) Sözleşme tipine göre risk ---
st.subheader("Sözleşme Tipine Göre Ortalama Risk")
by_contract = pd.read_sql("""
    SELECT c.contract AS sozlesme,
           ROUND(AVG(p.churn_probability)::numeric, 3) AS ortalama_risk
    FROM predictions p
    JOIN customers c USING (customer_id)
    WHERE p.model_name = %(m)s
    GROUP BY c.contract
    ORDER BY ortalama_risk DESC
""", engine, params={"m": model_choice})
st.bar_chart(by_contract.set_index("sozlesme"))