set -e

sudo hostnamectl set-hostname bscs25064-web

if ! grep -q "api.lab.local" /etc/hosts; 
then
  echo "192.168.64.20 api.lab.local" | sudo tee -a /etc/hosts

fi

sudo apt update

sudo apt install -y nginx

sudo mkdir -p /var/www/app

sudo chown "$USER" /var/www/app

SCRIPT_DIR="$(dirname "$0")"

sudo cp "$SCRIPT_DIR/nginx-firewalldesk.conf" /etc/nginx/sites-available/firewalldesk

sudo ln -sf /etc/nginx/sites-available/firewalldesk /etc/nginx/sites-enabled/firewalldesk

sudo rm -f /etc/nginx/sites-enabled/default

sudo nginx -t

sudo systemctl enable --now nginx

sudo systemctl reload nginx

echo "VM1 setup complete! Now run deploy_dist.sh from your laptop."