#!/usr/bin/env bash
set -e
if [ "$(id -u)" -ne 0 ]; then
  echo "Run with sudo: sudo bash $0"
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
APP_DIR="/opt/firewalldesk/backend"

apt update
apt install -y python3-venv python3-pip postgresql postgresql-contrib ufw openssl

systemctl enable --now postgresql

id -u fwdesk >/dev/null 2>&1 || useradd --system --home /opt/firewalldesk --shell /usr/sbin/nologin fwdesk

mkdir -p "$APP_DIR"
cp -r "$REPO_DIR/backend/app" "$REPO_DIR/backend/requirements.txt" "$REPO_DIR/backend/.env.example" "$APP_DIR/"

python3 -m venv "$APP_DIR/venv"
"$APP_DIR/venv/bin/pip" install --upgrade pip
"$APP_DIR/venv/bin/pip" install -r "$APP_DIR/requirements.txt" gunicorn
if [ ! -f "$APP_DIR/.env" ]; then
  DB_PASS="$(openssl rand -hex 16)"
  JWT_SECRET="$(openssl rand -hex 32)"
  FERNET_KEY="$("$APP_DIR/venv/bin/python" -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")"
  ADMIN_PASS="${ADMIN_PASS:-$(openssl rand -hex 8)}"

  pushd /tmp >/dev/null
  sudo -u postgres psql -tc "SELECT 1 FROM pg_roles WHERE rolname='fwdesk'" | grep -q 1 || sudo -u postgres psql -c "CREATE USER fwdesk WITH PASSWORD '$DB_PASS';"
  sudo -u postgres psql -c "ALTER USER fwdesk WITH PASSWORD '$DB_PASS';"
  sudo -u postgres psql -tc "SELECT 1 FROM pg_database WHERE datname='firewalldesk'" | grep -q 1 || sudo -u postgres psql -c "CREATE DATABASE firewalldesk OWNER fwdesk;"
  popd >/dev/null

  cat > "$APP_DIR/.env" <<EOF
DATABASE_URL=postgresql+psycopg2://fwdesk:${DB_PASS}@127.0.0.1:5432/firewalldesk
JWT_SECRET=${JWT_SECRET}
JWT_EXPIRE_MINUTES=30
FERNET_KEY=${FERNET_KEY}
COOKIE_SECURE=false
SERVER_IP=192.168.64.20
ADMIN_EMAIL=admin@example.com
ADMIN_PASSWORD=${ADMIN_PASS}
EOF
  echo "Created $APP_DIR/.env"
  echo "Admin login -> admin@example.com / ${ADMIN_PASS}"
fi
chown -R fwdesk:fwdesk /opt/firewalldesk
chmod 600 "$APP_DIR/.env"
cp "$SCRIPT_DIR/01-netplan.yaml" /etc/netplan/01-netplan.yaml
chmod 600 /etc/netplan/01-netplan.yaml
netplan apply
cp "$SCRIPT_DIR/fwdesk.service" /etc/systemd/system/fwdesk.service
systemctl daemon-reload
systemctl enable fwdesk
systemctl restart fwdesk
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp
ufw allow from 192.168.64.10 to any port 8000 proto tcp
ufw --force enable
echo "VM2 setup done."
