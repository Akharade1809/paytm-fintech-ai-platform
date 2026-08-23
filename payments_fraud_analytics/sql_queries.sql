-- Query 1: Chargeback impact
SELECT
    COUNT(*) AS chargeback_transaction_count,
    COUNT(DISTINCT user_id) AS unique_users_affected,
    SUM(amount_inr) AS total_chargeback_amount_inr
FROM transactions
WHERE status = 'chargeback';

-- Query 2: Burner-account chargeback fraud
SELECT
    t.transaction_id,
    t.user_id,
    u.signup_date,
    t.transaction_time,
    t.amount_inr,
    t.status,
    CAST(
        julianday(t.transaction_time) - julianday(u.signup_date)
        AS INTEGER
    ) AS account_age_days
FROM transactions t
INNER JOIN users u
    ON t.user_id = u.user_id
WHERE t.status = 'chargeback'
  AND julianday(t.transaction_time) >= julianday(u.signup_date)
  AND julianday(t.transaction_time) - julianday(u.signup_date) < 30
ORDER BY account_age_days ASC, t.transaction_id;

-- Query 3: Velocity attacks
SELECT
    user_id,
    datetime(
        (CAST(strftime('%s', transaction_time) AS INTEGER) / 600) * 600,
        'unixepoch'
    ) AS ten_minute_bucket,
    COUNT(*) AS transaction_count
FROM transactions
GROUP BY user_id, ten_minute_bucket
HAVING COUNT(*) >= 3
ORDER BY transaction_count DESC, user_id, ten_minute_bucket;

-- Query 4: High-risk transactions
SELECT DISTINCT
    transaction_id,
    user_id,
    merchant_id,
    amount_inr,
    payment_method,
    status,
    risk_score
FROM transactions
WHERE risk_score >= 90
ORDER BY risk_score DESC, amount_inr DESC
LIMIT 10;

-- Query 5: Merchants with high transaction volume
SELECT
    merchant_id,
    COUNT(*) AS transaction_count,
    SUM(amount_inr) AS total_amount_inr
FROM transactions
GROUP BY merchant_id
HAVING COUNT(*) >= 15
ORDER BY transaction_count DESC, merchant_id;

-- Query 6: Merchant transaction coverage
SELECT
    m.merchant_id,
    m.merchant_name,
    m.category,
    m.region,
    COUNT(t.transaction_id) AS transaction_count,
    COALESCE(SUM(t.amount_inr), 0) AS total_amount_inr
FROM merchants m
LEFT JOIN transactions t
    ON m.merchant_id = t.merchant_id
GROUP BY
    m.merchant_id,
    m.merchant_name,
    m.category,
    m.region
ORDER BY transaction_count DESC, m.merchant_id;

-- Query 7: High-risk chargeback transactions with merchant details
SELECT
    t.transaction_id,
    t.user_id,
    t.merchant_id,
    m.merchant_name,
    m.category,
    m.region,
    t.amount_inr,
    t.risk_score,
    t.status
FROM transactions t
INNER JOIN merchants m
    ON t.merchant_id = m.merchant_id
WHERE t.status = 'chargeback'
  AND t.risk_score >= 70
ORDER BY t.risk_score DESC, t.amount_inr DESC
LIMIT 10;