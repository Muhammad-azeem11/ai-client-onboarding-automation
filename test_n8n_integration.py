"""
Script to:
1. Log into n8n via REST API session
2. Activate the Django Lead workflow
3. Set the N8N_WEBHOOK_URL env variable for testing
4. Send a test lead to verify the full pipeline
"""
import json
import os
import sys
import urllib.request
import urllib.error
import urllib.parse

N8N_BASE = "http://localhost:5678"
WORKFLOW_ID = "1"
WEBHOOK_PATH = "client-lead"

def make_request(url, method="GET", data=None, headers=None, cookies=None):
    """Simple HTTP request helper."""
    if headers is None:
        headers = {}
    if data is not None:
        if isinstance(data, dict):
            data = json.dumps(data).encode("utf-8")
            headers.setdefault("Content-Type", "application/json")
    
    if cookies:
        cookie_str = "; ".join(f"{k}={v}" for k, v in cookies.items())
        headers["Cookie"] = cookie_str
    
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode("utf-8")
            resp_cookies = {}
            set_cookie = resp.headers.get("Set-Cookie", "")
            if set_cookie:
                for part in set_cookie.split(";"):
                    part = part.strip()
                    if "=" in part:
                        k, v = part.split("=", 1)
                        resp_cookies[k.strip()] = v.strip()
            return resp.status, body, resp_cookies
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        return e.code, body, {}

def activate_workflow_via_login():
    """Attempt to activate workflow using n8n browser session cookie."""
    print("[1] Checking n8n health...")
    status, body, _ = make_request(f"{N8N_BASE}/healthz")
    print(f"    Health: {status}")
    
    print("\n[2] Attempting login to n8n REST API...")
    # Try default owner credentials - these need to be configured
    creds_to_try = [
        {"email": "muhammadazeemzahid1@gmail.com", "password": ""},
    ]
    
    session_cookies = None
    for cred in creds_to_try:
        if not cred["password"]:
            continue
        status, body, cookies = make_request(
            f"{N8N_BASE}/rest/login",
            method="POST",
            data=cred
        )
        print(f"    Login attempt status: {status}")
        if status == 200:
            session_cookies = cookies
            print("    Login successful!")
            break
    
    if not session_cookies:
        print("\n[!] Cannot auto-login — password not provided.")
        print("    The workflow is IMPORTED but needs manual activation.")
        print("    See instructions below.")
        return False
    
    print("\n[3] Activating workflow...")
    status, body, _ = make_request(
        f"{N8N_BASE}/rest/workflows/{WORKFLOW_ID}/activate",
        method="POST",
        cookies=session_cookies
    )
    print(f"    Activate status: {status}")
    if status == 200:
        print("    Workflow activated!")
        return True
    else:
        print(f"    Response: {body[:200]}")
        return False

def test_webhook():
    """Send a test lead payload to the n8n production webhook."""
    webhook_url = f"{N8N_BASE}/webhook/{WEBHOOK_PATH}"
    print(f"\n[TEST] Sending test lead to: {webhook_url}")
    
    test_lead = {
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
        "message": "We need an AI agent to automate our client onboarding process using n8n and Django.",
        "status": "new",
        "status_display": "New",
        "source": "portfolio_form",
        "source_display": "Portfolio Contact Form",
        "notes": "",
        "created_at": "2026-08-09T12:00:00+05:00",
        "updated_at": "2026-08-09T12:00:00+05:00",
        "tasks": [
            {
                "id": 1,
                "lead_id": 9999,
                "title": "Follow up with Test Client - n8n Integration",
                "details": "Inquiry received regarding Agentic AI / LLM Integration. Initial response due within 24 hours.",
                "priority": "high",
                "priority_display": "High",
                "status": "pending",
                "status_display": "Pending",
                "due_date": "2026-08-10",
                "created_at": "2026-08-09T12:00:00+05:00",
                "updated_at": "2026-08-09T12:00:00+05:00"
            }
        ]
    }
    
    status, body, _ = make_request(
        webhook_url,
        method="POST",
        data=test_lead
    )
    print(f"    Webhook response status: {status}")
    print(f"    Webhook response body: {body[:400]}")
    
    if status == 200:
        print("\n  ✅ n8n RECEIVED the lead successfully!")
        return True
    elif status == 404:
        print("\n  ⚠️  Webhook returned 404 — workflow may be inactive.")
        print("     Try the test URL instead...")
        test_url = f"{N8N_BASE}/webhook-test/{WEBHOOK_PATH}"
        print(f"     Testing: {test_url}")
        status2, body2, _ = make_request(test_url, method="POST", data=test_lead)
        print(f"     Test URL status: {status2}")
        if status2 == 200:
            print("  ✅ Test webhook works! Activate the workflow in n8n UI for production.")
        return False
    else:
        print(f"\n  ❌ Unexpected response: {status} — {body[:300]}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print(" Django → n8n Webhook Connection Test")
    print("=" * 60)
    
    activated = activate_workflow_via_login()
    success = test_webhook()
    
    print("\n" + "=" * 60)
    if success:
        webhook_url = f"{N8N_BASE}/webhook/{WEBHOOK_PATH}"
        print("✅ FULL PIPELINE CONFIRMED")
        print(f"\n   N8N_WEBHOOK_URL = {webhook_url}")
        print(f"\n   Set this in PowerShell before running Django:")
        print(f'   $env:N8N_WEBHOOK_URL = "{webhook_url}"')
    else:
        print("⚠️  Webhook test requires workflow activation in n8n UI.")
        print("\n   MANUAL STEP REQUIRED:")
        print("   1. Open http://localhost:5678 in your browser")
        print("   2. Log in to n8n")
        print("   3. Find 'Django Client Lead Receiver' workflow")
        print("   4. Toggle it to ACTIVE (top right switch)")
        print("   5. The production webhook URL will be:")
        print(f"      http://localhost:5678/webhook/{WEBHOOK_PATH}")
        print(f"\n   Then set in PowerShell:")
        print(f'   $env:N8N_WEBHOOK_URL = "http://localhost:5678/webhook/{WEBHOOK_PATH}"')
    print("=" * 60)
