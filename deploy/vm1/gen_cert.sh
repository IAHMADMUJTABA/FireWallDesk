#!/usr/bin/env bash
# Run ON VM1. Makes a self-signed certificate: CN = VM1 hostname, SAN = hostname AND the IP.
# The private key stays in /etc/ssl/firewalldesk (outside the repo). NEVER commit web.key.
set -e
HOST="bscs25064-web"
IP="192.168.64.10"
DIR="/etc/ssl/firewalldesk"

sudo mkdir -p "$DIR"
sudo openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
  -keyout "$DIR/web.key" -out "$DIR/web.crt" \
  -subj "/CN=$HOST" \
  -addext "subjectAltName=DNS:$HOST,IP:$IP"
sudo chmod 600 "$DIR/web.key"
echo "--- certificate ---"
sudo openssl x509 -in "$DIR/web.crt" -noout -subject -issuer -dates -ext subjectAltName
echo "Copy web.crt to your laptop for the --cacert test:  scp <user>@$IP:$DIR/web.crt ."
