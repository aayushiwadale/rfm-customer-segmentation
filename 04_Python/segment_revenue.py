import oracledb

oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_23_26")

dsn = oracledb.makedsn("localhost", 1521, sid="xe")
with oracledb.connect(user="scott", password="tiger", dsn=dsn) as conn:
  with conn.cursor() as cur:
    cur.execute("""
            SELECT
                s.segment,
                t.transaction_type,
                COUNT(*) AS txn_count,
                SUM(t.transaction_amount) AS total_amount
            FROM customer_segments s
            JOIN bank_transactions t
                ON s.account_id = t.account_id
            GROUP BY s.segment, t.transaction_type
            ORDER BY s.segment, t.transaction_type
            """)
    for r in cur.fetchall():
      print(
          f"{r[0]:20s} | {r[1]:8s} | Txns: {r[2]:4d} | Amount: {r[3]:10.2f}"
      )