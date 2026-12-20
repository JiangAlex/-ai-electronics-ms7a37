#!/usr/bin/env bash
# Archive ~/ai-electronics (excluding backups/ and logs/) into backups/, keep newest 14.
# Usage: backup.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
BACKUP_DIR="$ROOT/backups"
KEEP=14
TS="$(date +%Y%m%d_%H%M%S)"
OUT="$BACKUP_DIR/ai-electronics-$TS.tar.gz"

mkdir -p "$BACKUP_DIR"
tar -czf "$OUT" -C "$(dirname "$ROOT")" \
  --exclude="$(basename "$ROOT")/backups" \
  --exclude="$(basename "$ROOT")/logs" \
  "$(basename "$ROOT")"
chmod 600 "$OUT"
sha256sum "$OUT" > "$OUT.sha256"

# --- component library (SQLite) ---
# The official component/part database is the SQLite file. The tarball above
# only catches it by luck of timing and cannot be trusted as a backup, so the
# database gets its own consistent snapshot using sqlite3's online backup
# API (safe while the database is being written to).
DB="$ROOT/shared/metadata/component_library.db"
DB_BACKUP_DIR="$ROOT/shared/metadata/backups"
if [ -f "$DB" ]; then
  mkdir -p "$DB_BACKUP_DIR"
  DB_OUT="$DB_BACKUP_DIR/component_library.db.bak_$TS"
  if command -v sqlite3 >/dev/null 2>&1; then
    sqlite3 "$DB" ".backup '$DB_OUT'"
  else
    # no sqlite3 CLI: copy the file (and its WAL sidecars) as-is
    cp -p "$DB" "$DB_OUT"
    for side in -wal -shm; do
      [ -f "$DB$side" ] && cp -p "$DB$side" "$DB_OUT$side" || true
    done
  fi
  sha256sum "$DB_OUT" > "$DB_OUT.sha256"
  chmod 600 "$DB_OUT" "$DB_OUT.sha256"
  # keep the newest 14 database snapshots
  ls -1t "$DB_BACKUP_DIR"/component_library.db.bak_* 2>/dev/null \
    | grep -v '\.sha256$' | tail -n +$((KEEP + 1)) | while read -r old; do
        rm -f -- "$old" "$old.sha256"
      done
  echo "Component library backup: $DB_OUT"
fi

# Retention: keep the newest $KEEP archives.
ls -1t "$BACKUP_DIR"/ai-electronics-*.tar.gz 2>/dev/null | tail -n +$((KEEP + 1)) | while read -r old; do
  rm -f -- "$old" "$old.sha256"
done

echo "Backup written: $OUT"
