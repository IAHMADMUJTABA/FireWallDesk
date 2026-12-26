#!/usr/bin/env bash
# 401 / 403 tests. Usage: bash tests/auth_tests.sh https://192.168.64.10   (use -k automatically)
# 401 = not logged in, 403 = logged in but not allowed.
BASE="${1:?usage: auth_tests.sh <https://ip>}"
API="$BASE/api/v1"
JAR="$(mktemp)"
EMAIL="tester$RANDOM@example.com"
st() { curl -sk -o /dev/null -w '%{http_code}' "$@"; }
show() { printf '%-55s expected %s got %s\n' "$1" "$2" "$3"; }

show "GET /requests without login"            401 "$(st "$API/requests")"
show "GET /admin/stats without login"         401 "$(st "$API/admin/stats")"
curl -sk -o /dev/null -X POST "$API/auth/register" -H 'Content-Type: application/json' \
  -d "{\"name\":\"Tester\",\"email\":\"$EMAIL\",\"password\":\"TestPass123\",\"phone\":\"03001234567\"}"
show "login with a WRONG password"            401 "$(st -X POST "$API/auth/login" -H 'Content-Type: application/json' -d "{\"email\":\"$EMAIL\",\"password\":\"WrongPass999\"}")"
show "login with the right password"          200 "$(st -c "$JAR" -X POST "$API/auth/login" -H 'Content-Type: application/json' -d "{\"email\":\"$EMAIL\",\"password\":\"TestPass123\"}")"
show "GET /auth/me (logged in)"               200 "$(st -b "$JAR" "$API/auth/me")"
show "GET /admin/stats as a NORMAL user"      403 "$(st -b "$JAR" "$API/admin/stats")"
echo "--- cookie flags (need Secure; HttpOnly; SameSite=Strict) ---"
curl -sk -D - -o /dev/null -X POST "$API/auth/login" -H 'Content-Type: application/json' -d "{\"email\":\"$EMAIL\",\"password\":\"TestPass123\"}" | grep -i set-cookie
rm -f "$JAR"
echo "(If the rate limit already triggered you will see 429 - wait 1 minute and run again.)"
