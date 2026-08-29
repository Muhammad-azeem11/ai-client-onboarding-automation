"""
Complete n8n setup via REST API:
1. Login with session cookie
2. Create + activate the Django Client Lead Receiver workflow via REST
3. Test the webhook
4. Print the N8N_WEBHOOK_URL to set in Django

Run: venv\Scripts\python.exe setup_n8n_complete.py <password>
"""
import sys
import json
import urllib.request
import urllib.error
import urllib.parse

N8N_BASE = "http://localhost:5678"
EMAIL = "muhammadazeemzahid1@gmail.com"
WEBHOOK_PATH = "client-lead-v9"

WORKFLOW_PAYLOAD = {
    "name": "Django Client Lead Receiver",
    "nodes": [
        {
            "parameters": {
                "httpMethod": "POST",
                "path": WEBHOOK_PATH,
                "responseMode": "responseNode",
                "options": {}
            },
            "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
            "name": "Receive Client Lead",
            "type": "n8n-nodes-base.webhook",
            "typeVersion": 2,
            "position": [240, 300],
            "webhookId": "client-lead-django-v2"
        },
        {
            "parameters": {
                "jsCode": (
                    "const lead = $input.item.json.body || $input.item.json;\n"
                    "const companyName = (lead.company && lead.company !== 'Not provided' && lead.company !== 'Not Specified') ? lead.company : (lead.name || 'Client');\n"
                    "const safeFolder = companyName.replace(/[^a-zA-Z0-9 -]/g, '').trim() || 'Client_Folder';\n"
                    "const baseDir = '/desktop_root/Client Onboarding';\n"
                    "const folderPath = baseDir + '/' + safeFolder;\n"
                    "const fs = require('fs');\n"
                    "if (!fs.existsSync(baseDir)) {\n"
                    "    fs.mkdirSync(baseDir, { recursive: true });\n"
                    "}\n"
                    "if (!fs.existsSync(folderPath)) {\n"
                    "    fs.mkdirSync(folderPath, { recursive: true });\n"
                    "}\n"
                    "const rawDate = lead.created_at ? new Date(lead.created_at) : new Date();\n"
                    "let hours = rawDate.getHours();\n"
                    "const minutes = rawDate.getMinutes().toString().padStart(2, '0');\n"
                    "const ampm = hours >= 12 ? 'PM' : 'AM';\n"
                    "hours = hours % 12;\n"
                    "hours = hours ? hours : 12;\n"
                    "const formattedTime = `${hours}:${minutes} ${ampm}`;\n"
                    "const formattedDateStr = `${rawDate.toISOString().split('T')[0]} ${formattedTime}`;\n"
                    "const txtContent = `Client Name: ${lead.name || 'N/A'}\\nCompany: ${lead.company || 'N/A'}\\nEmail: ${lead.email || 'N/A'}\\nPhone: ${lead.phone || 'N/A'}\\nService: ${lead.service_type_display || lead.service_type || 'N/A'}\\nBudget: ${lead.budget_range_display || lead.budget_range || 'N/A'}\\nDeadline: ${lead.deadline || 'N/A'}\\nMessage: ${lead.message || 'N/A'}\\nSubmitted At: ${formattedTime} (${formattedDateStr})`;\n"
                    "fs.writeFileSync(folderPath + '/client_details.txt', txtContent);\n"
                    "const item = {\n"
                    "  'Client Name': lead.name || 'N/A',\n"
                    "  'Company': lead.company || 'N/A',\n"
                    "  'Email': lead.email || 'N/A',\n"
                    "  'Phone': lead.phone || 'N/A',\n"
                    "  'Service Requested': lead.service_type_display || lead.service_type || 'N/A',\n"
                    "  'Budget Range': lead.budget_range_display || lead.budget_range || 'N/A',\n"
                    "  'Deadline': lead.deadline || 'N/A',\n"
                    "  'Message': lead.message || 'N/A',\n"
                    "  'Submitted At': formattedTime,\n"
                    "  'Submission Date': formattedDateStr,\n"
                    "  '_folder_path': folderPath,\n"
                    "  '_safe_folder_name': safeFolder\n"
                    "};\n"
                    "return { json: item };"
                )
            },
            "id": "b2c3d4e5-f6a7-8901-bcde-f12345678901",
            "name": "Process Lead Data",
            "type": "n8n-nodes-base.code",
            "typeVersion": 2,
            "position": [460, 300]
        },
        {
            "parameters": {
                "respondWith": "json",
                "responseBody": '{ "status": "received", "message": "Lead successfully received by n8n" }',
                "options": {"responseCode": 200}
            },
            "id": "c3d4e5f6-a7b8-9012-cdef-123456789012",
            "name": "Respond to Django",
            "type": "n8n-nodes-base.respondToWebhook",
            "typeVersion": 1,
            "position": [680, 300]
        },
        {
            "parameters": {
                "operation": "toFile",
                "fileFormat": "xlsx",
                "options": {}
            },
            "id": "spreadsheet-node-id",
            "name": "Create Excel File",
            "type": "n8n-nodes-base.spreadsheetFile",
            "typeVersion": 1,
            "position": [680, 500]
        },
        {
            "parameters": {
                "jsCode": (
                    "const fs = require('fs');\n"
                    "const fflate = require('/usr/local/lib/node_modules/n8n/node_modules/fflate');\n"
                    "const prevData = $('Process Lead Data').first().json;\n"
                    "const buffer = await this.helpers.getBinaryDataBuffer(0, 'data');\n"
                    "const unzipped = fflate.unzipSync(new Uint8Array(buffer));\n"
                    "const strDecoder = new TextDecoder('utf-8');\n"
                    "const strEncoder = new TextEncoder();\n"
                    "let sheetXml = strDecoder.decode(unzipped['xl/worksheets/sheet1.xml']);\n"
                    "sheetXml = sheetXml.replace(/<c /g, '<c s=\"1\" ');\n"
                    "unzipped['xl/worksheets/sheet1.xml'] = strEncoder.encode(sheetXml);\n"
                    "const stylesXml = `<?xml version=\"1.0\" encoding=\"UTF-8\" standalone=\"yes\"?>\\n<styleSheet xmlns=\"http://schemas.openxmlformats.org/spreadsheetml/2006/main\"><numFmts count=\"0\"/><fonts count=\"1\"><font><sz val=\"11\"/><color theme=\"1\"/><name val=\"Calibri\"/><family val=\"2\"/><scheme val=\"minor\"/></font></fonts><fills count=\"2\"><fill><patternFill patternType=\"none\"/></fill><fill><patternFill patternType=\"gray125\"/></fill></fills><borders count=\"1\"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count=\"1\"><xf numFmtId=\"0\" fontId=\"0\" fillId=\"0\" borderId=\"0\"/></cellStyleXfs><cellXfs count=\"2\"><xf numFmtId=\"0\" fontId=\"0\" fillId=\"0\" borderId=\"0\" xfId=\"0\"/><xf numFmtId=\"0\" fontId=\"0\" fillId=\"0\" borderId=\"0\" xfId=\"0\" applyAlignment=\"1\"><alignment wrapText=\"1\" vertical=\"top\"/></xf></cellXfs><cellStyles count=\"1\"><cellStyle name=\"Normal\" xfId=\"0\" builtinId=\"0\"/></cellStyles><dxfs count=\"0\"/><tableStyles count=\"0\" defaultTableStyle=\"TableStyleMedium9\" defaultPivotStyle=\"PivotStyleLight16\"/></styleSheet>`;\n"
                    "unzipped['xl/styles.xml'] = strEncoder.encode(stylesXml);\n"
                    "const zipped = fflate.zipSync(unzipped);\n"
                    "const filePath = prevData._folder_path + '/' + prevData._safe_folder_name + '.xlsx';\n"
                    "fs.writeFileSync(filePath, Buffer.from(zipped));\n"
                    "return { json: prevData };"
                )
            },
            "id": "write-file-node-id",
            "name": "Write Excel to Disk",
            "type": "n8n-nodes-base.code",
            "typeVersion": 2,
            "position": [880, 500]
        },
        {
            "parameters": {
                "fromEmail": "muhammadazeemzahid1@gmail.com",
                "toEmail": "mz972799@gmail.com, muhammadazeemzahid1@gmail.com",
                "subject": "=New Onboarding Lead: {{ $('Process Lead Data').item.json['Company'] }} - {{ $('Process Lead Data').item.json['Client Name'] }}",
                "text": "=New Client Onboarding Submitted:\n\nClient Name: {{ $('Process Lead Data').item.json['Client Name'] }}\nCompany: {{ $('Process Lead Data').item.json['Company'] }}\nEmail: {{ $('Process Lead Data').item.json['Email'] }}\nPhone: {{ $('Process Lead Data').item.json['Phone'] }}\nService Requested: {{ $('Process Lead Data').item.json['Service Requested'] }}\nBudget Range: {{ $('Process Lead Data').item.json['Budget Range'] }}\nDeadline: {{ $('Process Lead Data').item.json['Deadline'] }}\nSubmission Date: {{ $('Process Lead Data').item.json['Submission Date'] }}\n\nMessage:\n{{ $('Process Lead Data').item.json['Message'] }}"
            },
            "id": "email-node-id",
            "name": "Send Email",
            "type": "n8n-nodes-base.emailSend",
            "typeVersion": 1,
            "position": [1080, 500],
            "credentials": {
                "smtp": {
                    "id": "oBmMm4YPWlaJHGRE",
                    "name": "Django SMTP"
                }
            }
        }
    ],
    "connections": {
        "Receive Client Lead": {
            "main": [[{"node": "Process Lead Data", "type": "main", "index": 0}]]
        },
        "Process Lead Data": {
            "main": [
                [
                    {"node": "Respond to Django", "type": "main", "index": 0},
                    {"node": "Create Excel File", "type": "main", "index": 0}
                ]
            ]
        },
        "Create Excel File": {
            "main": [[{"node": "Write Excel to Disk", "type": "main", "index": 0}]]
        },
        "Write Excel to Disk": {
            "main": [[{"node": "Send Email", "type": "main", "index": 0}]]
        }
    },
    "settings": {"executionOrder": "v1"},
    "active": False
}

