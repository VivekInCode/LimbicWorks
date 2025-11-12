import sqlite3

conn = sqlite3.connect("service1.db")
cursor = conn.cursor()

# list all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("Tables:", tables)

# example: show rows from first table
if tables:
    table_name = tables[0][0]
    print(f"\nSample rows from table: {table_name}")
    cursor.execute(f"SELECT * FROM {table_name} LIMIT 5;")
    for row in cursor.fetchall():
        print(row)

conn.close()
