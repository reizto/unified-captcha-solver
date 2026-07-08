#!/usr/bin/env bash
set -euo pipefail
APP_DIR=${APP_DIR:-/opt/unified-captcha-solver}
SERVICE=/etc/systemd/system/unified-captcha-solver.service

sudo mkdir -p "$APP_DIR"
sudo rsync -a --delete --exclude .git --exclude .venv ./ "$APP_DIR"/
sudo chown -R ubuntu:ubuntu "$APP_DIR"

sudo -u ubuntu python3 -m venv "$APP_DIR/.venv"
sudo -u ubuntu "$APP_DIR/.venv/bin/pip" install -r "$APP_DIR/requirements.txt"

sudo cp "$APP_DIR/systemd/unified-captcha-solver.service" "$SERVICE"
sudo systemctl daemon-reload
sudo systemctl enable --now unified-captcha-solver
sudo systemctl status unified-captcha-solver --no-pager
