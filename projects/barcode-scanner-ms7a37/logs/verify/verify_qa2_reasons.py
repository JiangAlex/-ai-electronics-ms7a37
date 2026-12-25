"""Independently verify the two G3 QA round-2 reasons (2026-12-25 15:28).

QA reason 1: the integrated report's place_check narrative does not match
the raw tool output (report says ok / no --exempt, tool output says
result=VIOLATIONS, keepout=1, --exempt J3 was used).

QA reason 2: the report hides a copper-pour intrusion into the antenna
keepout - Inner2 (SYS_3V3) has ~16.06 mm2 inside ANT_KEEPOUT
(X 29.88-33.88 / Y 48.13-54.88), while DRC reported 0 errors.

Read the real files and decide whether each reason holds.
"""
import json
from pathlib import Path

D = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/03_pcb/drafts")

print("=" * 72)
print("REASON 1: place_check raw output vs report narrative")
print("=" * 72)
pc = D / "pcb_place_check_v0.1_20261225.json"
d = json.loads(pc.read_text())
print("top keys:", list(d.keys()))
for k, v in d.items():
    if not isinstance(v, (dict, list)):
        print(f"  {k} = {v!r}")

# dig out the real result / keepout / exempt flags
def find(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, (dict, list)):
                find(v, f"{path}/{k}")
            elif k in ("result", "keepout", "objects_in_keepout", "exempt",
                       "violations", "ok", "status"):
                print(f"  {path}/{k} = {v!r}")
    elif isinstance(o, list):
        for i, v in enumerate(o[:6]):
            find(v, f"{path}[{i}]")
find(d)

raw = d.get("raw_stdout")
if isinstance(raw, dict):
    print("\n  raw_stdout (object) selected fields:")
    for k in ("result", "keepout", "objects_in_keepout", "ok"):
        if k in raw:
            print(f"    raw_stdout.{k} = {raw[k]!r}")
    if isinstance(raw.get("violations"), list):
        print(f"    raw_stdout.violations ({len(raw['violations'])}):")
        for v in raw["violations"][:6]:
            print(f"      {str(v)[:220]}")
    if isinstance(raw.get("keepout"), dict):
        print(f"    raw_stdout.keepout = {json.dumps(raw['keepout'], ensure_ascii=False)[:400]}")
elif isinstance(raw, str):
    print("\n  raw_stdout is a STRING:", raw[:200])

print("\n  --- report narrative (pcb_v0.1_20261224.md)")
rep = (D / "pcb_v0.1_20261224.md").read_text().splitlines()
for rng in ((123, 148), (395, 400)):
    print(f"  lines {rng[0]}-{rng[1]}:")
    for i in range(rng[0], min(rng[1], len(rep)) + 1):
        print(f"   {i:>4}| {rep[i-1][:190]}")

print()
print("=" * 72)
print("REASON 2: copper pour intrusion into ANT_KEEPOUT")
print("=" * 72)
drc = D / "pcb_drc_v0.1_20261225.json"
d2 = json.loads(drc.read_text())
print("top keys:", list(d2.keys()))
raw2 = d2.get("raw_stdout")
if isinstance(raw2, dict):
    for k in ("ok", "violations", "error_count", "drc_errors"):
        if k in raw2:
            print(f"  raw_stdout.{k} = {str(raw2[k])[:300]}")
    # search for keepout / pour info anywhere
    def find2(o, path=""):
        if isinstance(o, dict):
            for k, v in o.items():
                if isinstance(v, (dict, list)):
                    find2(v, f"{path}/{k}")
                elif any(t in k.lower() for t in ("keepout", "pour", "copper", "area", "mm2", "violat")):
                    print(f"  {path}/{k} = {str(v)[:200]}")
        elif isinstance(o, list):
            for i, v in enumerate(o[:40]):
                find2(v, f"{path}[{i}]")
    find2(raw2, "raw_stdout")
else:
    print("  raw_stdout type:", type(raw2).__name__)

print("\n  --- report lines 205-212 and 274-282")
for rng in ((205, 212), (274, 282)):
    for i in range(rng[0], min(rng[1], len(rep)) + 1):
        print(f"   {i:>4}| {rep[i-1][:190]}")
