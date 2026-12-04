#!/bin/sh
# Explicit user approval required: installs official Docker packages inside Ubuntu WSL.
# No Windows feature, BIOS, firewall policy, or user group changes are made.
set -eu
test "$(id -u)" = 0 || { echo 'Run only after approval as root inside existing Ubuntu WSL'; exit 1; }
. /etc/os-release
test "$ID" = ubuntu
apt-get update
apt-get install -y ca-certificates curl
install -m 0755 -d /etc/apt/keyrings
curl --fail --silent --show-error https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
cat > /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $VERSION_CODENAME
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF
apt-get update
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
systemctl start docker
docker version
docker compose version
