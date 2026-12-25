"""Two-way calibration of the G3 content check + the new _JSON_RULE (2026-12-25).

The G3 step-4 content check rejected pcb_parity_final because raw_stdout
was a JSON *string* instead of a nested object. Two things must hold:

  1. the checker's behaviour is correct (good file passes, bad file is
     rejected) - this must NOT be a tautology, so both directions run
  2. the new _JSON_RULE actually states the shape, i.e. the prompt a
     dispatched agent reads now says "nested object, not a string" with
     a concrete wrong example

The calibration uses temp files, never the real project tree.
"""
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
MOD = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "queue_core.py"

spec = importlib.util.spec_from_file_location("qc", MOD)
qc = importlib.util.module_from_spec(spec)
sys.modules["qc"] = qc
spec.loader.exec_module(qc)

INNER = {
    "ok": True,
    "parity": "ok",
    "refs_only_in_netlist": [],
    "refs_only_in_pcb": [],
    "net_problems": [],
    "pcb_nets_not_in_netlist": [],
    "counts": {"parts_pcb": 45, "parts_netlist": 45,
               "nets_netlist": 37, "nets_pcb": 37, "nets_ok": 37},
}

GOOD = {"op": "pcb_setup_parity_final", "tool": "pcb_setup.py ... parity ...",
        "timestamp": "2026-12-25T15:04:22+08:00",
        "raw_stdout": INNER, "notes": ["ok"]}

BAD = dict(GOOD)
BAD["raw_stdout"] = json.dumps(INNER, ensure_ascii=False)  # <- the string form


def check(doc):
    """The same assertion the runner's json_eq / json_empty check does."""
    miss = []
    for dotted, want in qc._PARITY_EQ.items():
        cur = doc
        for part in dotted.split("."):
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                cur = None
                break
        if cur != want:
            miss.append(f"{dotted} (want {want!r}, got {cur!r})")
    for dotted in qc._PARITY_EMPTY:
        cur = doc
        for part in dotted.split("."):
            if isinstance(cur, dict) and part in cur:
                cur = cur[part]
            else:
                cur = None
                break
        if cur:
            miss.append(f"{dotted} must be empty, got {cur!r}")
    return miss


fails = []


def ck(name, cond, detail=""):
    print(f"  [{'OK ' if cond else 'FAIL'}] {name}" + (f"  -- {detail}" if detail else ""))
    if not cond:
        fails.append(name)


print("=== content check, both directions")
good_miss = check(GOOD)
bad_miss = check(BAD)
print(f"  GOOD (nested object) problems: {good_miss or 'none'}")
print(f"  BAD  (string)        problems: {len(bad_miss)} -> {bad_miss[:3]}")
ck("good file passes the check", not good_miss)
ck("bad file is rejected by the check", len(bad_miss) == len(qc._PARITY_EQ),
   f"{len(bad_miss)} fields unreadable")

print("\n=== the real step-4 file (rewritten by G3-work-17 at 15:2x)")
real = (ROOT / "projects" / "barcode-scanner-ms7a37" / "03_pcb" / "drafts"
        / "pcb_parity_final_v0.1_20261225.json")
if real.exists():
    d = json.loads(real.read_text())
    rs = d.get("raw_stdout")
    ck("real step-4 file now has raw_stdout as an OBJECT", isinstance(rs, dict),
       type(rs).__name__)
    ck("the real file now passes the same check", not check(d),
       str(check(d))[:200])
    ck("the object's inner values are the expected ones",
       isinstance(rs, dict) and rs.get("ok") is True and rs.get("parity") == "ok",
       str(rs)[:120])
    step1 = (ROOT / "projects" / "barcode-scanner-ms7a37" / "03_pcb" / "drafts"
             / "pcb_parity_v0.1_20261224.json")
    if step1.exists():
        d1 = json.loads(step1.read_text())
        ck("step-1 file (which passed) has raw_stdout as an object",
           isinstance(d1.get("raw_stdout"), dict))
        ck("step-1 file passes the same check", not check(d1))

print("\n=== the new _JSON_RULE states the shape")
rule = qc._JSON_RULE
ck("rule says raw_stdout must be a nested object", "巢狀 JSON 物件" in rule)
ck("rule says NOT a string", "不是字串" in rule)
ck("rule gives a correct example", '"raw_stdout": {"ok": true' in rule)
ck("rule gives a wrong example", "整段用引號包成字串" in rule)
ck("rule says to expand the tool output into an object",
   "展開成物件" in rule)

print("\n=== every G3 step prompt carries the new rule")
req = qc.build_gate_request("barcode-scanner-ms7a37", "G3")
steps = req["stages"][0].get("work_steps") or []
for i, sp in enumerate(steps, 1):
    p = sp.get("prompt", "")
    ck(f"step{i} prompt carries the nested-object rule", "巢狀 JSON 物件" in p)
ck("QA baton prompt carries it too", "巢狀 JSON 物件" in req["stages"][0].get("work_prompt", ""))

print(f"\nRESULT: {'PASS' if not fails else 'FAIL -> ' + ', '.join(fails)}")
sys.exit(1 if fails else 0)
