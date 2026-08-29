"""
Test script to create an SMTP credential in n8n.
"""
import sys
import json
import urllib.request
import urllib.error

N8N_BASE = "http://localhost:5678"
EMAIL = "muhammadazeemzahid1@gmail.com"
PASSWORD = sys.argv[1]

def req(url, method="GET", data=None, cookies=None):
    h = {}
    if cookies:
        h["Cookie"] = "; ".join(f"{k}={v}" for k, v in cookies.items())
    if data is not None:
        data = json.dumps(data).encode("utf-8")
        h["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(r, timeout=15) as resp:
            body = resp.read().decode("utf-8")
            sc = {}
            for hdr in resp.headers.get_all("Set-Cookie") or []:
                for part in hdr.split(";"):
                    if "=" in part:
                        k, v = part.split("=", 1)
                        if k.strip().lower() not in ["path","domain","expires","max-age","samesite","httponly","secure"]:
                            sc[k.strip()] = v.strip()
            return resp.status, body, sc
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8"), {}

def main():
    status, body, cookies = req(f"{N8N_BASE}/rest/login", "POST", {"emailOrLdapLoginId": EMAIL, "password": PASSWORD})
    print("Login:", status)
    
    cred = {
        "name": "Django SMTP",
        "type": "smtp",
        "data": {
            "user": "muhammadazeemzahid1@gmail.com",
            "password": "mqkhjebhjrmkhjwj",
            "host": "smtp.gmail.com",
            "port": 587,
            "secure": False
        }
    }
    status, body, _ = req(f"{N8N_BASE}/rest/credentials", "POST", cred, cookies)
    print("Create Credential:", status, body)

if __name__ == "__main__":
    main()
