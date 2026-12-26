#!/usr/bin/env bash
# Run ON VM1 from the VM CONSOLE (not over SSH).  Usage: bash ufw_vm1.sh <admin-ip>
# Rules: default deny incoming | 443 from anywhere | 80 (we redirect to HTTPS) | 22 only from the admin IP
set -e
ADMIN_IP="${1:?usage: bash ufw_vm1.sh <admin-ip>   e.g. 192.168.64.1}"

sudo ufw --force reset
sudo ufw default deny incoming
sudo ufw default allow outgoing
# SSH rule BEFORE enabling, so we do not lock ourselves out
sudo ufw allow from "$ADMIN_IP" to any port 22 proto tcp
sudo ufw allow 443/tcp
sudo ufw allow 80/tcp
sudo ufw --force enable
sudo ufw status verbose
sudo ufw status numbered
