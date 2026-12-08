import oracledb

oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_23_26")

dsn = oracledb.makedsn("localhost", 1521, sid="xe")
with oracledb.connect(user="scott", password="tiger", dsn=dsn) as conn:
  with conn.cursor() as cur:
    cur.execute("""
            SELECT
                transaction_type,
                channel,
                COUNT(*) AS txn_count,
                SUM(transaction_amount) AS total_amt
            FROM bank_transactions
            GROUP BY transaction_type, channel
            ORDER BY transaction_type, total_amt DESC
            """)
    for r in cur.fetchall():
      print(f"{r[0]:10s} | {r[1]:10s} | Count: {r[2]:4d} | Amount: {r[3]:10.2f}")