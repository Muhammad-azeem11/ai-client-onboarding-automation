"""
Script to patch n8n SQLite DB directly to add the Execute Command node.
"""
import sqlite3
import json

DB_PATH = "n8n_live_patch.sqlite"
WORKFLOW_ID = "oQMHlJnpGruSmHJx"

def main():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT nodes, connections FROM workflow_entity WHERE id=?", (WORKFLOW_ID,))
    row = c.fetchone()
    if not row:
        print("Workflow not found!")
        return
        
    nodes = json.loads(row[0])
    connections = json.loads(row[1])
    
    if any(n.get("name") == "Create Client Folder" for n in nodes):
        print("Node already exists.")
        return
        
    nodes.append({
        "parameters": {
            "command": "mkdir -p \"/desktop_onboarding/{{ $json.company || $json.client_name }}\""
        },
        "id": "new-folder-node-id",
        "name": "Create Client Folder",
        "type": "n8n-nodes-base.executeCommand",
        "typeVersion": 1,
        "position": [900, 300]
    })
    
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
    
    c.execute("UPDATE workflow_entity SET nodes=?, connections=? WHERE id=?", 
              (json.dumps(nodes), json.dumps(connections), WORKFLOW_ID))
    conn.commit()
    conn.close()
    print("Database updated successfully!")

if __name__ == "__main__":
    main()
