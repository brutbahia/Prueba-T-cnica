import duckdb

conn = duckdb.connect('test.duckdb')
conn.execute('CREATE TABLE test (a INTEGER, b VARCHAR)')
conn.execute("INSERT INTO test VALUES (1, 'test')")
print('OK')
result = conn.execute("SELECT * FROM test").fetchall()
print(result)
conn.close()