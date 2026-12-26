#!/usr/bin/env bash
# Run ON the Docker VM from the repo folder: bash docker/web/gen_cert.sh
# Self-signed cert for the web container: CN = Docker VM hostname, SAN = hostname + IP.
# Output goes to docker/web/certs/ (gitignored). NEVER commit web.key.
set -e
HOST="bscs25064-docker"
IP="192.168.64.30"
DIR="$(dirname "$0")/certs"
mkdir -p "$DIR"
openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
  -keyout "$DIR/web.key" -out "$DIR/web.crt" \
  -subj "/CN=$HOST" \
  -addext "subjectAltName=DNS:$HOST,IP:$IP"
chmod 644 "$DIR/web.key"   # the nginx container user must be able to read it (it is only a lab key)
openssl x509 -in "$DIR/web.crt" -noout -subject -issuer -dates -ext subjectAltName
