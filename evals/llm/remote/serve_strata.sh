#!/bin/bash
# Strata (Qwen4-35B-A3B UD-IQ4_XS) — thin wrapper around the systemd user service `strata`
# (2026-12-09: auto-start at boot; see ~/.config/systemd/user/strata.service).
#   serve_strata.sh            start / restart (stops llama-server first: both need the GPU)
#   serve_strata.sh stop
#   serve_strata.sh status
set -euo pipefail
case "${1:-start}" in
  stop)   systemctl --user stop strata; echo "strata stopped" ;;
  status) systemctl --user --no-pager status strata | head -12 ;;
  start|restart)
    pkill -x llama-server 2>/dev/null || true
    systemctl --user restart strata
    echo "strata (re)started — logs: journalctl --user -u strata -f" ;;
  *) echo "usage: $0 [start|stop|status]" >&2; exit 1 ;;
esac
