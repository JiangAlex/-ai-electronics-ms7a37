#!/usr/bin/env bash
# Kiro feasibility helper: run EasyEDA CLI with output to a file (server inherits stdout; a pipe would hang).
# Usage: eda.sh <cli args...>
OUT="$(dirname "$0")/.eda_out.$$"
timeout "${EDA_TIMEOUT:-200}" easyeda-pro "$@" > "$OUT" 2>/dev/null < /dev/null
rc=$?
grep '^{' "$OUT" | tail -1
rm -f "$OUT"
exit $rc
