#!/usr/bin/env bash
# eda_diag.sh — Kiro / owner maintenance tool for EasyEDA Pro freezes (2026-12-11).
# Not for agents (approvals.deny blocks '*easyeda-pro*' and this path for them anyway).
#
#   eda_diag.sh            capture state while EasyEDA is hung -> logs/eda_diag/<time>.txt
#   eda_diag.sh recover    capture, then kill every EasyEDA editor process by PID
#                          (owner, zygote, gpu, renderer, crashpad, incl. orphans with ppid 1).
#                          Gateway MCP servers ('easyeda-pro --mcp stdio') and their children
#                          are left alone.
#
# Background: 2026-12-10 14:09 and 2026-12-11 11:42 EasyEDA stopped answering (ping/open 60 s
# timeout, no new log lines) after ~30-40 start/stop cycles in a short time (part_lookup.py
# starts and stops the server on every call when none is running). Cause not confirmed; this
# script records what the hung owner is doing so the next freeze can be diagnosed.
# Prevention: for many lookups, open one session first so part_lookup.py reuses the server.
# Never use `pkill -f "easyeda-pro --owner"`: it also matches the calling shell.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUTDIR="$ROOT/logs/eda_diag"
mkdir -p "$OUTDIR"
OUT="$OUTDIR/$(date +%Y%m%d_%H%M%S).txt"
APP=/opt/apps/easyeda-pro/
LOGDIR="$HOME/Documents/EasyEDA-Pro/logs/warn"

# PIDs of the MCP servers and all their descendants (to exclude)
mcp_tree() {
  local roots kids
  roots=$(ps -eo pid=,args= | awk '/easyeda-pro --mcp/ && !/awk/ {print $1}')
  kids=$roots
  while [ -n "$kids" ]; do
    kids=$(for k in $kids; do ps -o pid= --ppid "$k"; done)
    roots="$roots $kids"
  done
  echo $roots
}

editor_pids() {
  local skip; skip=" $(mcp_tree) "
  ps -eo pid=,args= | while read -r pid args; do
    case "$args" in "$APP"*) [[ "$skip" == *" $pid "* ]] || echo "$pid" ;; esac
  done
}

{
  echo "== eda_diag $(date '+%F %T')  uptime: $(uptime)"
  echo "== editor processes (excluding gateway MCP trees)"
  for p in $(editor_pids); do ps -o pid=,ppid=,stat=,pcpu=,rss=,nlwp=,etime=,args= -p "$p" | cut -c1-200; done
  OWNER=""
  for p in $(editor_pids); do
    # 4.1.123 starts the owner as "easyeda-pro --no-sandbox --owner ..."; match --owner anywhere
    case "$(ps -o args= -p "$p")" in "${APP}easyeda-pro "*" --owner"*|"${APP}easyeda-pro --owner"*) OWNER=$p; break ;; esac
  done
  if [ -n "${OWNER:-}" ]; then
    echo "== owner $OWNER: wchan=$(cat /proc/$OWNER/wchan 2>/dev/null)"
    echo "-- cpu samples (%):"; for i in 1 2 3; do ps -o pcpu= -p "$OWNER"; sleep 1; done
    echo "-- thread states:"; ps -L -o stat= -p "$OWNER" | sort | uniq -c
    echo "-- open files (non-device):"; ls -l /proc/$OWNER/fd 2>/dev/null | awk '{print $NF}' | grep -v -E '^(/dev|pipe:|anon_inode|socket:)' | sort | uniq -c | sort -rn | head -20
    echo "-- tcp connections of owner and children:"
    for p in $OWNER $(ps -o pid= --ppid "$OWNER"); do ss -tnp 2>/dev/null | grep "pid=$p,"; done | awk '{print $1, $4, $5}' | sort | uniq -c
    echo "-- listening unix sockets:"; ss -xlp 2>/dev/null | grep "pid=$OWNER," | head
  else
    echo "== no owner process"
  fi
  echo "== doctor (15 s)"; timeout 15 easyeda-pro doctor </dev/null 2>/dev/null | grep '^{' | tail -1
  echo "== network: pro.easyeda.com"; curl -s -o /dev/null -w '%{http_code} %{time_total}s\n' -m 10 https://pro.easyeda.com/
  echo "== last EasyEDA log lines"; tail -n 15 "$LOGDIR/$(date +%Y%m%d).log" 2>/dev/null
} > "$OUT" 2>&1
echo "diag: $OUT"

if [ "${1:-}" = "recover" ]; then
  pids=$(editor_pids)
  [ -n "$pids" ] && kill $pids 2>/dev/null
  sleep 4
  pids=$(editor_pids)
  [ -n "$pids" ] && kill -9 $pids 2>/dev/null
  sleep 1
  left=$(editor_pids | wc -w)
  echo "recover: killed EasyEDA editor processes; remaining: $left" | tee -a "$OUT"
  echo "next: wait a few minutes, then 'easyeda-pro open --headless'; still hung -> reboot; last resort: rename ~/.config/EasyEDA-Pro/cache.x64.3 (owner approval)." | tee -a "$OUT"
fi
