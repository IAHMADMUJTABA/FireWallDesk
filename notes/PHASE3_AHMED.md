# Phase 3 - Ahmed ka kaam (branch: ahmad-phase3)
Network 192.168.64.0/24 | host .1 | VM1 web .10 (tera) | VM2 api+db .20 (Jamal) | VM3 docker .30 (Jamal)

## Meri files (sirf inhe `git add` karna, `git add .` KABHI nahi)
deploy/vm1/: gen_cert.sh, setup_https.sh, ufw_vm1.sh, nginx-firewalldesk.conf (naya, purani replace)
docker/web/: nginx.conf, gen_cert.sh, deploy_dist_docker.sh, .gitignore
tests/: login_loop.sh, tls_checks.sh, auth_tests.sh
submission/: make_zip.sh, ufw_vm1.txt (tu banayega)
notes/PHASE3_AHMED.md, report/phase3_ahmed.md
frontend/src/views/RequestsView.vue aur AdminView.vue (sirf 2 line ka fix, Step 1)
Jamal ki files (docker-compose.yml, backend/Dockerfile, deploy/vm2, docker/*.sh, .gitignore) uski hain.
`.env`, `web.key`, `certs/` kabhi commit nahi.

## Step 0: branch
  git checkout main && git pull && git checkout -b ahmad-phase3   (zip repo root me extract)

## Step 1: Phase 2 ka chhota bug (tera frontend, 2 line)
Main ne merged backend pe test kiya: Cancel aur Admin ke Approve/Reject/Revoke buttons 405 dete hain,
kyunke backend `request.py` me routes alag hain (/requests/{id}/cancel, /approve, /reject, /revoke).
 RequestsView.vue:  await api.del('/requests/' + id)        ->  await api.patch('/requests/' + id + '/cancel')
 AdminView.vue:     await api.patch('/requests/' + id, payload)  ->  await api.patch('/requests/' + id + '/' + payload.action, { note: payload.reject_reason })
Browser me test karo (new request -> cancel; admin approve/reject). Viva me ye demo ho sakta hai.

## Step 2: VM1 pe HTTPS + rate limit (hostname bscs25064-web, .10)
1. Repo VM1 pe pull/copy karo. `bash deploy/vm1/setup_https.sh`  (cert banata hai: CN=bscs25064-web, SAN = hostname + 192.168.64.10;
   naya nginx config: TLS 1.2/1.3 only, 80 -> 301 redirect, login rate limit 5r/m burst=3, 429).
2. Check: `sudo ss -tulnp | grep nginx` (80 aur 443), `curl -vk https://192.168.64.10/api/v1/health`.
3. `web.crt` laptop pe lao: `scp <user>@192.168.64.10:/etc/ssl/firewalldesk/web.crt .`
   Laptop hosts file me `192.168.64.10 bscs25064-web` (Windows: C:\Windows\System32\drivers\etc\hosts, admin se).
4. `bash tests/tls_checks.sh 192.168.64.10 bscs25064-web web.crt` -> TLS version/cipher/cert/old TLS refused/--cacert ok/80->301. (Q1, Q2, Q4)
5. `bash tests/login_loop.sh https://192.168.64.10` -> pehle 401, phir 429. Nginx log: `sudo tail -25 /var/log/nginx/access.log`.
6. Jamal ne VM2 pe COOKIE_SECURE=true + forwarded-allow-ips kar diya ho, phir: `bash tests/auth_tests.sh https://192.168.64.10`
   (401/403 + Set-Cookie me Secure; HttpOnly; SameSite=Strict). Browser dev tools se bhi cookie flags screenshot.
7. Port 80: humne REDIRECT chuna (user http likhe to bhi site khule, HTTPS pe chala jaye).

## Step 3: VM1 UFW (VM1 ke CONSOLE se, SSH se nahi)
1. BEFORE: VM3 se (ya host se) `nmap -Pn -p 22,80,443,8000,5432 192.168.64.10` -> save.
2. `bash deploy/vm1/ufw_vm1.sh 192.168.64.1`  (default deny, 22 sirf admin IP se, 443, 80).
3. AFTER: wahi nmap. `sudo ufw status verbose > ufw_vm1.txt` -> repo me `submission/ufw_vm1.txt`.
Firewall table: Client -> VM1:443 Allowed | Client -> VM1:8080 Blocked (`nc -vz 192.168.64.10 8080`).

## Step 4: Docker ka web hissa (Jamal ki VM3 + compose ke saath)
VM3 pe repo clone hone ke baad: `bash docker/web/gen_cert.sh` (CN=bscs25064-docker, SAN + 192.168.64.30).
Laptop se: `bash docker/web/deploy_dist_docker.sh <vm3-user>`  (npm build + scp dist).
Jamal `docker compose up -d --build` chalaye. Phir tere tests: tls_checks (192.168.64.30 bscs25064-docker), login_loop, auth_tests
https://192.168.64.30 pe. Laptop hosts me `192.168.64.30 bscs25064-docker`.

## Step 5: Break and fix (bina bataye, VM console se)
Tere 3 faults (Jamal ki list mat padhna):
 A1 Application/TLS: cert dobara SAN=wrongname ke saath banao (gen_cert.sh me HOST badlo) -> `curl --cacert` fail (hostname mismatch), `curl -k` chalta hai.
 A2 Transport: nginx me proxy_pass port 8001 -> 502. nginx error log: connection refused.
 A3 Firewall: VM2 pe `sudo ufw insert 1 deny from 192.168.64.10 to any port 8000 proto tcp` (deny allow se pehle) -> 502/timeout. `ufw status numbered`.
Jamal ke 3 faults tu fix karega: bottom-up (ping/ip addr/ip route -> ss -tulnp/nc -vz/nmap -> curl -v + logs).
Table me likho: kisne inject, kisne fix, time, tools ka order.

## Step 6: Final report + submission (tu compile karega, Jamal sirf apna hissa deta hai, sirf EK banda upload)
1. report/phase3_ahmed.md aur report/phase3_jamal.md ko mila ke PDF `Project01_BSCS25064_BSCS25100.pdf`:
   evidence + Q1-Q9 + comparison table + fault table + Git link + har partner ka contribution statement.
2. Dono PRs merge hone ke baad main pull karo, phir repo root se: `bash submission/make_zip.sh`
   -> ../Project01_BSCS25064_BSCS25100.zip (Git ki tracked files se banta hai, .env/keys/node_modules nahi aate).
   Zip me Nginx config, Dockerfiles, docker-compose.yml aur dono ufw_vm*.txt hone chahiye.
3. Upload.

## Done when
[ ] https chalta hai, curl --cacert ok  [ ] 429 loop  [ ] UFW VM1 + nmap before/after  [ ] docker web chalta hai
[ ] tests Docker pe pass  [ ] 3 faults + 3 fix  [ ] Q1-Q4 + comparison table  [ ] PDF + ZIP
