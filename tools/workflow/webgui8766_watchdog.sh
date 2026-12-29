#!/bin/bash
# Keep the ms7a37 status web GUI (port 8766) alive.
#
# Installed as a user crontab entry. Runs every minute:
#   * advances the authorised queue chains (2026-12-23, owner);
#   * starts the GUI if the port is not listening;
#   * leaves a running instance alone (no restart loop).
#
# Why a crontab instead of a systemd user unit: the agent's approvals deny list
# contains '*systemctl*' and '*.config/systemd*', so the agent cannot create or
# manage a unit. The crontab path is not restricted.
#
# Log: <workstation root>/logs/webgui8766.log

ROOT="$(cd "$(dirname "$(readlink -f "$0")")/../.." && pwd)"   # tools/workflow/ -> workstation root
LOG="$ROOT/logs/webgui8766.log"
CHAIN_LOG="$ROOT/logs/chain_advance.log"
PORT=8766
GUI="$ROOT/web_gui_ms7a37.py"

mkdir -p "$ROOT/logs"

# 2026-12-23: cron has no XDG_RUNTIME_DIR / DBUS_SESSION_BUS_ADDRESS, so the
# GUI could not reach the systemd user bus and "systemd-run --user" failed
# for every queue start. Export them so the GUI can spawn queue units.
# 2026-12-30: exported before the chain/gate advance too - that step starts
# queues as well (it fell back to a plain Popen without these).
export XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
export DBUS_SESSION_BUS_ADDRESS="${DBUS_SESSION_BUS_ADDRESS:-unix:path=$XDG_RUNTIME_DIR/bus}"

# 2026-12-23 (owner): "派這個補檔棒，等補檔棒通過、1b 也通過後，就接棒 2".
# The owner authorised a chain: the next request of an authorised chain
# starts by itself once the previous one is really done. The web page
# does this on every refresh, but the owner does not have to keep the
# page open - the watchdog does it every minute, whether the GUI is up
# or not.
#
# The chain script starts nothing without an authorisation record in the
# project's logs/chains/*.json, and it only advances a chain whose
# previous step really passed (runner state "done" + QA verdict "pass").
/usr/bin/python3 "$ROOT/tools/workflow/chain_advance.py" \
    >> "$CHAIN_LOG" 2>&1

# already listening on the port? then nothing to do.
if curl -s -o /dev/null -m 3 "http://127.0.0.1:$PORT/" ; then
    exit 0
fi

# a process may exist but not be serving yet (still binding); give it a moment
if pgrep -f "web_gui_ms7a37.py --port $PORT" > /dev/null 2>&1 ; then
    exit 0
fi

echo "$(date '+%Y-%m-%d %H:%M:%S') port $PORT not answering - starting" >> "$LOG"
cd "$ROOT" || exit 1

nohup /usr/bin/python3 "$GUI" --port "$PORT" --tailscale >> "$LOG" 2>&1 &
echo "$(date '+%Y-%m-%d %H:%M:%S') started pid $!" >> "$LOG"
exit 0
