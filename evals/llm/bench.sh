#!/bin/bash
# Run on the GPU host (copied to ~/llm/bench.sh). Usage:
#   bench.sh <tag> <model.gguf> "<ncmoe values e.g. 34 40>" [extra llama-bench args...]
# For each ncmoe value: prompt processing (pp512/8192/32768) and generation
# (tg128 at depth 0 and 32768), 3 repetitions each, plus peak VRAM.
# A value that runs out of VRAM is recorded as FAIL and the next value continues.
# Output: ~/llm/bench/<tag>_ncmoe<N>.{pp,tg}.jsonl and a summary in the log.
set -uo pipefail
TAG=$1; MODEL=$2; NCMOE_LIST=$3; shift 3
BIN=~/src/llama.cpp/build/bin/llama-bench
OUT=~/llm/bench; mkdir -p "$OUT"
~/llm/serve.sh stop >/dev/null 2>&1 || true
for N in $NCMOE_LIST; do
  T="${TAG}_ncmoe${N}"
  nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -lms 500 > "$OUT/$T.vram" &
  SMI=$!
  "$BIN" -m "$MODEL" -ngl 99 -fa 1 -t 6 -r 3 -ncmoe "$N" \
    -p 512,8192,32768 -n 0 -o jsonl "$@" > "$OUT/$T.pp.jsonl" 2> "$OUT/$T.pp.err"
  PP=$?
  "$BIN" -m "$MODEL" -ngl 99 -fa 1 -t 6 -r 3 -ncmoe "$N" \
    -p 0 -n 128 -d 0,32768 -o jsonl "$@" > "$OUT/$T.tg.jsonl" 2> "$OUT/$T.tg.err"
  TG=$?
  kill $SMI 2>/dev/null; wait $SMI 2>/dev/null
  echo "$T pp_exit=$PP tg_exit=$TG peak_vram_mib=$(sort -n "$OUT/$T.vram" | tail -1)"
done
echo "BENCH_DONE $TAG"
