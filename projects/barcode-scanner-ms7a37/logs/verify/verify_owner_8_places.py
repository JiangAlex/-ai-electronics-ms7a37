"""Verify the owner's 8 must-fix places in the G3 step-4 report (2026-12-25).

The owner listed 8 places where the final report says "no copper in the
antenna keep-out" while the project's own measurement file says Inner2
covers 16.06 mm2. This checks every one of the 8 places against the
current file on disk, plus the numbers the owner cites.
"""
import json
import re
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROJ = ROOT / "projects" / "barcode-scanner-ms7a37"
RPT = PROJ / "03_pcb" / "drafts" / "pcb_v0.1_20261224.md"
DRC = PROJ / "03_pcb" / "drafts" / "pcb_drc_v0.1_20261225.json"
RF = PROJ / "03_pcb" / "drafts" / "pcb_rf_power_v0.1_20261225.json"
PLACE = PROJ / "03_pcb" / "drafts" / "pcb_place_check_v0.1_20261225.json"

fails = []


def ck(name, cond, detail=""):
    print(f"  [{'OK ' if cond else 'FAIL'}] {name}" + (f"  -- {detail}" if detail else ""))
    if not cond:
        fails.append(name)


lines = RPT.read_text(encoding="utf-8").splitlines()


def ctx(n, span=0):
    lo = max(0, n - 1 - span)
    hi = min(len(lines), n + span)
    return "\n".join(f"{i+1:4d}| {lines[i]}" for i in range(lo, hi))


print("=== the 8 places the owner named (line numbers are from the 15:23 version)")
targets = [
    (180, "§4.3", ["頂點", "339"]),
    (208, "§5.1", ["頂點", "339"]),
    (212, "§5.2", ["無覆銅", "規則"]),
    (278, "§6.4", ["頂點", "0"]),
    (336, "§7 U-20", ["禁布區規則"]),
    (346, "§8 D-018", ["符合", "規則"]),
]
for n, tag, needles in targets:
    got = lines[n - 1] if n <= len(lines) else ""
    hit = [x for x in needles if x in got]
    ck(f"{tag} line {n} still has the wrong statement", bool(hit),
       repr(got.strip()[:110]))

print("\n=== §4.4 has no keep-out grid measurement yet")
sec44 = []
for i, l in enumerate(lines):
    if l.startswith("### 4.4") or l.startswith("## 4.4"):
        for j in range(i, min(i + 40, len(lines))):
            if j > i and lines[j].startswith("## "):
                break
            sec44.append(lines[j])
        break
ck("§4.4 section found", bool(sec44))
body44 = "\n".join(sec44)
ck("§4.4 has no 16.06 figure", "16.06" not in body44)
ck("§4.4 mentions no keep-out grid measurement",
   "禁布區" not in body44 and "keepout" not in body44.lower(),
   "the section is only about trace spacing")
ck("§4.4 is about trace spacing only",
   "線段最短距離" in body44 or "線寬" in body44)

print("\n=== pcb_rf_power JSON line 140")
rf_lines = RF.read_text(encoding="utf-8").splitlines()
print(ctx140 := "\n".join(f"{i+1:4d}| {rf_lines[i]}" for i in range(135, min(146, len(rf_lines)))))
ck("pcb_rf_power still says the four rules all take effect",
   any("四項規則皆生效" in l for l in rf_lines))

print("\n=== the numbers the owner cites")
d = json.loads(DRC.read_text())
cp = d["raw_stdout_copper_pour"]["antenna_keepout_pour_check"]
print(json.dumps(cp, ensure_ascii=False, indent=2)[:1400])
txt = json.dumps(cp, ensure_ascii=False)
ck("DRC file really carries 16.06 mm2", "16.06" in txt)
ck("DRC file really carries the bbox 29.88-33.88 / 48.13-54.88",
   "29.88" in txt and "33.88" in txt and "48.13" in txt and "54.88" in txt)
ck("DRC file really says 257 grids", "257" in txt)

print("\n=== the report must not carry 16.06 yet (so the fix is real)")
ck("report does NOT mention 16.06 yet", "16.06" not in RPT.read_text(encoding="utf-8"))

print("\n=== place_check raw output the owner cites")
p = json.loads(PLACE.read_text())
main = p.get("raw_stdout", {})
print("main result:", main.get("result"), "keepout:", main.get("keepout"))
ck("main run result is VIOLATIONS", main.get("result") == "VIOLATIONS", str(main.get("result")))
# keepout is a LIST of {ref, keepout} pairs here, and counts.keepout is
# the number - accept either shape, but it must be 1 (J3 vs ANT_KEEPOUT)
klist = main.get("keepout")
knum = (main.get("counts") or {}).get("keepout")
if isinstance(klist, list):
    ck("main run keepout lists exactly 1 entry (J3)",
       len(klist) == 1 and klist[0].get("ref") == "J3"
       and klist[0].get("keepout") == "ANT_KEEPOUT", str(klist))
else:
    ck("main run keepout is 1", klist == 1, str(klist))
ck("counts.keepout is 1", knum == 1, str(knum))
runs = p.get("additional_runs") or (p.get("raw_stdout", {}) or {}).get("additional_runs") or []
# the control run is the one whose purpose says it does NOT use --exempt.
# (its tool string may still mention --exempt, e.g. listing the exempt set)
def is_control(r):
    purpose = str(r.get("purpose", ""))
    return "不加 --exempt" in purpose or "不加--exempt" in purpose
noex = [r for r in runs if is_control(r)] or [
    r for r in runs if "不加" in str(r.get("purpose", ""))]
if noex:
    nr = noex[0]
    nrs = nr.get("raw_stdout") or {}
    print("no-exempt control run: result=", nrs.get("result"),
          "counts=", nrs.get("counts"))
    print("  edge detail:", json.dumps(nrs.get("edge"), ensure_ascii=False)[:300])
    ck("the no-exempt control run reports edge=1",
       nrs.get("counts", {}).get("edge") == 1,
       str(nrs.get("counts")))
    ck("the control run also reports keepout=1",
       nrs.get("counts", {}).get("keepout") == 1,
       str(nrs.get("counts")))
    ck("the control run's result is VIOLATIONS",
       nrs.get("result") == "VIOLATIONS", str(nrs.get("result")))
    m = nrs.get("edge")
    if isinstance(m, list) and m:
        e0 = m[0]
        # the margin key is "margins_mm(left,bottom,right,top)"
        marg = None
        for k, v in e0.items():
            if k.startswith("margins"):
                marg = v
                break
        ck("the control run's edge entry is J3 with left margin 0.30 mm",
           e0.get("ref") == "J3" and isinstance(marg, list)
           and abs((marg[0] or 0) - 0.30) < 1e-6
           and abs((marg[1] or 0) - 47.29) < 1e-6
           and abs((marg[2] or 0) - 33.90) < 1e-6
           and abs((marg[3] or 0) - 7.15) < 1e-6,
           json.dumps(e0, ensure_ascii=False)[:220])
else:
    ck("the no-exempt control run exists", False, "no additional run without --exempt")

print("\n=== the report's wrong place_check numbers")
r = RPT.read_text(encoding="utf-8")
for bad in ("8.15", "15.88", "0.17"):
    ck(f"report still contains {bad}", bad in r)
ck("report still says result=ok in place_check context",
   '"result": "ok"' in r or "place_check result=ok" in r)

print(f"\nRESULT: {'PASS' if not fails else 'FAIL -> ' + ', '.join(fails)}")
raise SystemExit(1 if fails else 0)
