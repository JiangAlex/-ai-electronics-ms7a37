#!/usr/bin/env bash
# Create a new electronics project from projects/PROJECT_TEMPLATE.
# Usage: new_project.sh <project-name>
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
NAME="${1:-}"

if [[ ! "$NAME" =~ ^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$ ]]; then
  echo "Usage: $0 <project-name>  (letters, digits, '-' or '_', max 64 chars)" >&2
  exit 1
fi

DEST="$ROOT/projects/$NAME"
if [[ -e "$DEST" ]]; then
  echo "Project already exists: $DEST" >&2
  exit 1
fi

cp -r "$ROOT/projects/PROJECT_TEMPLATE" "$DEST"
TODAY="$(date +%Y-%m-%d)"
for f in "$DEST/GATES.md" "$DEST/README.md" "$DEST/DECISIONS.md" "$DEST/00_requirements/INTERFACES.md"; do
  sed -i -e "s/{{PROJECT_NAME}}/$NAME/g" -e "s/{{CREATED_DATE}}/$TODAY/g" "$f"
done
# 2026-12-29: workflow.json must name its own folder (project_config.validate)
sed -i -e "s/\"project\": \"PROJECT_TEMPLATE\"/\"project\": \"$NAME\"/" \
       -e "s/\"title\": \"（新專案的簡短名稱）\"/\"title\": \"$NAME\"/" "$DEST/workflow.json"
grep -q "\"project\": \"$NAME\"" "$DEST/workflow.json" || { echo "workflow.json not updated: $DEST/workflow.json" >&2; exit 1; }

echo "Created $DEST"
echo "Next (owner / Kiro): refresh agent write sandbox, then restart gateways:"
echo "  ~/.hermes/hermes-agent/venv/bin/python $ROOT/tools/scripts/gen_agents.py roots"
