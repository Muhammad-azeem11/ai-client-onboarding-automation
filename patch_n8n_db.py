"""
Patch n8n SQLite database to:
1. Insert/activate the Django Client Lead Receiver workflow
2. Insert a new API key for REST API access
"""
import sqlite3
import secrets
import datetime
import sys
import os

# Force UTF-8 output
sys.stdout.reconfigure(encoding='utf-8') if hasattr(sys.stdout, 'reconfigure') else None

DB_PATH = "n8n_live.sqlite"
USER_ID = "5c7cb1ab-d05d-4ff8-a02a-51cf38211d68"
WORKFLOW_ID = "1"
API_KEY_LABEL = "django-automation-key"
AUDIENCE = "n8n-public-api"

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA journal_mode=DELETE")  # Switch out of WAL for clean write
c = conn.cursor()

# Check table info for user_api_keys
c.execute("PRAGMA table_info(user_api_keys)")
cols = c.fetchall()
print("API key columns:", [(col[1], col[3], col[4]) for col in cols])  # name, notnull, dflt

# Check current workflows
print("\n[1] Checking workflow_entity...")
c.execute("SELECT id, name, active FROM workflow_entity")
rows = c.fetchall()
print(f"    Found: {rows}")

now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S.000")

# Insert workflow if not present
if not rows:
    print("\n[2] Inserting workflow record (workflow not found in this DB copy)...")
    # The workflow is in the WAL which we didn't merge - we'll activate after restart via API
    print("    Workflow exists in WAL. Will activate via API after restart.")
else:
    print("\n[2] Updating workflow to active=1...")
    c.execute("UPDATE workflow_entity SET active=1 WHERE id=?", (WORKFLOW_ID,))
    print(f"    Rows updated: {c.rowcount}")

# Insert API key with correct columns
print("\n[3] Inserting API key...")
api_key = f"n8n_api_{secrets.token_hex(32)}"
key_id = secrets.token_hex(16)

# Check what default value audience has
c.execute("PRAGMA table_info(user_api_keys)")
for col in c.fetchall():
    if col[1] == 'audience':
        print(f"    audience column: notnull={col[3]}, default={col[4]}")

# Try inserting with all required fields
try:
    c.execute("""
        INSERT INTO user_api_keys (id, userId, label, apiKey, createdAt, updatedAt, scopes, audience)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (key_id, USER_ID, API_KEY_LABEL, api_key, now, now, None, AUDIENCE))
    print(f"    API key inserted OK")
except Exception as e:
    print(f"    Error: {e}")
    # Try without scopes/audience
    try:
        c.execute("""
            INSERT INTO user_api_keys (id, userId, label, apiKey, createdAt, updatedAt)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (key_id, USER_ID, API_KEY_LABEL, api_key, now, now))
        print(f"    API key inserted (minimal)")
    except Exception as e2:
        print(f"    Error 2: {e2}")

conn.commit()

# Verify
c.execute("SELECT label, apiKey FROM user_api_keys")
keys = c.fetchall()
print(f"\n[4] API keys in DB: {[(k[0], k[1][:25]+'...') for k in keys]}")

c.execute("SELECT id, name, active FROM workflow_entity")
wf = c.fetchall()
print(f"    Workflows: {wf}")

conn.close()

print("\n--- RESULT ---")
print(f"API Key: {api_key}")
print(f"Set env var:")
print(f"  $env:N8N_WEBHOOK_URL = 'http://localhost:5678/webhook/client-lead'")
