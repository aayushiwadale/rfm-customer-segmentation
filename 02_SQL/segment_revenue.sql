SELECT
    s.segment,
    t.transaction_type,
    t.channel,
    COUNT(*) AS txn_count,
    SUM(t.transaction_amount) AS total_amount
FROM customer_segments s
JOIN bank_transactions t
    ON s.account_id = t.account_id
GROUP BY s.segment, t.transaction_type, t.channel
ORDER BY s.segment, total_amount DESC;