TEST_LEAD = {
    "id": 9999,
    "name": "Test Client - n8n Integration",
    "email": "testclient@example.com",
    "phone": "+92 333 0000000",
    "company": "Email Test Company",
    "service_type": "agentic_ai",
    "service_type_display": "Agentic AI / LLM Integration",
    "budget_range": "5k_10k",
    "budget_range_display": "$5,000 - $10,000",
    "deadline": "2026-09-30",
    "message": "We need an AI agent to automate our client onboarding process.",
    "status": "new",
    "status_display": "New",
    "source": "portfolio_form",
    "source_display": "Portfolio Contact Form",
    "notes": "",
    "created_at": "2026-08-09T12:00:00+05:00",
    "updated_at": "2026-08-09T12:00:00+05:00",
    "tasks": [{"id": 1, "title": "Follow up", "priority": "high", "status": "pending"}]
}

def req(url, method="GET", data=None, headers=None, cookies=None):
    h = headers or {}
    if cookies:
        h["Cookie"] = "; ".join(f"{k}={v}" for k, v in cookies.items())
    if data is not None:
        data = json.dumps(data).encode("utf-8")
        h.setdefault("Content-Type", "application/json")
    r = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(r, timeout=15) as resp:
            body = resp.read().decode("utf-8")
            sc = {}
            for hdr in resp.headers.get_all("Set-Cookie") or []:
                for part in hdr.split(";"):
                    part = part.strip()
                    if "=" in part and not any(k in part.lower() for k in ["path","domain","expires","max-age","samesite","httponly","secure"]):
                        k, v = part.split("=", 1)
                        sc[k.strip()] = v.strip()
            return resp.status, body, sc
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8"), {}

