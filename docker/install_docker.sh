#!/usr/bin/env bash
# Run ON the Docker VM (needs the NAT adapter for internet). Installs Docker Engine (NOT Docker Desktop).
# Do NOT enable UFW on this VM: published Docker ports bypass UFW anyway.
set -e
sudo hostnamectl set-hostname bscs25064-docker
sudo apt-get update
sudo apt-get install -y ca-certificates curl gnupg nmap netcat-openbsd git openssl
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor --yes -o /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list >/dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker "$USER"
sudo systemctl enable --now docker
docker --version
docker compose version
echo "Log out and log in once so the docker group works without sudo."
