import warnings

import oracledb
import pandas as pd

warnings.filterwarnings("ignore", category=UserWarning, module="pandas")

oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_23_26")

dsn = oracledb.makedsn("localhost", 1521, sid="xe")
with oracledb.connect(user="scott", password="tiger", dsn=dsn) as conn:
  df = pd.read_sql(
      """
        SELECT
            account_id,
            transaction_date,
            transaction_amount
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
)

# Lower recency_days = better (score 4 = most recent, 1 = oldest)
rfm["r_score"] = pd.qcut(
    rfm["recency_days"], q=4, labels=[4, 3, 2, 1], duplicates="drop"
).astype(int)
# Higher frequency & monetary = better (score 1 = lowest, 4 = highest)
rfm["f_score"] = pd.qcut(
    rfm["frequency"].rank(method="first"), q=4, labels=[1, 2, 3, 4]
).astype(int)
rfm["m_score"] = pd.qcut(
    rfm["monetary"].rank(method="first"), q=4, labels=[1, 2, 3, 4]
).astype(int)

rfm["rfm_score"] = rfm["r_score"] + rfm["f_score"] + rfm["m_score"]


def label_segment(row):
  if row["r_score"] >= 3 and row["f_score"] >= 3 and row["m_score"] >= 3:
    return "Champions"
  elif row["f_score"] >= 3 and row["m_score"] >= 3:
    return "Loyal High-Value"
  elif row["r_score"] <= 2 and row["m_score"] >= 3:
    return "At Risk High-Value"
  elif row["r_score"] >= 3:
    return "Recent / Growing"
  else:
    return "Low Engagement"


rfm["segment"] = rfm.apply(label_segment, axis=1)

summary = (
    rfm.groupby("segment", as_index=False)
    .agg(
        accounts=("account_id", "count"),
        avg_monetary=("monetary", "mean"),
        total_monetary=("monetary", "sum"),
    )
    .sort_values("total_monetary", ascending=False)
)

print(summary.to_string(index=False))