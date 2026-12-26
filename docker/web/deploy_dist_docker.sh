#!/usr/bin/env bash
# Run on YOUR LAPTOP from the repo root: builds the Vue app and copies dist to the Docker VM.
# Usage: bash docker/web/deploy_dist_docker.sh <user-on-docker-vm>
# (The repo must already be cloned on the Docker VM in /opt/firewalldesk)
set -e
VM_USER="${1:?usage: deploy_dist_docker.sh <user-on-docker-vm>}"
cd "$(dirname "$0")/../../frontend"
npm install
npm run build
ssh "${VM_USER}@192.168.64.30" "mkdir -p /opt/firewalldesk/docker/web/dist"
scp -r dist/* "${VM_USER}@192.168.64.30:/opt/firewalldesk/docker/web/dist/"
echo "Done. On the Docker VM:  docker compose up -d --build"
