#!/usr/bin/env bash
# Run from the REPO ROOT after everything is merged and committed on main.
# Builds Project01_BSCS25064_BSCS25100.zip from Git-tracked files only
# (so .env, node_modules, venv and keys are never inside) and checks for secrets.
set -e
cd "$(dirname "$0")/.."
NAME="Project01_BSCS25064_BSCS25100"

bad=$(git ls-files | grep -E '(^|/)\.env$|\.key$|\.pem$|cookies.*\.txt$|node_modules/' || true)
if [ -n "$bad" ]; then echo "STOP - secret/unwanted files are tracked in Git:"; echo "$bad"; exit 1; fi

missing=""
for f in docker-compose.yml backend/Dockerfile deploy/vm1/nginx-firewalldesk.conf docker/web/nginx.conf; do
  [ -f "$f" ] || missing="$missing $f"
done
[ -z "$missing" ] || { echo "STOP - missing:$missing"; exit 1; }

rm -f "../$NAME.zip"
git ls-files | grep -v -E '^submission/.*\.zip$' | zip -q "../$NAME.zip" -@
# ufw status from both VMs (save them first, see notes)
for f in submission/ufw_vm1.txt submission/ufw_vm2.txt; do
  [ -f "$f" ] && zip -q "../$NAME.zip" "$f" || echo "WARNING: $f not found (the manual asks for ufw status of both VMs)"
done
echo "Created ../$NAME.zip"; unzip -l "../$NAME.zip" | tail -1
echo "Check inside: no .env, no *.key, no node_modules."
