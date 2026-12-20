#!/usr/bin/env bash
# Teacher only: make sure NO EasyEDA Pro process is left (two owner processes = BRIDGE_NOT_READY).
# Run before handing EasyEDA to the student and before grading. Never while the owner has a GUI window open.
timeout 30 easyeda-pro stop > /dev/null 2>&1 < /dev/null
for i in $(seq 1 15); do
  pids=$(ps -eo pid=,args= | awk '$2 ~ /^\/opt\/apps\/easyeda-pro\/easyeda-pro$/ && $3 ~ /^--owner/ {print $1}')
  [ -z "$pids" ] && break
  [ "$i" -ge 5 ] && kill $pids 2>/dev/null
  [ "$i" -ge 10 ] && kill -9 $pids 2>/dev/null
  sleep 2
done
left=$(ps -eo args= | grep -c "^/opt/apps/easyeda-pro/easyeda-pro")
echo "easyeda processes left: $left"
