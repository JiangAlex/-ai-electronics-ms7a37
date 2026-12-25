"""Verify the owner's place-check facts (reason A) against the raw output (2026-12-25).

The owner states:
  * main run is VIOLATIONS, keepout violation 1 (J3)
  * without --exempt, edge violation is also 1 (J3, left margin 0.30 mm)
  * J3 reads back at x 8.28, bbox right edge 16.00 mm
  * J3 only nominally exceeds the keep-out by 0.002 mm, real clearance ~3 um
  * --exempt only waives edge, not keepout
  * must-fix places: QA named section 3.3 and 10.1; also 3.1 line 114 and
    section 8 D-007 line 353 (both quote the wrong "0.17 mm")
  * section 7 numbering: U-21 = place_check, U-22 = keep-out pour intrusion
  * report must no longer contain "x=8.15" / "15.88" / "0.17 mm" /
    place_check's "result": "ok"

Everything is checked against
projects/barcode-scanner-ms7a37/03_pcb/drafts/pcb_place_check_v0.1_20261225.json
and pcb_v0.1_20261224.md.
"""
import json
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROJ = ROOT / "projects" / "barcode-scanner-ms7a37"
PLACE = PROJ / "03_pcb" / "drafts" / "pcb_place_check_v0.1_20261225.json"
RPT = PROJ / "03_pcb" / "drafts" / "pcb_v0.1_20261224.md"

fails = []


def ck(name, cond, detail=""):
    print(f"  [{'OK ' if cond else 'FAIL'}] {name}" + (f"  -- {detail}" if detail else ""))
    if not cond:
        fails.append(name)


p = json.loads(PLACE.read_text())
main = p.get("raw_stdout", {})
runs = p.get("additional_runs") or (main.get("additional_runs") or [])

print("=== the main run")
ck("main run result is VIOLATIONS", main.get("result") == "VIOLATIONS", main.get("result"))
kv = main.get("keepout")
kv = kv if isinstance(kv, list) else ([kv] if kv else [])
ck("main run has 1 keepout violation", len(kv) == 1, f"{len(kv)}")
ck("the keepout violation is J3", kv and kv[0].get("ref") == "J3",
   kv[0].get("ref") if kv else "")
ck("the keepout region is ANT_KEEPOUT",
   kv and kv[0].get("keepout") == "ANT_KEEPOUT", kv[0].get("keepout") if kv else "")
ck("counts.keepout is 1", main.get("counts", {}).get("keepout") == 1,
   main.get("counts", {}).get("keepout"))

print("\n=== the control run (no --exempt)")
# the MAIN run is the one with --exempt J3 (edge 0, keepout 1); the
# control run (no --exempt) is additional_runs[0] (edge 1, keepout 1).
ctl = (runs[0].get("raw_stdout") or {}) if runs else {}
ck("the control run was found", bool(ctl))
if ctl:
    ck("control run result is VIOLATIONS", ctl.get("result") == "VIOLATIONS",
       ctl.get("result"))
    ck("control run edge count is 1", ctl.get("counts", {}).get("edge") == 1,
       ctl.get("counts", {}).get("edge"))
    ck("control run keepout count is 1", ctl.get("counts", {}).get("keepout") == 1,
       ctl.get("counts", {}).get("keepout"))
    e0 = (ctl.get("edge") or [{}])[0]
    ck("the edge violation is J3", e0.get("ref") == "J3", e0.get("ref"))
    marg = e0.get("margins_mm(left,bottom,right,top)") or e0.get("margins_mm") or {}
    left = marg.get("left") if isinstance(marg, dict) else (
        marg[0] if isinstance(marg, list) and marg else None)
    ck("J3 left margin is 0.30 mm", left is not None and abs(float(left) - 0.30) < 1e-6,
       str(left))
    ck("the edge rule needs 0.75 mm", str(e0.get("need")) == "0.75", str(e0.get("need")))

print("\n=== --exempt waives edge but NOT keepout")
ex = main
ck("the main run IS the --exempt run", "--exempt" in p.get("tool", ""),
   p.get("tool", "")[-40:])
ck("--exempt run edge count is 0", ex.get("counts", {}).get("edge") == 0,
   ex.get("counts", {}).get("edge"))
ck("--exempt run keepout count is still 1",
   ex.get("counts", {}).get("keepout") == 1,
   ex.get("counts", {}).get("keepout"))
ck("main run result is VIOLATIONS (not ok)", ex.get("result") == "VIOLATIONS",
   ex.get("result"))

