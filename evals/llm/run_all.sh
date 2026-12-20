#!/bin/bash
# Task 7: run all 5 configs in order, switching the remote model as needed.
# Resumable: run_eval.py skips items already in results/<config>.jsonl.
#   nohup ./run_all.sh > results/run_all.log 2>&1 &
set -uo pipefail
cd "$(dirname "$0")"
HOST=alex_chiang@100.70.162.36
declare -A SERVE=([Q3-Inst]=qwen3-inst [Q4-off]=qwen4 [Q4-low]=qwen4 [Q3-Think]=qwen3-think [Q4-high]=qwen4 [Q35-off]=qwen35-9b [Q35-think]=qwen35-9b)
CURRENT=""
for C in ${CONFIGS:-Q3-Inst Q4-off Q4-low Q3-Think Q4-high}; do
  M=${SERVE[$C]}
  if [ "$M" != "$CURRENT" ]; then
    echo "$(date '+%F %T') start server $M"
    ssh -o BatchMode=yes "$HOST" "~/llm/serve.sh $M >/dev/null; for i in \$(seq 1 100); do sleep 3; L=~/llm/logs/\$(ls -t ~/llm/logs | grep server_$M | head -1); grep -qE 'listening|exiting' \$L && break; done; grep -q listening \$L" \
      || { echo "server $M failed to start"; exit 1; }
    CURRENT=$M
  fi
  echo "$(date '+%F %T') run $C"
  python3 run_eval.py run --config "$C"
  python3 run_eval.py summarize > /dev/null
done
echo "$(date '+%F %T') ALL_DONE"
