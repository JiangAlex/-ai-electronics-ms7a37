"""Read the G3 QA round-2 report (2026-12-25 15:28) (2026-12-25).

qa2 = queue_gate-barcode-scanner-ms7a37-g3_G3_qa2_1798183448.json
Print the verdict, the reasons, and the questions QA left for the PM.
"""
import json
from pathlib import Path

P = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37"
         "/logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g3_G3_qa2_1798183448.json")

d = json.loads(P.read_text())
print(f"=== {P.name}")
print("top keys:", list(d.keys()))
for k in ("result", "verdict", "status", "gate", "qa_ok", "summary"):
    if k in d:
        print(f"  {k} = {d[k]!r}")

for key in ("reasons", "issues", "findings", "problems", "checks", "items"):
    v = d.get(key)
    if isinstance(v, list) and v:
        print(f"\n=== {key} ({len(v)})")
        for i, it in enumerate(v, 1):
            if isinstance(it, dict):
                head = it.get("id") or it.get("check") or it.get("name") or ""
                st = it.get("status") or it.get("ok") or it.get("result") or ""
                txt = (it.get("detail") or it.get("text") or it.get("reason") or "")
                print(f"  {i}. {head} [{st}] {str(txt)[:400]}")
            else:
                print(f"  {i}. {str(it)[:400]}")
        break

for key in ("questions", "asks", "owner_questions", "pm_questions"):
    v = d.get(key)
    if isinstance(v, list) and v:
        print(f"\n=== {key} ({len(v)})")
        for i, q in enumerate(v, 1):
            print(f"  {i}. {str(q)[:400]}")

# any nested dict that carries a result/verdict
print("\n=== scan for verdict-like fields")
def walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("result", "verdict", "passed", "qa_ok") and not isinstance(v, (dict, list)):
                print(f"  {path}/{k} = {v!r}")
            walk(v, f"{path}/{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, f"{path}[{i}]")
walk(d)
