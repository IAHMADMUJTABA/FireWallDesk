#!/usr/bin/env bash
# Run ON VM1 from the repo folder (deploy/vm1). Creates the cert, installs the new Nginx config, reloads.
set -e
cd "$(dirname "$0")"
[ -f /etc/ssl/firewalldesk/web.crt ] || bash gen_cert.sh
sudo cp nginx-firewalldesk.conf /etc/nginx/sites-available/firewalldesk
sudo ln -sf /etc/nginx/sites-available/firewalldesk /etc/nginx/sites-enabled/firewalldesk
sudo nginx -t
sudo systemctl reload nginx
sudo ss -tulnp | grep nginx
echo "Test:  curl -vk https://192.168.64.10/api/v1/health"
