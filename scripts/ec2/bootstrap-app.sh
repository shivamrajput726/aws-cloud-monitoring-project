#!/usr/bin/env bash
set -euo pipefail

APP_DIR="/opt/sample-app"
APP_CODE_DIR="$APP_DIR/app"
LOG_DIR="/var/log/sample-app"
SERVICE_NAME="sample-app"
RUN_USER="sampleapp"

echo "[1/6] Create user and directories"
id -u "$RUN_USER" >/dev/null 2>&1 || useradd --system --create-home "$RUN_USER"
mkdir -p "$APP_DIR" "$LOG_DIR"
chown -R "$RUN_USER":"$RUN_USER" "$APP_DIR" "$LOG_DIR"

echo "[2/6] Install Python dependencies (dnf/yum)"
if command -v dnf >/dev/null 2>&1; then
  dnf -y install python3 python3-pip
else
  yum -y install python3 python3-pip
fi

echo "[3/6] Copy application code to $APP_DIR"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

rm -rf "$APP_CODE_DIR"
mkdir -p "$APP_CODE_DIR"

# Copy the whole app folder (app.py, wsgi.py, sample_app/ package, requirements).
cp -R "$REPO_ROOT/app/"* "$APP_CODE_DIR/"
chown -R "$RUN_USER":"$RUN_USER" "$APP_DIR"

echo "[4/6] Create virtualenv and install requirements"
python3 -m venv "$APP_DIR/venv"
"$APP_DIR/venv/bin/pip" install --upgrade pip
"$APP_DIR/venv/bin/pip" install -r "$APP_CODE_DIR/requirements.txt"

echo "[5/6] Install systemd service"
cp -f "$REPO_ROOT/ec2/systemd/sample-app.service" "/etc/systemd/system/$SERVICE_NAME.service"
systemctl daemon-reload
systemctl enable --now "$SERVICE_NAME"

echo "[6/6] Done"
systemctl status "$SERVICE_NAME" --no-pager || true
