"""Rebuild the summaries of the three guard self-test requests.

The first run of the tagging script truncated them (the split on "：" left
nothing behind). Rebuild from the baton prompt, which is the source of
truth, and mark them as self-tests.
"""
import json
from pathlib import Path

QDIR = Path("/home/alex_chiang/ai-electronics-ms7a37/logs/queue/requests")
PREFIX = "防護自我測試（不是待做的工作）："

for rid in ("ms7a37-guardtest-1", "ms7a37-guardtest-2", "ms7a37-guardtest-3"):
    p = QDIR / f"{rid}.json"
    raw = json.loads(p.read_text(encoding="utf-8"))
    body = ""
    for b in raw.get("batons", []) or []:
        pr = (b.get("prompt") or "").strip()
        if pr:
            body = pr
            break
    if not body:
        # stage-style request: use the stage prompt
        for s in raw.get("stages", []) or []:
            pr = (s.get("work_prompt") or s.get("assign_prompt") or "").strip()
            if pr:
                body = pr
                break
    if not body:
        body = raw.get("summary") or rid
    raw["summary"] = PREFIX + body
    raw["selftest"] = True
    p.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(rid, "->", raw["summary"][:100])
