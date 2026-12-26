#!/usr/bin/env bash
# Run ON VM2 from the VM CONSOLE (not over SSH).  Usage: bash ufw_vm2.sh <admin-ip>
# Rules: default deny incoming | 8000 only from VM1 (.10) | 22 only from the admin IP | NO rule for 5432
set -e
ADMIN_IP="${1:?usage: bash ufw_vm2.sh <admin-ip>   e.g. 192.168.64.1}"
WEB_IP="192.168.64.10"

sudo ufw --force reset
sudo ufw default deny incoming
sudo ufw default allow outgoing
# SSH rule BEFORE enabling, so we do not lock ourselves out
sudo ufw allow from "$ADMIN_IP" to any port 22 proto tcp
sudo ufw allow from "$WEB_IP" to any port 8000 proto tcp
sudo ufw --force enable
sudo ufw status verbose
sudo ufw status numbered
