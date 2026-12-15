CREATE TABLE customers (
    customer_id       VARCHAR(20) PRIMARY KEY,
    gender            VARCHAR(10),
    senior_citizen    SMALLINT,
    partner           VARCHAR(3),
    dependents        VARCHAR(3),
    tenure            INTEGER,
    phone_service     VARCHAR(3),
    internet_service  VARCHAR(20),
    contract          VARCHAR(20),
    paperless_billing VARCHAR(3),
    payment_method    VARCHAR(40),
    monthly_charges   NUMERIC(8,2),
    total_charges     NUMERIC(10,2),
    churn             VARCHAR(3)
);

CREATE TABLE predictions (
    prediction_id     SERIAL PRIMARY KEY,
    customer_id       VARCHAR(20) REFERENCES customers(customer_id),
    model_name        VARCHAR(50),
    predicted_churn   SMALLINT,
    churn_probability NUMERIC(5,4),
    created_at        TIMESTAMP DEFAULT NOW()
);

CREATE TABLE model_metrics (
    metric_id      SERIAL PRIMARY KEY,
    model_name     VARCHAR(50),
    accuracy       NUMERIC(5,4),
    precision_     NUMERIC(5,4),
    recall         NUMERIC(5,4),
    f1_score       NUMERIC(5,4),
    train_time_sec NUMERIC(8,3),
    created_at     TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_customers_contract ON customers(contract);
CREATE INDEX idx_predictions_customer ON predictions(customer_id);