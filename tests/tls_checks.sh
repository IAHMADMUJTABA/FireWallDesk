#!/usr/bin/env bash
# TLS evidence. Usage: bash tests/tls_checks.sh <ip> <hostname> [web.crt]
#   VM1:     bash tests/tls_checks.sh 192.168.64.10 bscs25064-web  web.crt
#   Docker:  bash tests/tls_checks.sh 192.168.64.30 bscs25064-docker  web.crt
# For the --cacert test the laptop must resolve the hostname: add "<ip> <hostname>" to its hosts file.
IP="${1:?usage: tls_checks.sh <ip> <hostname> [web.crt]}"
HOST="${2:?hostname}"
CRT="${3:-web.crt}"

echo "== 1. curl -vk (certificate NOT verified) =="
curl --noproxy "*" -vk "https://$IP/api/v1/health" 2>&1 | grep -E "SSL connection|subject:|issuer:|expire date|start date|< HTTP/" | head -20

echo; echo "== 2. openssl s_client: version, cipher, subject, issuer, validity =="
echo | openssl s_client -connect "$IP:443" 2>/dev/null | grep -E "Protocol|Cipher|subject=|issuer=|New,"
echo | openssl s_client -connect "$IP:443" 2>/dev/null | openssl x509 -noout -subject -issuer -dates -ext subjectAltName

echo; echo "== 3. old TLS must FAIL, TLS 1.2 and 1.3 must work =="
for v in tls1_1 tls1_2 tls1_3; do
  if echo | openssl s_client -connect "$IP:443" -$v >/dev/null 2>&1; then echo "-$v : accepted"; else echo "-$v : refused"; fi
done

echo; echo "== 4. curl --cacert (certificate VERIFIED, no -k, hostname is checked) =="
curl --noproxy "*" -v --cacert "$CRT" "https://$HOST/api/v1/health" 2>&1 | grep -E "SSL certificate verify|subjectAltName|< HTTP/" | head

echo; echo "== 5. port 80 redirect (VM1 only) =="
curl --noproxy "*" -sI "http://$IP/" | head -3