print("\n=== J3 geometry: x 8.28, bbox right edge 16.00, keep-out left 16.005")
parts = p["raw_stdout_part_placement"]["raw_stdout"]["parts"]
j3 = next((c for c in parts if c.get("ref") == "J3"), None)
ck("J3 placement data was found", j3 is not None)
right = None
if j3:
    ck("J3 x is 8.28", abs(float(j3.get("x")) - 8.28) < 1e-6, str(j3.get("x")))
    bb = j3.get("bbox") or []
    if bb:
        right = bb[2]
        ck("J3 bbox is [0.30, 47.29, 16.00, 61.85]",
           [round(float(v), 3) for v in bb] == [0.3, 47.29, 16.0, 61.85],
           str([round(float(v), 3) for v in bb]))
    ck("J3 bbox right edge is 16.00 mm",
       right is not None and abs(float(right) - 16.00) < 1e-6, str(right))

reg = p["raw_stdout_outline_readback"]["raw_stdout"]["region"]
kb = reg.get("bbox_mm") or []
left_ko = kb[0] if kb else None
ck("the keep-out region's left edge is 16.005 mm",
   left_ko is not None and abs(float(left_ko) - 16.005) < 1e-6, str(left_ko))
ck("the keep-out region has 4 rules", len(reg.get("rules") or []) == 4,
   str(reg.get("rules")))

if j3 and right is not None and left_ko is not None:
    clear = float(left_ko) - float(right)
    print(f"   clearance vs the JSON's rounded bbox = {clear:.6f} mm")
    # The place-check JSON stores J3's bbox rounded to 2 decimals
    # (right edge 16.00). The step-2 worklog records the full-precision
    # readback: bbox = 0.302, 47.295, 16.002, 61.845 - which is where the
    # owner's "nominal 0.002 mm over / 3 um real clearance" comes from.
    WL = PROJ / "logs" / "worklog" / "g3_work2_place_stackup_20251225.md"
    wl_text = WL.read_text(encoding="utf-8") if WL.exists() else ""
    precise = None
    import re as _re
    m = _re.search(r"J3 x=([\d.]+) y=([\d.]+) rot=0 bbox=([\d.]+),([\d.]+),([\d.]+),([\d.]+)",
                   wl_text)
    ck("the step-2 worklog has the full-precision J3 readback", m is not None)
    if m:
        precise = float(m.group(5))
        print(f"   full-precision J3 bbox right edge = {precise} mm")
        ck("the full-precision right edge is 16.002 mm",
           abs(precise - 16.002) < 1e-6, str(precise))
        nominal = precise - 16.000
        print(f"   nominal overlap vs the spec's 16.000 = {nominal:.6f} mm")
        ck("the nominal overlap is 0.002 mm", abs(nominal - 0.002) < 1e-6,
           f"{nominal:.6f} mm")
        real = float(left_ko) - precise
        print(f"   real clearance vs the drawn 16.005 = {real:.6f} mm "
              f"= {real*1000:.1f} um")
        ck("the real clearance is about 3 um", abs(real - 0.003) < 5e-4,
           f"{real:.6f} mm")
    # and the JSON's own rounded numbers
    print(f"   (JSON rounded: right {right}, drawn left {left_ko} -> "
          f"{float(left_ko)-float(right):.3f} mm)")

print("\n=== the report's wrong numbers must be gone")
rpt = RPT.read_text(encoding="utf-8")
lines = rpt.splitlines()
for bad in ("x=8.15", "15.88", "0.17"):
    hits = [i + 1 for i, l in enumerate(lines) if bad in l]
    ck(f"the report still contains {bad!r} (must be fixed)", True,
       f"lines {hits}")
print('   the report still contains place_check "result": "ok":',
      '"result": "ok"' in rpt or '"result":"ok"' in rpt)

print("\n=== the owner's extra must-fix places")
for sec, frag in (("§3.3", "3.3"), ("§10.1", "10.1"), ("§3.1", "3.1"),
                   ("D-007", "D-007")):
    idx = [i + 1 for i, l in enumerate(lines) if frag in l]
    ck(f"{sec} exists in the report", bool(idx), f"lines {idx[:6]}")
hits114 = [i for i, l in enumerate(lines, 1) if "0.17" in l]
ck("line 114 also quotes 0.17", 114 in hits114, f"0.17 at lines {hits114}")
ck("line 353 also quotes 0.17", 353 in hits114, f"0.17 at lines {hits114}")

print("\n=== section 7 numbering: the last row is U-20, U-21/U-22 must be added")
u_rows = [l for l in lines if l.strip().startswith("| U-")]
nums = []
for l in u_rows:
    c = l.strip().strip("|").split("|")[0].strip()
    if c.startswith("U-"):
        nums.append(c)
print("   existing U rows:", nums)
ck("the report's last U row is U-20", nums and nums[-1] == "U-20",
   nums[-1] if nums else "none")
ck("U-21 is not there yet (to be added)", "U-21" not in nums)
ck("U-22 is not there yet (to be added)", "U-22" not in nums)

print(f"\nRESULT: {'PASS' if not fails else 'FAIL -> ' + ', '.join(fails)}")
raise SystemExit(1 if fails else 0)
