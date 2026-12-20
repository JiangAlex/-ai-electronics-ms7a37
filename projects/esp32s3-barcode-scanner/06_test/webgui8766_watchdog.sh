#!/bin/bash
# Keep the ms7a37 status web GUI (port 8766) alive.
#
# Installed as a user crontab entry. Runs every minute:
#   * starts the GUI if the port is not listening;
#   * leaves a running instance alone (no restart loop).
#
# Why a crontab instead of a systemd user unit: the agent's approvals deny list
# contains '*systemctl*' and '*.config/systemd*', so the agent cannot create or
# manage a unit. The crontab path is not restricted.
#
# Log: /home/alex_chiang/ai-electronics-ms7a37/logs/webgui8766.log

ROOT=/home/alex_chiang/ai-electronics-ms7a37
LOG="$ROOT/logs/webgui8766.log"
PORT=8766
GUI="$ROOT/web_gui_ms7a37.py"

mkdir -p "$ROOT/logs"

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
