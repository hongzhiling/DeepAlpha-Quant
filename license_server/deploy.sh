#!/usr/bin/env bash
# DeepAlpha-Quant Pro License Server - Deploy on Hong Kong VPS
#
# Usage on server (root):
#   1. Upload code:   scp -r license_server root@YOUR_IP:/opt/
#   2. Upload key:    scp license_server/server_private_key.pem root@YOUR_IP:/opt/license_server/
#   3. Run this:      ADMIN_TOKEN=your_secret bash deploy.sh license.yourdomain.com
#
# Run as root on fresh Ubuntu 22.04/24.04

set -e

DOMAIN="${1:-license.example.com}"
APP_DIR="/opt/license_server"

echo "=== [1/5] Installing Python and Caddy ==="
apt-get update -y
apt-get install -y python3 python3-pip python3-venv curl debian-keyring debian-archive-keyring apt-transport-https

if ! command -v caddy &> /dev/null; then
    curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/gpg.key' | gpg --dearmor -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
    curl -1sLf 'https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt' > /etc/apt/sources.list.d/caddy-stable.list
    apt-get update -y
    apt-get install -y caddy
fi

echo "=== [2/5] Installing Python dependencies ==="
cd $APP_DIR
python3 -m venv venv
./venv/bin/pip install --upgrade pip
./venv/bin/pip install -r requirements.txt

if [ ! -f server_private_key.pem ]; then
    echo "WARNING: server_private_key.pem not found in $APP_DIR"
    echo "         Upload it before starting the service."
fi

echo "=== [3/5] Setting up systemd service ==="
cat > /etc/systemd/system/license-server.service <<UNIT
[Unit]
Description=DeepAlpha-Quant Pro License Server
After=network.target

[Service]
Type=simple
WorkingDirectory=$APP_DIR
ExecStart=$APP_DIR/venv/bin/python app.py
Restart=always
RestartSec=5
Environment=ADMIN_TOKEN=${ADMIN_TOKEN:-change-me-please}

[Install]
WantedBy=multi-user.target
UNIT

systemctl daemon-reload
systemctl enable license-server
systemctl restart license-server

echo "=== [4/5] Configuring Caddy reverse proxy (auto HTTPS) ==="
cat > /etc/caddy/Caddyfile <<CADDY
$DOMAIN {
    reverse_proxy localhost:8000
    encode gzip
}
CADDY

systemctl restart caddy

echo "=== [5/5] Done ==="
echo ""
echo "Health check:  curl https://$DOMAIN/health"
echo "Admin list:    curl -H 'Authorization: Bearer \$ADMIN_TOKEN' https://$DOMAIN/api/admin/licenses"
echo ""
echo "IMPORTANT: Point your domain's DNS A record to this server's IP first!"
