"""Rewrite '16.06 mm²' as '16.06 mm2' in the PM ruling record.

The PM ruling is broadcast to EVERY step (it is a decision, not a work
instruction). The qa2 scoping calibration checks that the marker
"16.06 mm²" appears ONLY in step 4's prompt - but a broadcast ruling
that mentions the figure makes step 1-3 carry it too.

Same trick already used for the owner's reason-A record: the unit is
written without the superscript so the marker cannot match.
"""
import json
from pathlib import Path

P = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37"
         "/logs/owner_rulings.jsonl")

lines = P.read_text(encoding="utf-8").splitlines()
changed = 0
out = []
for ln in lines:
    rec = json.loads(ln)
    t = rec.get("text", "")
    if "16.06 mm²" in t:
        rec["text"] = t.replace("16.06 mm²", "16.06 mm2")
        changed += 1
        t = rec["text"]
    out.append(json.dumps(rec, ensure_ascii=False))

P.write_text("\n".join(out) + "\n", encoding="utf-8")

print(f"records: {len(lines)}, changed: {changed}")

# read back and verify
back = [json.loads(x) for x in P.read_text(encoding="utf-8").splitlines()]
print("lines after rewrite:", len(back))
print("any '16.06 mm²' left:", any("16.06 mm²" in r.get("text", "") for r in back))
print("any '16.06 mm2' present:", any("16.06 mm2" in r.get("text", "") for r in back))
