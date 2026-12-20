#!/bin/bash
# Usage: serve.sh qwen4|qwen3-inst|qwen3-think|qwen35-9b|stop  [extra llama-server args...]
# Binds only to the Tailscale address; requires API key file.
set -euo pipefail
BIN=~/src/llama.cpp/build/bin/llama-server
M=~/models
HOST=100.70.162.36
PORT=8080
LOG=~/llm/logs
mkdir -p "$LOG"
pkill -x llama-server 2>/dev/null && sleep 3 || true
NAME=${1:?model}; shift || true
[ "$NAME" = stop ] && exit 0
# Tuned in Task 5 (perf). Override with env QWEN3_NCMOE / QWEN4_NCMOE.
QWEN3_NCMOE=${QWEN3_NCMOE:-40}
QWEN4_NCMOE=${QWEN4_NCMOE:-40}
COMMON=(--host "$HOST" --port "$PORT" --api-key-file ~/llm/api_key --jinja -c 65536 -fa on -ngl 99 --threads 6 -ub 1024 -b 1024 --cache-ram 32768 --no-webui --metrics)
case "$NAME" in
  qwen4)
    ARGS=(-m "$M/Qwen4-35B-A3B-GGUF/UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf"
          --load-mode mmap --lazy-mode on -ot per_layer_token_embd=CPU
          --n-cpu-moe "$QWEN4_NCMOE" --spec-type draft-mtp --spec-draft-n-max 2 -np 5 --kv-unified) ;;
  qwen3-inst)
    ARGS=(-m "$M/Qwen3-30B-A3B-Instruct-2507-GGUF/Qwen3-30B-A3B-Instruct-2507-UD-Q4_K_XL.gguf"
          --n-cpu-moe "$QWEN3_NCMOE" -ctk q8_0 -ctv q8_0) ;;
  qwen3-think)
    ARGS=(-m "$M/Qwen3-30B-A3B-Thinking-2507-GGUF/Qwen3-30B-A3B-Thinking-2507-UD-Q4_K_XL.gguf"
          --n-cpu-moe "$QWEN3_NCMOE" -ctk q8_0 -ctv q8_0) ;;
  qwen35-9b)
    # Fits fully in 8 GB: no expert offload. MTP draft depth via env Q35_DRAFT (default 2).
    ARGS=(-m "$M/Qwen3.5-9B-MTP-GGUF/Qwen3.5-9B-UD-Q4_K_XL.gguf"
          -ctk q8_0 -ctv q8_0 --spec-type draft-mtp --spec-draft-n-max "${Q35_DRAFT:-2}" -ub 512 -b 512) ;;
  *) echo "unknown model $NAME" >&2; exit 1 ;;
esac
TS=$(date +%Y%m%d_%H%M%S)
setsid nohup "$BIN" "${COMMON[@]}" "${ARGS[@]}" "$@" > "$LOG/server_${NAME}_$TS.log" 2>&1 < /dev/null &
echo "$NAME" > ~/llm/current
echo "started $NAME pid $! log $LOG/server_${NAME}_$TS.log"
