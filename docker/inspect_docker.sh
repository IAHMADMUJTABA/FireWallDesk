#!/usr/bin/env bash
# Run ON the Docker VM from the repo folder, after:  docker compose up -d --build
# Prints every command from section 4.3 of the manual. Copy the output into the report (screenshots with hostname).
cd "$(dirname "$0")/.."
run() { echo; echo "\$ $*"; "$@" 2>&1 || true; }

run docker compose ps
run docker network ls
run docker network inspect lab-net
run docker exec fw-web getent hosts api
run docker exec fw-web getent hosts db
run ip addr show
run sudo iptables -t nat -L -n -v
echo; echo "--- backend and database ports must NOT be reachable (expect refused / failed) ---"
run nc -vz -w 3 localhost 8000
run nc -vz -w 3 localhost 5432
run nc -vz -w 3 192.168.64.30 8000
run nc -vz -w 3 192.168.64.30 5432
echo; echo "--- only 443 is reachable ---"
run nc -vz -w 3 192.168.64.30 443
run curl -sk https://localhost/api/v1/health
echo
echo "Also from ANOTHER machine (VM1 or host):  nmap -Pn -p 22,80,443,8000,5432 192.168.64.30"
