CREATE OR REPLACE VIEW v_segment_revenue AS
SELECT
    t.transaction_id,
    t.account_id,
    t.transaction_date,
    t.transaction_amount,
    t.transaction_type,
    t.channel,
    t.customer_age,
    t.customer_occupation,
    s.recency_days,
    s.frequency,
    s.monetary AS account_total_monetary,
    s.r_score,
    s.f_score,
    s.m_score,
    s.rfm_score,
    s.segment
FROM bank_transactions t
JOIN customer_segments s
    ON t.account_id = s.account_id;