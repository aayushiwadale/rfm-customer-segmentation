import oracledb
import pandas as pd

oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_23_26")

df = pd.read_csv(r"..\01_Data\raw data\bank_transactions_data_2.csv")

df["TransactionDate"] = pd.to_datetime(df["TransactionDate"], dayfirst=True)
df = df.dropna(
    subset=["TransactionID", "AccountID", "TransactionAmount", "TransactionDate"]
)

rows = list(
    zip(
        df["TransactionID"].astype(str),
        df["AccountID"].astype(str),
        df["TransactionAmount"].astype(float),
        df["TransactionType"].astype(str),
        df["Channel"].astype(str),
        df["CustomerAge"].astype(int),
        df["CustomerOccupation"].astype(str),
        df["TransactionDate"].dt.to_pydatetime(),
    )
)

dsn = oracledb.makedsn("localhost", 1521, sid="xe")
with oracledb.connect(user="scott", password="tiger", dsn=dsn) as conn:
  with conn.cursor() as cur:
    cur.executemany(
        """
            INSERT INTO bank_transactions (
                transaction_id,
                account_id,
                transaction_amount,
                transaction_type,
                channel,
                customer_age,
                customer_occupation,
                transaction_date
            )
            VALUES (:1, :2, :3, :4, :5, :6, :7, :8)
            """,
        rows,
    )
  conn.commit()

print(f"Loaded {len(rows)} rows into BANK_TRANSACTIONS.")