def main():
    password = sys.argv[1] if len(sys.argv) > 1 else ""
    
    print("=" * 60)
    print(" n8n Complete Setup Script")
    print("=" * 60)
    
    # Step 1: Login
    print(f"\n[1] Logging into n8n as {EMAIL}...")
    if not password:
        print("    ERROR: No password provided.")
        print("    Usage: venv\\Scripts\\python.exe setup_n8n_complete.py YOUR_PASSWORD")
        print("\n    Your n8n login: http://localhost:5678")
        sys.exit(1)
    
    status, body, cookies = req(
        f"{N8N_BASE}/rest/login",
        method="POST",
        data={"emailOrLdapLoginId": EMAIL, "password": password}
    )
    print(f"    Login status: {status}")
    if status != 200:
        print(f"    FAILED: {body[:200]}")
        print("\n    Wrong password? Log in at http://localhost:5678 to verify.")
        sys.exit(1)
    print("    Login OK!")
    
    # Step 2: Create workflow
    print("\n[2] Creating Django webhook workflow...")
    status, body, _ = req(
        f"{N8N_BASE}/rest/workflows",
        method="POST",
        data=WORKFLOW_PAYLOAD,
        cookies=cookies
    )
    print(f"    Create status: {status}")
    if status not in (200, 201):
        print(f"    FAILED: {body[:300]}")
        sys.exit(1)
    
    workflow_data = json.loads(body)
    workflow_id = workflow_data.get("id") or workflow_data.get("data", {}).get("id")
    version_id = workflow_data.get("versionId") or workflow_data.get("data", {}).get("versionId")
    print(f"    Workflow created! ID: {workflow_id}, Version: {version_id}")
    
    # Step 3: Activate workflow
    print(f"\n[3] Activating workflow ID={workflow_id}...")
    status, body, _ = req(
        f"{N8N_BASE}/rest/workflows/{workflow_id}/activate",
        method="POST",
        data={"versionId": version_id} if version_id else {},
        cookies=cookies
    )
    print(f"    Activate status: {status}")
    if status not in (200, 201):
        print(f"    FAILED: {body[:300]}")
        sys.exit(1)
    print("    Workflow ACTIVE!")
    
    # Step 4: Test webhook
    webhook_url = f"{N8N_BASE}/webhook/{WEBHOOK_PATH}"
    print(f"\n[4] Testing production webhook: {webhook_url}")
    status, body, _ = req(webhook_url, method="POST", data=TEST_LEAD)
    print(f"    Webhook status: {status}")
    print(f"    Response: {body[:300]}")
    
    print("\n" + "=" * 60)
    if status == 200:
        print("  RESULT: SUCCESS - n8n received the Django lead!")
        print(f"\n  Set this environment variable BEFORE starting Django:")
        print(f'\n  $env:N8N_WEBHOOK_URL = "{webhook_url}"')
    else:
        print(f"  RESULT: WEBHOOK STATUS {status}")
        print("  Check n8n logs: docker logs n8n --tail 20")
    print("=" * 60)

if __name__ == "__main__":
    main()
