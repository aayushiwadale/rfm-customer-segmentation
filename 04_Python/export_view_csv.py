from pathlib import Path
import oracledb
import pandas as pd

oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_23_26")

out_dir = Path(r"C:\Users\Admin\Desktop\rfm-customer-segmentation\01_Data\processed")
out_dir.mkdir(parents=True, exist_ok=True)

dsn = oracledb.makedsn("localhost", 1521, sid="xe")
with oracledb.connect(user="scott", password="tiger", dsn=dsn) as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM v_segment_revenue")
        cols = [d[0].lower() for d in cur.description]
        rows = cur.fetchall()

df = pd.DataFrame(rows, columns=cols)
out_file = out_dir / "segment_revenue.csv"
df.to_csv(out_file, index=False)

print(f"Exported {len(df)} rows and {len(df.columns)} columns to {out_file}")