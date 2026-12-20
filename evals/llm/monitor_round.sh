#!/usr/bin/env bash
# Monitor one Telegram group round on the 5 production profiles.
#   monitor_round.sh "2026-12-07 21:27"   (start time, local)
# Prints per-profile: inbound / responses, API calls (model, latency, input tokens),
# fallback / compression events; relay decisions; new project files; reference repo status.
set -uo pipefail
START=${1:?start time "YYYY-MM-DD HH:MM"}
PROJ=$HOME/ai-electronics/projects/esp32s3-barcode-scanner
REF=$HOME/projects/esp32s3-barcode-scanner
after() { awk -v s="$START" 'substr($0,1,16) >= s'; }
for p in orgarch orgarch-rd orgarch-product orgarch-ceo orgarch-qa; do
  L=$HOME/.hermes/profiles/$p/logs
  calls=$(after < "$L/agent.log" | grep -c "API call #")
  local_calls=$(after < "$L/agent.log" | grep "API call #" | grep -c "provider=custom")
  mm_calls=$(after < "$L/agent.log" | grep "API call #" | grep -c "provider=minimax")
  inb=$(after < "$L/gateway.log" | grep -c "inbound message")
  resp=$(after < "$L/gateway.log" | grep -c "response ready")
  fb=$(after < "$L/agent.log" | grep -ciE "fallback (activated|to)|switching to fallback|activating fallback")
  cmp=$(after < "$L/agent.log" | grep -ciE "compression")
  last=$(after < "$L/agent.log" | grep "API call #" | tail -1 | sed -E 's/^([0-9-]+ [0-9:]+).*in=([0-9]+).*latency=([0-9.]+s).*/\1 in=\2 \3/')
  printf "%-16s inbound=%s resp=%s calls=%s (local %s / minimax %s) fallback=%s compress=%s last=[%s]\n" \
    "$p" "$inb" "$resp" "$calls" "$local_calls" "$mm_calls" "$fb" "$cmp" "$last"
  after < "$L/gateway.log" | grep "response ready" | sed -E 's/^([0-9-]+ [0-9:]+).*time=([0-9.]+s) api_calls=([0-9]+).*/    response \1 time=\2 calls=\3/'
done
echo "-- relay"
awk -v s="${START:11:5}" -F'"t": "' '{split($2,a,"\""); if (a[1] >= s) print}' "$HOME/.hermes/bot-relay-guard/decisions.log" | cut -c1-140
echo "-- project files changed since start"
find "$PROJ" -type f -newermt "$START" -printf "%TT %P\n" | cut -c1-8,20- | sort
echo "-- reference repo: $(git -C "$REF" status --short | wc -l) changes"
