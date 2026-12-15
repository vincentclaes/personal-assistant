#!/bin/bash
set -euo pipefail
exec >> /var/log/openclaw-setup.log 2>&1
echo "[$(date)] Starting OpenClaw bootstrap..."

export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y curl git sqlite3 unzip

# Node.js 20.x
curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
apt-get install -y nodejs

# Install OpenClaw globally
npm install -g openclaw

# Create dedicated openclaw user
useradd -m -s /bin/bash openclaw || true
mkdir -p /home/openclaw/.openclaw/workspace
mkdir -p /home/openclaw/.openclaw/memory
mkdir -p /home/openclaw/.openclaw/credentials
mkdir -p /home/openclaw/.openclaw/service-env
mkdir -p /home/openclaw/.aws
chown -R openclaw:openclaw /home/openclaw

echo "[$(date)] Bootstrap complete. Run deploy.sh to finish configuration." >> /var/log/openclaw-setup.log
touch /var/log/openclaw-bootstrap-done
