"""
Insert a temporary API key into n8n's database, then use it to:
1. Activate the Django Client Lead Receiver workflow
2. Verify the production webhook works
3. Set N8N_WEBHOOK_URL in Django environment
"""
import sqlite3
import secrets
import json
import urllib.request
import urllib.error
import datetime

# ─── Config ─────────────────────────────────────────────────────────────────
DB_PATH = "n8n_db_backup.sqlite"
USER_ID = "5c7cb1ab-d05d-4ff8-a02a-51cf38211d68"
WORKFLOW_ID = "1"
N8N_BASE = "http://localhost:5678"
WEBHOOK_PATH = "client-lead"
API_KEY_LABEL = "django-automation-key"

def insert_api_key(db_path, user_id, label):
    """Insert a new API key into n8n's database and return the key value."""
    api_key = f"n8n_api_{secrets.token_hex(32)}"
    key_id = secrets.token_hex(16)
    now = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S.000")
    
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA wal_checkpoint(FULL)")
    try:
        conn.execute("""
            INSERT INTO user_api_keys (id, userId, label, apiKey, createdAt, updatedAt, scopes, audience)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (key_id, user_id, label, api_key, now, now, None, None))
        conn.commit()
        print(f"  ✅ API key inserted: {api_key[:20]}...")
        return api_key
    except Exception as e:
        print(f"  ❌ Failed to insert key: {e}")
        return None
    finally:
        conn.close()

def make_request(url, method="GET", data=None, headers=None):
    """Simple HTTP request helper."""
    if headers is None:
        headers = {}
    if data is not None:
        if isinstance(data, dict):
            data = json.dumps(data).encode("utf-8")
            headers.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8")

def main():
    print("=" * 60)
    print(" n8n Workflow Activation Script")
    print("=" * 60)
    
    print("\n[1] Inserting API key into n8n database...")
    api_key = insert_api_key(DB_PATH, USER_ID, API_KEY_LABEL)
    if not api_key:
        print("Failed to create API key. Exiting.")
        return
    
    print("\n[2] Testing API key against n8n API...")
    status, body = make_request(
        f"{N8N_BASE}/api/v1/workflows",
        headers={"X-N8N-API-KEY": api_key}
    )
    print(f"  API status: {status}")
    if status != 200:
        print(f"  ⚠️  API key not accepted yet: {body[:200]}")
        print("  Note: n8n may need to reload — the key was written to the live DB")
    else:
        print(f"  ✅ API key accepted!")
    
    print(f"\n[3] Activating workflow ID={WORKFLOW_ID} via REST API...")
    status, body = make_request(
        f"{N8N_BASE}/api/v1/workflows/{WORKFLOW_ID}/activate",
        method="PATCH",
        headers={"X-N8N-API-KEY": api_key}
    )
    print(f"  Activate status: {status}")
    print(f"  Response: {body[:300]}")
    
    print(f"\n[4] Testing production webhook URL...")
    webhook_url = f"{N8N_BASE}/webhook/{WEBHOOK_PATH}"
    test_payload = {
        "id": 9999,
        "name": "Test Client - n8n Integration",
        "email": "testclient@example.com",
        "phone": "+92 333 0000000",
        "company": "Test Company Ltd",
        "service_type": "agentic_ai",
        "service_type_display": "Agentic AI / LLM Integration",
        "budget_range": "5k_10k",
        "budget_range_display": "$5,000 – $10,000",
        "deadline": "2026-09-30",
        "message": "We need an AI agent to automate our client onboarding using n8n and Django.",
        "status": "new",
        "status_display": "New",
        "source": "portfolio_form",
        "source_display": "Portfolio Contact Form",
        "notes": "",
        "created_at": "2026-08-09T12:00:00+05:00",
        "updated_at": "2026-08-09T12:00:00+05:00",
        "tasks": []
    }
    status, body = make_request(webhook_url, method="POST", data=test_payload)
    print(f"  Webhook status: {status}")
    print(f"  Webhook response: {body[:300]}")
    
    if status == 200:
        print("\n  ✅ n8n received the Django lead successfully!")
        print(f"\n  Django env variable to set:")
        print(f'  $env:N8N_WEBHOOK_URL = "{webhook_url}"')
    else:
        print(f"\n  ⚠️  Webhook not yet active (status {status})")
        print(f"  API key created: {api_key}")
    
    print("\n" + "=" * 60)
    print(f"  API Key (save this): {api_key}")
    print("=" * 60)

if __name__ == "__main__":
    main()
