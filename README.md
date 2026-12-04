# FirewallDesk (CN Project, Phase 1)

Users request a firewall port, an admin approves or rejects, everything is logged.
Backend: FastAPI + PostgreSQL. Sockets: plain Python. (Frontend = Phase 2.)

## WHO OWNS WHICH FILE (so Git never conflicts)

Rule: **only the owner edits a file.** Need a change in someone else's file? Ask them.
`main.py`, `models/__init__.py`, `requirements.txt` and `.env.example` are FROZEN: nobody edits them.

| Jamal (A) | Partner (B) |
|---|---|
| `sockets/server.py`, `sockets/client.py` (4 tests) | `backend/app/config.py` |
| `app/routers/system.py` (/health, /whoami) | `app/database.py` (PostgreSQL link, first admin) |
| `app/security/crypto.py` (Fernet) | `app/models/user.py` |
| `app/errors.py` (400 handler, JSON format) | `app/security/auth.py` (bcrypt, JWT, 401/403) |
| `app/models/audit.py`, `app/services/audit.py` | `app/routers/auth.py` (register, login, logout, change password, me) |
| `app/models/rule_request.py` | `app/routers/admin.py` (admin-only routes) |
| `app/routers/requests.py` (create, list, cancel, approve/reject/revoke) | PostgreSQL install, partner-PC tests for port 5432 |
| `app/services/risk.py` | |
| Report: Q1-Q5, socket tests, whoami, REST/status codes | Report: DB link, JWT (decoded token), encryption evidence |

## SETUP (both, once)

1. Install Python 3.12+ and PostgreSQL 16.
2. In `psql`:
   ```
   CREATE USER fwdesk WITH PASSWORD 'choose-a-password';
   CREATE DATABASE firewalldesk OWNER fwdesk;
   ```
   PostgreSQL listens on localhost (127.0.0.1) by default. Keep it that way.
3. In the `backend` folder:
   ```
   python -m venv venv
   venv\Scripts\activate          (Windows)      source venv/bin/activate   (Linux/Mac)
   pip install -r requirements.txt
   copy .env.example .env         (Windows)      cp .env.example .env       (Linux/Mac)
   ```
4. Edit `.env`: DATABASE_URL (your password), JWT_SECRET (any long random text),
   FERNET_KEY (run the command written in the file), SERVER_IP (your laptop's LAN IP), admin email/password.
   **Never commit `.env`.**
5. Self-test (uses its own temporary DB): `python smoke_test.py`  -> should print ALL 38 CHECKS PASSED
6. Run: `uvicorn app.main:app --host 0.0.0.0 --port 8000`
7. Open http://127.0.0.1:8000/docs  (test every route there, no frontend needed)

## GIT (simple version)

```
git clone <repo-url>
git checkout -b my-branch            # A: sockets-system-requests   B: setup-auth
git add <only your files>            # NOT "git add ."
git commit -m "clear message"
git pull --rebase origin main
git push -u origin my-branch        # then open a Pull Request on GitHub, other person merges
```
Both partners must have commits (project requirement).

## SOCKET TESTS (Phase 1 table)

```
cd sockets
Test 1: python server.py 127.0.0.1      then   python client.py 127.0.0.1                 (same PC)  -> LOCAL
Test 2: python server.py 127.0.0.1      then   python client.py <LAN-IP>  on PARTNER PC   -> refused
Test 3: python server.py 0.0.0.0        then   python client.py <LAN-IP>  (same PC)       -> LOCAL
Test 4: python server.py 0.0.0.0        then   python client.py <LAN-IP>  on PARTNER PC   -> REMOTE
```
While connected: `netstat -an | findstr 9000` (Windows) or `ss -tnp` (Linux). If Test 4 fails, allow port 9000 in Windows Defender Firewall.

## API CHEAT SHEET  (prefix /api/v1)

| Route | Who |
|---|---|
| GET /health, GET /whoami | anyone |
| POST /auth/register, /auth/login | anyone |
| POST /auth/logout, /auth/change-password, GET /auth/me | logged in |
| POST /requests, GET /requests (?status=&port=&protocol=), GET /requests/{id}, DELETE /requests/{id} | logged in (user sees only own) |
| PATCH /requests/{id}  body `{"action":"approve"|"reject"|"revoke","reject_reason":"..."}` | admin |
| GET /admin/users, /admin/audit-log, /admin/stats | admin (401 logged out, 403 normal user) |

curl example (cookie jar keeps the login):
```
curl -c jar.txt -X POST http://127.0.0.1:8000/api/v1/auth/login -H "Content-Type: application/json" -d "{\"email\":\"admin@example.com\",\"password\":\"YOUR_ADMIN_PASSWORD\"}" -v
curl -b jar.txt http://127.0.0.1:8000/api/v1/admin/users
```

## WHAT IS DONE vs WHAT YOU MUST STILL DO

Done in code: all routes above, bcrypt, JWT cookie, roles, Fernet for phone + request reason, audit log, risk tag, duplicate check, expiry, UFW command text.
You still do: run everything on PostgreSQL, the 4 socket tests with the partner PC, port 5432 refused test,
stop PostgreSQL -> /health shows database false, screenshots/evidence, the 5 answers, Git commits from both.
