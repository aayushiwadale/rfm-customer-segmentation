import warnings

import oracledb
import pandas as pd

warnings.filterwarnings("ignore")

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

  rfm["r_score"] = pd.qcut(
      rfm["recency_days"], q=4, labels=[4, 3, 2, 1], duplicates="drop"
  ).astype(int)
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

  rows = list(
      zip(
          rfm["account_id"].astype(str),
          rfm["recency_days"].astype(int),
          rfm["frequency"].astype(int),
          rfm["monetary"].round(2).astype(float),
          rfm["r_score"].astype(int),
          rfm["f_score"].astype(int),
          rfm["m_score"].astype(int),
          rfm["rfm_score"].astype(int),
          rfm["segment"].astype(str),
      )
  )

  with conn.cursor() as cur:
    try:
      cur.execute("DROP TABLE customer_segments")
    except oracledb.DatabaseError:
      pass

    cur.execute("""
            CREATE TABLE customer_segments (
                account_id     VARCHAR2(30) PRIMARY KEY,
                recency_days   NUMBER(6),
                frequency      NUMBER(6),
                monetary       NUMBER(12, 2),
                r_score        NUMBER(2),
                f_score        NUMBER(2),
                m_score        NUMBER(2),
                rfm_score      NUMBER(2),
                segment        VARCHAR2(30)
            )
            """)

    cur.executemany(
        """
            INSERT INTO customer_segments (
                account_id, recency_days, frequency, monetary,
                r_score, f_score, m_score, rfm_score, segment
            )
            VALUES (:1, :2, :3, :4, :5, :6, :7, :8, :9)
            """,
        rows,
    )
  conn.commit()

print(f"Saved {len(rows)} segmented accounts to CUSTOMER_SEGMENTS.")