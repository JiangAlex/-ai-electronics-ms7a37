"""Mark the G1 queue state as stopped.

2026-12-21: the PM started G1 without the owner asking and stopped it
a minute later. The state file still said "running", so the page showed
a queue as executing when nothing was running. This sets the status to
"stopped" and records why, without touching GATES.md or any deliverable.
"""
import json
import time
from pathlib import Path

STATE = Path("/home/alex_chiang/ai-electronics-ms7a37/logs/queue/"
             "gate-barcode-scanner-ms7a37-g1.state.json")

d = json.loads(STATE.read_text(encoding="utf-8"))
if d.get("status") == "stopped":
    print("already stopped")
    raise SystemExit(0)

d["status"] = "stopped"
d["stopped_at"] = time.time()
d["stop_reason"] = ("PM 未經老闆指示誤啟動 G1，已停止；rd 的空骨架檔已清除。"
                     "無實質產出，GATES.md 與 DECISIONS.md 未被修改。")
d.pop("pid", None)

for b in d.get("batons", []):
    if b.get("status") == "running":
        b["status"] = "stopped"
        b["ended"] = time.time()
        b["rc"] = None
        b["note"] = "PM 誤啟動後中止；本棒未產生實質產出。"

STATE.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print("status:", d["status"])
print("batons:", [(b["id"], b["status"]) for b in d.get("batons", [])])
