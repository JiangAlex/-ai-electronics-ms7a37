"""Print the request and error of the dumped failing call, safely.

The dump holds the exact request that failed. This prints the message
roles and content block types, the tool names, and the error - never the
api key.

Usage: python3 dump_request_detail.py [path]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

DUMPS = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm/sessions")


def main() -> int:
    if len(sys.argv) > 1:
        path = Path(sys.argv[1])
    else:
        dumps = sorted(DUMPS.glob("request_dump_*.json"),
                       key=lambda p: p.stat().st_mtime)
        if not dumps:
            print("no request dumps found")
            return 1
        path = dumps[-1]
    data = json.loads(path.read_text(encoding="utf-8"))
    print("=== error ===")
    err = data.get("error") or {}
    for k, v in err.items():
        print(f"  {k}: {str(v)[:400]}")

    req = data.get("request") or {}
    print()
    print("=== request keys ===")
    print(" ", sorted(req.keys()))
    body = req.get("body") or req.get("json") or req.get("data") or {}
    if isinstance(body, str):
        try:
            body = json.loads(body)
        except ValueError:
            print("  body is a non-json string, len =", len(body))
            body = {}
    print()
    print("=== body ===")
    if not body:
        print("  (empty)")
        return 0
    for k, v in body.items():
        if k == "messages":
            print(f"  messages: {len(v)}")
            for i, m in enumerate(v):
                content = m.get("content")
                if isinstance(content, str):
                    desc = f"str len={len(content)}"
                elif isinstance(content, list):
                    kinds = []
                    for c in content:
                        if isinstance(c, dict):
                            kinds.append(str(c.get("type")))
                    desc = f"list {kinds}"
                else:
                    desc = type(content).__name__
                print(f"    [{i}] role={m.get('role')} content={desc}")
        elif k == "tools":
            print(f"  tools: {len(v)}")
            for t in v:
                print(f"    - {t.get('name')}")
        elif k in ("system",):
            if isinstance(v, str):
                print(f"  system: str len={len(v)}")
            else:
                print(f"  system: {type(v).__name__} len={len(v) if hasattr(v,'__len__') else '-'}")
        elif k in ("api_key", "authorization"):
            print(f"  {k}: <redacted>")
        else:
            print(f"  {k}: {str(v)[:200]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
