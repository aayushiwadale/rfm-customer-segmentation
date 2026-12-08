import oracledb

oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_23_26")

dsn = oracledb.makedsn("localhost", 1521, sid="xe")
conn = oracledb.connect(
    user="scott",
    password="tiger",
    dsn=dsn,
)
print("Connected to Oracle version:", conn.version)
conn.close()