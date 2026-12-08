CREATE TABLE bank_transactions (
    transaction_id       VARCHAR2(50),
    account_id           VARCHAR2(50),
    transaction_amount   NUMBER(12, 2),
    transaction_type     VARCHAR2(20),
    channel              VARCHAR2(50),
    customer_age         NUMBER(3),
    customer_occupation  VARCHAR2(100),
    transaction_date     DATE
);