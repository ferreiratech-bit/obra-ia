import sqlite3

conn = sqlite3.connect('obras.db')

conn.execute('''
CREATE TABLE obras (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    obra TEXT,
    cliente TEXT,
    valor REAL
)
''')

conn.close()

print("Banco criado com sucesso!")