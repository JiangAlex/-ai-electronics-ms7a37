"""G3 readiness check before the owner presses the start button.

Answers: is the request that WILL be built correct (it is rebuilt from
queue_core at press time), what is the current stage phase, and what does
GATES.md still ask.
"""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
MOD = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "queue_core.py"
PROJECT = "barcode-scanner-ms7a37"
GATE = "G3"

spec = importlib.util.spec_from_file_location("qc", MOD)
qc = importlib.util.module_from_spec(spec)
sys.modules["qc"] = qc
spec.loader.exec_module(qc)

print("=== the request that will be built when the owner presses")
try:
    req = qc.build_gate_request(PROJECT, GATE)
    print("name    :", req.get("name"))
    for st in req.get("stages", []):
        print(f"stage {st.get('gate')}  owner={st.get('owner_profile')}  "
              f"steps={len(st.get('work_steps') or [])}")
        for s in (st.get("work_steps") or []):
            print(f"   - {s['key']:<18} produces={[Path(p).name for p in s.get('produces') or []]}")
        pr = st.get("work_prompt", "")
        print(f"   QA baton prompt: {len(pr)} chars")
    print("request file exists:",
          (qc.REQUESTS_DIR / f"{req.get('name')}.json").exists())
except Exception as e:
    print("build_gate_request FAILED:", type(e).__name__, e)

print("\n=== current stage phase")
sf = qc.state_path(qc.gate_request_name(PROJECT, GATE))
if sf.exists():
    st = json.loads(sf.read_text(encoding="utf-8"))
    stage = st.get("stage") or {}
    print("status :", st.get("status"))
    print("phase  :", stage.get("phase"))
    print("attempt:", stage.get("attempt"))
    print("note   :", str(stage.get("note"))[:300])
    print("last QA result:",
          [(r.get("by"), r.get("result")) for r in (stage.get("reviews") or [])][-1:])
else:
    print("no state file")

print("\n=== GATES.md rows for G3")
gates = ROOT / "projects" / PROJECT / "GATES.md"
if gates.exists():
    for i, line in enumerate(gates.read_text(encoding="utf-8").splitlines(), 1):
        if "G3" in line:
            print(f"  L{i}: {line[:400]}")
else:
    print("no GATES.md")
