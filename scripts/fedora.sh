#!/usr/bin/env bash
# Fedora helper for the garage 3D repair guide app:
#   ./scripts/fedora.sh setup                  # install dnf deps (python3, numpy, pillow, pypdf, nodejs, chromium)
#   ./scripts/fedora.sh run [--lan] [PORT]     # run threaded no-cache server (use --lan for Tailscale/phone access)
#   ./scripts/fedora.sh service [--lan] [PORT] # install & start systemd --user service (garage.service)
#   ./scripts/fedora.sh status | stop          # check or stop the systemd user service
#   ./scripts/fedora.sh check                  # run layout + data checks across all cars
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
UNIT_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/systemd/user"
UNIT_FILE="$UNIT_DIR/garage.service"

usage() {
  sed -n '2,7p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,2\}//'
}

parse_serve_args() {
  HOST="127.0.0.1"
  PORT="8000"
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --lan) HOST="0.0.0.0"; shift ;;
      --host) HOST="$2"; shift 2 ;;
      --port) PORT="$2"; shift 2 ;;
      [0-9]*) PORT="$1"; shift ;;
      *) echo "Unknown option: $1" >&2; exit 2 ;;
    esac
  done
}

print_urls() {
  echo "Local:     http://127.0.0.1:${PORT}"
  if [[ "$HOST" == "0.0.0.0" ]]; then
    if command -v tailscale >/dev/null 2>&1; then
      TS_IP="$(tailscale ip -4 2>/dev/null | head -n1 || true)"
      [[ -n "$TS_IP" ]] && echo "Tailscale: http://${TS_IP}:${PORT}"
    fi
    LAN_IP="$(hostname -I 2>/dev/null | awk '{print $1}' || true)"
    [[ -n "$LAN_IP" ]] && echo "LAN:       http://${LAN_IP}:${PORT}"
  fi
}

cmd_setup() {
  if ! command -v dnf >/dev/null 2>&1; then
    echo "This setup command expects Fedora (dnf not found)." >&2
    exit 1
  fi
  echo "Installing Fedora packages for garage..."
  sudo dnf install -y python3 python3-numpy python3-pillow nodejs git-lfs
  if ! command -v google-chrome >/dev/null 2>&1 && ! command -v chromium-browser >/dev/null 2>&1 && ! command -v chromium >/dev/null 2>&1; then
    sudo dnf install -y chromium || true
  fi
  if ! python3 -c "import pypdf" >/dev/null 2>&1; then
    sudo dnf install -y python3-pypdf 2>/dev/null || python3 -m pip install --user pypdf
  fi
  echo "Fedora setup complete. Run: ./scripts/fedora.sh run --lan"
}

cmd_run() {
  parse_serve_args "$@"
  print_urls
  exec python3 "$ROOT/scripts/dev-server.py" --host "$HOST" --port "$PORT"
}

cmd_service() {
  parse_serve_args "$@"
  mkdir -p "$UNIT_DIR"
  cat >"$UNIT_FILE" <<EOF
[Unit]
Description=Garage 3D Repair Guide (local no-cache HTTP server)
After=network-online.target

[Service]
Type=simple
WorkingDirectory=$ROOT
ExecStart=/usr/bin/python3 $ROOT/scripts/dev-server.py --host $HOST --port $PORT
Restart=on-failure
RestartSec=3

[Install]
WantedBy=default.target
EOF
  systemctl --user daemon-reload
  systemctl --user enable --now garage.service
  if command -v loginctl >/dev/null 2>&1; then
    loginctl enable-linger "$USER" 2>/dev/null || true
  fi
  echo "Installed and started $UNIT_FILE"
  print_urls
  if [[ "$HOST" == "0.0.0.0" ]] && command -v firewall-cmd >/dev/null 2>&1 && firewall-cmd --state >/dev/null 2>&1; then
    echo "Tip: if LAN/Tailscale is blocked by firewalld, allow port ${PORT}/tcp:"
    echo "  sudo firewall-cmd --add-port=${PORT}/tcp --permanent && sudo firewall-cmd --reload"
  fi
}

cmd_status() {
  systemctl --user status garage.service --no-pager
}

cmd_stop() {
  systemctl --user stop garage.service
  echo "Stopped garage.service"
}

cmd_check() {
  cd "$ROOT"
  node scripts/check-layout.mjs
  for dir in cars/*/; do
    [[ -f "${dir}data/parts.js" ]] || continue
    echo "--- ${dir%/} ---"
    node scripts/check-data.mjs "${dir%/}" | tail -n 1
  done
}

case "${1:-help}" in
  setup) shift; cmd_setup "$@" ;;
  run) shift; cmd_run "$@" ;;
  service) shift; cmd_service "$@" ;;
  status) cmd_status ;;
  stop) cmd_stop ;;
  check) cmd_check ;;
  *) usage ;;
esac
