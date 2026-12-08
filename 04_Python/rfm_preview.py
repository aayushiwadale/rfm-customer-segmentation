import oracledb
import pandas as pd

oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_23_26")

dsn = oracledb.makedsn("localhost", 1521, sid="xe")
with oracledb.connect(user="scott", password="tiger", dsn=dsn) as conn:
  df = pd.read_sql(
      """
        SELECT
            account_id,
            transaction_date,
            transaction_amount,
            transaction_type
        FROM bank_transactions
        """,
      conn,
  )

df.columns = [c.lower() for c in df.columns]
df["transaction_date"] = pd.to_datetime(df["transaction_date"])

ref_date = pd.Timestamp("2024-01-02")

rfm = (
    df.groupby("account_id", as_index=False)
    .agg(
        last_txn=("transaction_date", "max"),
        frequency=("transaction_amount", "count"),
        monetary=("transaction_amount", "sum"),
    )
    .assign(recency_days=lambda x: (ref_date - x["last_txn"]).dt.days)
    [["account_id", "recency_days", "frequency", "monetary"]]
    .sort_values("monetary", ascending=False)
)

print(f"Total accounts in RFM table: {len(rfm)}")
print(rfm.head(10).to_string(index=False))