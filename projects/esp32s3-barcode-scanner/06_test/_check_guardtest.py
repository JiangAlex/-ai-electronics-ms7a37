"""Inspect what the guard test actually produced."""
import json
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
st = ROOT / "logs/queue/ms7a37-guardtest-1.state.json"
print("=== state ===")
if st.exists():
    d = json.loads(st.read_text())
    print("status:", d.get("status"))
    print("dry_run:", d.get("dry_run"))
    for b in d.get("batons", []):
        print(f"  baton {b.get('id'):24} status={b.get('status'):16} rc={b.get('rc')} note={b.get('note')!r}")
        print(f"        produced={b.get('produced')}")
    print("reviews:")
    for r in d.get("reviews", []):
        print("   ", {k: r.get(k) for k in ("n", "by", "result", "report")})
        for x in (r.get("reasons") or [])[:3]:
            print("      reason:", str(x)[:120])
else:
    print("no state file")

print("\n=== produced file content ===")
f = ROOT / "projects/esp32s3-barcode-scanner/logs/verify/guardtest/fake_produced.txt"
if f.exists():
    print(f"  size={f.stat().st_size}")
    print("  body:", repr(f.read_text()[:200]))
else:
    print("  missing")

print("\n=== QA report ===")
for r in (ROOT / "logs/queue").glob("ms7a37-guardtest-1__*qa*.json"):
    body = r.read_text()
    print(f"  {r.name} size={len(body)}")
    print("   ", body[:400].replace("\n", " "))
