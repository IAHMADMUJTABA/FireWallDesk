# Phase 3 report - Ahmed (BSCS25064)
Fill the [ ] items with your own screenshots/outputs (hostname visible in every screenshot). Answers below are drafts: read them, understand them, put them in your own words.

## A. My evidence
- [ ] `openssl x509 -in /etc/ssl/firewalldesk/web.crt -noout -subject -issuer -dates -ext subjectAltName` (CN and SAN = bscs25064-web + 192.168.64.10)
- [ ] `bash tests/tls_checks.sh 192.168.64.10 bscs25064-web web.crt`: curl -vk, openssl s_client, `curl --cacert web.crt` WITHOUT -k, TLS 1.1 refused / 1.2 + 1.3 accepted
- [ ] `sudo ss -tulnp | grep nginx` (80 + 443) and `curl -I http://192.168.64.10` showing 301
- [ ] Cookie flags: `bash tests/auth_tests.sh https://192.168.64.10` (Set-Cookie: Secure; HttpOnly; SameSite=Strict) + browser dev tools screenshot
- [ ] Rate limit: `bash tests/login_loop.sh https://192.168.64.10` (401 then 429) + matching lines from `/var/log/nginx/access.log`
- [ ] App vs firewall block: 401/403 from the app vs a timeout/refused from the firewall for the SAME target (e.g. `curl -k https://192.168.64.10/api/v1/admin/stats` -> 401, and `curl --max-time 5 http://192.168.64.20:8000/api/v1/health` from the Docker VM -> timeout)
- [ ] `sudo ufw status verbose` + `numbered` on VM1 (also submission/ufw_vm1.txt), nmap before/after
- [ ] Docker web: `bash tests/tls_checks.sh 192.168.64.30 bscs25064-docker web.crt`, login loop and auth tests on https://192.168.64.30

## B. Questions (my part)
**Q1. Which TLS version and cipher suite were negotiated? Certificate subject, issuer, validity?**
Take it from your own `openssl s_client` / `curl -vk` output. Typical result: TLSv1.3 with TLS_AES_256_GCM_SHA384 (TLS 1.3 is preferred when both sides support it; ssl_protocols allows only TLSv1.2 and TLSv1.3). Subject: CN=bscs25064-web (SAN: DNS:bscs25064-web, IP:192.168.64.10). Issuer: the same, because the certificate is self-signed. Validity: 365 days from the creation date (notBefore/notAfter from `openssl x509 -dates`).

**Q2. Why does the browser warn about a self-signed certificate? What does a CA add?**
The browser only trusts certificates that chain to a root CA in its trust store. A self-signed certificate is signed by its own key, so nobody the browser trusts vouches that this key really belongs to bscs25064-web; an attacker could present his own self-signed certificate in the same way. A Certificate Authority verifies who requests the certificate and signs it, giving a chain of trust that the browser can verify automatically (identity/authenticity, not only encryption). We can still use our certificate by trusting web.crt manually (`--cacert`).

**Q3. The VM1-to-VM2 hop is plain HTTP. What can an attacker on that network see or change? Why does the Secure cookie flag still work? How would you protect that hop?**
An attacker who can sniff or ARP-spoof on 192.168.64.0/24 can read everything on that hop (JSON bodies, passwords at login, the JWT cookie, X-Real-IP headers) and can modify requests and responses. The Secure flag still works because it only concerns the browser: the browser talks HTTPS to Nginx, so it stores and sends the cookie; the backend sets the cookie with Secure and the browser decides about the HTTPS leg it can see. Protection: use `proxy_pass https://...` with a certificate on VM2 and `proxy_ssl_verify on` (bonus task, proven with tcpdump), or put the hop in an isolated network / VPN (WireGuard), or mutual TLS.

**Q4. Port 80: redirect or closed, and why?**
Redirect (301 to HTTPS). A user who types http://... still gets to the site and is moved to the encrypted version; a closed port would just show an error. The weak point is the very first plain request, which could be intercepted; HSTS would reduce that. Port 80 is therefore allowed in UFW only for the redirect.

## C. Comparison table: VM deployment vs Docker deployment
| | VM deployment | Docker deployment |
|---|---|---|
| IP assignment | We set static IPs with netplan on each VM (.10, .20, .30). | Docker assigns container IPs automatically from the lab-net subnet and they can change when a container is recreated. |
| Name resolution | A manual /etc/hosts entry maps api.lab.local to 192.168.64.20. | Docker's embedded DNS resolves the container names api and db on lab-net by itself. |
| Isolation / firewalling | Each VM has its own UFW with per-port, per-source rules. | Containers are isolated by the lab-net network and by not publishing ports; UFW is not used because Docker's iptables rules bypass it. |
| How a port is exposed | A service listens on an IP and UFW decides who may reach it. | `ports: 443:443` creates an iptables DNAT rule from the host to the container; unpublished ports stay private. |
| Start-up time and resources | A full OS per VM: boots in minutes and needs more RAM and disk. | Containers share the host kernel: start in seconds and need far less memory. |

## D. Break and fix (faults I FIXED)
| # | Fault (layer) | Injected by | Fixed by | Time taken | Tools in the order used | Root cause and fix |
|---|---|---|---|---|---|---|
| 1 | | Jamal | Ahmed | | | |
| 2 | | Jamal | Ahmed | | | |
| 3 | | Jamal | Ahmed | | | |

## E. Final PDF outline (Project01_BSCS25064_BSCS25100.pdf)
1. Title, team, Git link (https://github.com/IAHMADMUJTABA/FireWallDesk)
2. Security evidence: TLS, cookie flags, rate limit, app-vs-firewall block, firewall (both VMs) with nmap before/after and the test table
3. Docker evidence: each inspect output with one line, comparison table
4. Break and fix table (6 faults)
5. Answers Q1-Q9
6. Contribution statement per partner

## F. My contribution statement
Ahmed: VM1 HTTPS (self-signed cert, TLS 1.2/1.3, redirect), login rate limit, VM1 UFW, Docker web container config and certificate, test scripts, final PDF and ZIP, fixing 3 faults.
