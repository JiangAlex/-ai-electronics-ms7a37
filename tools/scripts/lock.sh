#!/usr/bin/env bash
# Make agent-facing config read-only so Hermes agents cannot edit their own
# instructions or tools (skill_manage / write_file / patch get PermissionError).
# Agents run as the same Unix user, so this is a guard rail, not a sandbox;
# `git status` shows any change that slips through.
#
# Usage:
#   lock.sh          # read-only (default state)
#   lock.sh unlock   # writable, for maintenance by Kiro / the owner
#   lock.sh status
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TARGETS=("$ROOT/skills" "$ROOT/agents" "$ROOT/tools/scripts" "$ROOT/tools/plugins" "$ROOT/tools/easyeda" "$ROOT/tools/easyeda-format" "$ROOT/PROJECT_RULES.md")

case "${1:-lock}" in
  lock)   chmod -R a-w "${TARGETS[@]}"; echo "locked (read-only): ${TARGETS[*]#$ROOT/}" ;;
  unlock) chmod -R u+w "${TARGETS[@]}"; echo "unlocked (writable): ${TARGETS[*]#$ROOT/}" ;;
  status)
    for t in "${TARGETS[@]}"; do
      if [[ -n "$(find "$t" -perm -u+w -print -quit)" ]]; then s=writable; else s=read-only; fi
      printf '%-22s %s\n' "${t#$ROOT/}" "$s"
    done ;;
  *) echo "usage: $0 [lock|unlock|status]" >&2; exit 1 ;;
esac
