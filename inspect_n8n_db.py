import sqlite3
import hashlib
import secrets
import json

conn = sqlite3.connect('n8n_db_backup.sqlite')
conn.execute("PRAGMA wal_checkpoint(FULL)")
c = conn.cursor()

# Get table schema for user
c.execute("PRAGMA table_info([user])")
cols = c.fetchall()
print("User columns:", [col[1] for col in cols])

# Get users
c.execute("SELECT id, email FROM [user]")
users = c.fetchall()
print("Users:", users)

# Get API keys structure
c.execute("PRAGMA table_info(user_api_keys)")
key_cols = c.fetchall()
print("API key columns:", [col[1] for col in key_cols])

# Get existing API keys
c.execute("SELECT * FROM user_api_keys")
keys = c.fetchall()
print("Existing API Keys:", keys)

conn.close()
