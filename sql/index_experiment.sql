\timing on

CREATE TABLE customers_big AS
SELECT c.*, g AS copy_no
FROM customers c CROSS JOIN generate_series(1,100) g;
ANALYZE customers_big;

\echo ===== INDEKSSIZ (1. calistirma) =====
EXPLAIN ANALYZE SELECT * FROM customers_big WHERE contract = 'Month-to-month';
\echo ===== INDEKSSIZ (2. calistirma) =====
EXPLAIN ANALYZE SELECT * FROM customers_big WHERE contract = 'Month-to-month';

CREATE INDEX idx_big_contract ON customers_big(contract);
ANALYZE customers_big;

\echo ===== INDEKSLI (1. calistirma) =====
EXPLAIN ANALYZE SELECT * FROM customers_big WHERE contract = 'Month-to-month';
\echo ===== INDEKSLI (2. calistirma) =====
EXPLAIN ANALYZE SELECT * FROM customers_big WHERE contract = 'Month-to-month';

DROP TABLE customers_big;