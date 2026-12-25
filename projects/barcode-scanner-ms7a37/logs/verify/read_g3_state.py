"""Read the G3 gate state: batons, status, timestamps, QA reviews."""
import json
from pathlib import Path

P = Path("/home/alex_chiang/ai-electronics-ms7a37/logs/queue/"
         "gate-barcode-scanner-ms7a37-g3.state.json")
st = json.loads(P.read_text(encoding="utf-8"))

print("request:", st.get("request"))
print("status :", st.get("status"))
print("updated:", st.get("updated_at") or st.get("updated"))
stage = st.get("stage") or {}
print("\n-- stage keys:", list(stage.keys()))
for b in (stage.get("batons") or []):
    print(f"  {b.get('id'):<22} status={b.get('status'):<18} "
          f"started={b.get('started_at')} ended={b.get('ended_at')}")
    if b.get("note"):
        print(f"      note: {str(b['note'])[:200]}")
    if b.get("owner_needed"):
        print(f"      owner_needed: {str(b['owner_needed'])[:200]}")

print("\n-- reviews")
for r in (stage.get("reviews") or []):
    print(f"  by={r.get('by')} result={r.get('result')} at={r.get('at') or r.get('created_at')}")
    print(f"     report: {r.get('report')}")
    for x in (r.get("reasons") or []):
        print(f"     reason: {str(x)[:160]}")
