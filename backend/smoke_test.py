"""Quick self-test. Uses its OWN temporary database, so your real PostgreSQL is untouched.
Run from the backend folder:   python smoke_test.py
"""
import os, tempfile
from cryptography.fernet import Fernet

tmp = os.path.join(tempfile.mkdtemp(), "t.db")
os.environ.update({"DATABASE_URL": f"sqlite:///{tmp}", "JWT_SECRET": "test-secret-for-smoke-test-only-32chars",
                   "FERNET_KEY": Fernet.generate_key().decode(), "SERVER_IP": "192.168.1.5",
                   "ADMIN_EMAIL": "admin@example.com", "ADMIN_PASSWORD": "AdminPass123"})
from fastapi.testclient import TestClient
from app.main import app

P = "/api/v1"
passed = 0
def check(name, cond):
    global passed
    print(("PASS " if cond else "FAIL ") + name)
    assert cond, name
    passed += 1

with TestClient(app) as anon, TestClient(app) as ali, TestClient(app) as sara:
    check("health db true", anon.get(f"{P}/health").json()["data"]["database"] is True)
    w = anon.get(f"{P}/whoami").json()["data"]
    check("whoami returns client_ip and type", "client_ip" in w and w["type"] in ("local", "remote"))
    check("no cookie -> 401", anon.get(f"{P}/auth/me").status_code == 401)
    check("admin route logged out -> 401", anon.get(f"{P}/admin/users").status_code == 401)

    body = {"name": "Ali", "email": "ali@example.com", "password": "AliPass1234", "phone": "03001234567"}
    check("register 201", ali.post(f"{P}/auth/register", json=body).status_code == 201)
    check("duplicate email 409", ali.post(f"{P}/auth/register", json=body).status_code == 409)
    check("bad input -> 400 (not 422)", ali.post(f"{P}/auth/register", json={"name": "x"}).status_code == 400)
    check("wrong password 401", ali.post(f"{P}/auth/login", json={"email": "ali@example.com", "password": "nope12345"}).status_code == 401)
    r = ali.post(f"{P}/auth/login", json={"email": "ali@example.com", "password": "AliPass1234"})
    check("login 200", r.status_code == 200)
    sc = r.headers.get("set-cookie", "").lower()
    check("cookie httponly + samesite=strict", "httponly" in sc and "samesite=strict" in sc and "token=" in sc)
    check("me shows decrypted phone", ali.get(f"{P}/auth/me").json()["data"]["phone"] == "03001234567")
    check("user on admin route -> 403", ali.get(f"{P}/admin/users").status_code == 403)

    check("admin login", sara.post(f"{P}/auth/login", json={"email": "admin@example.com", "password": "AdminPass123"}).status_code == 200)
    check("admin route as admin 200", sara.get(f"{P}/admin/users").status_code == 200)

    rq = {"host_ip": "192.168.1.50", "port": 8080, "protocol": "tcp", "service_name": "attendance-app",
          "reason": "web app testing", "source_ip": "192.168.1.20", "duration_hours": 24}
    r = ali.post(f"{P}/requests", json=rq)
    check("create request 201", r.status_code == 201)
    rid = r.json()["data"]["id"]
    check("risk low for 8080", r.json()["data"]["risk_level"] == "low")
    check("duplicate request 409", ali.post(f"{P}/requests", json=rq).status_code == 409)
    check("bad port -> 400", ali.post(f"{P}/requests", json={**rq, "port": 70000}).status_code == 400)
    check("bad protocol -> 400", ali.post(f"{P}/requests", json={**rq, "protocol": "HTTP"}).status_code == 400)
    check("bad IP -> 400", ali.post(f"{P}/requests", json={**rq, "host_ip": "999.1.1.1"}).status_code == 400)
    hi = ali.post(f"{P}/requests", json={**rq, "port": 3306, "reason": "need database access"})
    check("risk high for 3306", hi.json()["data"]["risk_level"] == "high")

    check("user sees own requests", len(ali.get(f"{P}/requests").json()["data"]) == 2)
    check("user cannot approve -> 403", ali.patch(f"{P}/requests/{rid}", json={"action": "approve"}).status_code == 403)
    check("reject needs reason -> 400", sara.patch(f"{P}/requests/{hi.json()['data']['id']}", json={"action": "reject"}).status_code == 400)
    a = sara.patch(f"{P}/requests/{rid}", json={"action": "approve"})
    check("admin approve 200", a.status_code == 200 and a.json()["data"]["status"] == "approved")
    check("ufw command shown", a.json()["data"]["ufw_command"] == "sudo ufw allow from 192.168.1.20 to any port 8080 proto tcp")
    check("approve twice -> 400", sara.patch(f"{P}/requests/{rid}", json={"action": "approve"}).status_code == 400)
    check("admin reject with reason", sara.patch(f"{P}/requests/{hi.json()['data']['id']}", json={"action": "reject", "reject_reason": "too risky"}).status_code == 200)
    check("revoke approved", sara.patch(f"{P}/requests/{rid}", json={"action": "revoke"}).json()["data"]["status"] == "revoked")
    r2 = ali.post(f"{P}/requests", json={**rq, "port": 9090})
    check("cancel own pending", ali.delete(f"{P}/requests/{r2.json()['data']['id']}").json()["data"]["status"] == "cancelled")
    check("admin sees all requests", len(sara.get(f"{P}/requests").json()["data"]) == 3)
    log = sara.get(f"{P}/admin/audit-log").json()["data"]
    check("audit log has entries", {"create", "approve", "reject", "revoke", "cancel", "login"} <= {x["action"] for x in log})
    check("admin stats", sara.get(f"{P}/admin/stats").json()["data"]["users"] == 2)

    check("change password", ali.post(f"{P}/auth/change-password", json={"old_password": "AliPass1234", "new_password": "NewPass5678"}).status_code == 200)
    check("logout", ali.post(f"{P}/auth/logout").status_code == 200)

# encryption really happens in the database
import sqlite3
con = sqlite3.connect(tmp)
phone, pw = con.execute("select phone_encrypted, password_hash from users where email='ali@example.com'").fetchone()
reason = con.execute("select reason_encrypted from rule_requests limit 1").fetchone()[0]
check("DB phone is encrypted", phone.startswith("gAAAA") and "03001234567" not in phone)
check("DB reason is encrypted", reason.startswith("gAAAA") and "web app" not in reason)
check("DB password is bcrypt hash", pw.startswith("$2b$"))
print(f"\nALL {passed} CHECKS PASSED")
