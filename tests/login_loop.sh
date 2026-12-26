#!/usr/bin/env bash
# Rate-limit test: 20 wrong logins in a row. Expect a few 401 first, then 429 for the rest.
# Usage: bash tests/login_loop.sh https://192.168.64.10        (self-signed cert -> -k is used)
#        bash tests/login_loop.sh https://192.168.64.30
BASE="${1:?usage: login_loop.sh <https://ip>}"
echo "20 login attempts against $BASE"
for i in $(seq 1 20); do
  code=$(curl -sk -o /dev/null -w '%{http_code}' -X POST "$BASE/api/v1/auth/login" \
    -H 'Content-Type: application/json' -d '{"email":"nobody@example.com","password":"wrongpass1"}')
  echo "#$i  $code"
done
echo "Then show the Nginx log lines:  sudo tail -25 /var/log/nginx/access.log   (Docker: docker logs fw-web | tail -25)"
