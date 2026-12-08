import oracledb

oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_23_26")

dsn = oracledb.makedsn("localhost", 1521, sid="xe")
with oracledb.connect(user="scott", password="tiger", dsn=dsn) as conn:
  with conn.cursor() as cur:
    cur.execute("""
            SELECT
                COUNT(*),
                COUNT(DISTINCT account_id),
                MIN(transaction_date),
                MAX(transaction_date),
                SUM(transaction_amount)
            FROM bank_transactions
            """)
    row = cur.fetchone()
    print(
        f"Rows: {row[0]} | Accounts: {row[1]} | "
        f"Range: {row[2]} to {row[3]} | Total Amount: {row[4]:.2f}"
    )