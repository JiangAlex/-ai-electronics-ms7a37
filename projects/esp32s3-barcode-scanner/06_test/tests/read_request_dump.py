"""Read the dumped failing API request and describe it.

Hermes dumps the request that failed. This prints its shape - the
message roles, the tool list, the sizes - without printing the api key
or the whole prompt.

Usage: python3 read_request_dump.py [path]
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
    print("dump:", path.name)
    data = json.loads(path.read_text(encoding="utf-8"))
    print("top-level keys:", sorted(data.keys()))
    print()
    for key, value in data.items():
        if key in ("api_key", "authorization", "headers"):
            print(f"{key}: <redacted>")
            continue
        if isinstance(value, str):
            print(f"{key}: {value[:200]}")
        else:
            print(f"{key}: {type(value).__name__} len={len(value) if hasattr(value,'__len__') else '-'}")
    body = data.get("api_kwargs") or data.get("body") or data.get("request")
    if isinstance(body, dict):
        print()
        print("--- body ---")
        msgs = body.get("messages") or []
        print(f"messages: {len(msgs)}")
        for i, m in enumerate(msgs):
            content = m.get("content")
            if isinstance(content, str):
                desc = f"str len={len(content)}"
            elif isinstance(content, list):
                kinds = [c.get("type") for c in content if isinstance(c, dict)]
                desc = f"list {kinds}"
            else:
                desc = type(content).__name__
            print(f"  [{i}] role={m.get('role')} content={desc}")
        tools = body.get("tools") or []
        print(f"tools: {len(tools)}")
        for t in tools[:40]:
            print(f"  - {t.get('name')}  type={t.get('type')}")
        for k in ("model", "max_tokens", "stream", "thinking"):
            if k in body:
                print(f"{k}: {body[k]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
