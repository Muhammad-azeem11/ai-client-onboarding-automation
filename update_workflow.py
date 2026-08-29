"""
Script to pull the existing workflow, add the Execute Command node to create a folder, and update it.
"""
import sys
import json
import urllib.request
import urllib.error
import urllib.parse

N8N_BASE = "http://localhost:5678"
EMAIL = "muhammadazeemzahid1@gmail.com"
WORKFLOW_ID = "oQMHlJnpGruSmHJx"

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
    if not password:
        print("Usage: python update_workflow.py <password>")
        return
        
    status, body, cookies = req(
        f"{N8N_BASE}/rest/login",
        method="POST",
        data={"emailOrLdapLoginId": EMAIL, "password": password}
    )
    if status != 200:
        print(f"Login failed: {body}")
        return
        
    status, body, _ = req(f"{N8N_BASE}/rest/workflows/{WORKFLOW_ID}", cookies=cookies)
    if status != 200:
        print(f"Failed to fetch workflow: {body}")
        return
        
    wf = json.loads(body)
    
    # Check if the node already exists
    nodes = wf.get("nodes", [])
    if any(n.get("name") == "Create Client Folder" for n in nodes):
        print("Folder node already exists!")
        return
        
    # Add Execute Command node
    folder_node = {
        "parameters": {
            "command": "mkdir -p \"/desktop_onboarding/{{ $json.company || $json.client_name }}\""
        },
        "id": "new-folder-node-id",
        "name": "Create Client Folder",
        "type": "n8n-nodes-base.executeCommand",
        "typeVersion": 1,
        "position": [900, 300]
    }
    nodes.append(folder_node)
    wf["nodes"] = nodes
    
    # Update connections
    # We want Process Lead Data to connect to BOTH Respond to Django AND Create Client Folder
    connections = wf.get("connections", {})
    process_lead_conn = connections.get("Process Lead Data", {}).get("main", [[]])
    if len(process_lead_conn) > 0:
        process_lead_conn[0].append({
            "node": "Create Client Folder",
            "type": "main",
            "index": 0
        })
    if "Process Lead Data" not in connections:
        connections["Process Lead Data"] = {}
    connections["Process Lead Data"]["main"] = process_lead_conn
    wf["connections"] = connections
    
    # Push back
    status, body, _ = req(
        f"{N8N_BASE}/rest/workflows/{WORKFLOW_ID}",
        method="POST",
        data=wf,
        cookies=cookies
    )
    if status in (200, 201):
        print("Workflow successfully updated to create client folder!")
    else:
        print(f"Failed to update workflow: {body}")

if __name__ == "__main__":
    main()
