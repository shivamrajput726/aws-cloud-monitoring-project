#!/usr/bin/env bash
set -euo pipefail

CONFIG_SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_SRC="$CONFIG_SRC_DIR/amazon-cloudwatch-agent.json"

echo "[1/4] Install amazon-cloudwatch-agent (dnf/yum)"
if command -v dnf >/dev/null 2>&1; then
  dnf -y install amazon-cloudwatch-agent
else
  yum -y install amazon-cloudwatch-agent
fi

echo "[2/4] Copy config"
CONFIG_DST="/opt/aws/amazon-cloudwatch-agent/etc/amazon-cloudwatch-agent.json"
cp -f "$CONFIG_SRC" "$CONFIG_DST"

echo "[3/4] Start agent with config"
/opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl \
  -a fetch-config \
  -m ec2 \
  -c "file:$CONFIG_DST" \
  -s

echo "[4/4] Status"
/opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl -m ec2 -a status || true

