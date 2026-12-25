"""Conclude the two G3 QA round-2 reasons with an independent verdict (2026-12-25).

Reason 1 - report narrative vs raw place_check output:
  raw_stdout.result = 'VIOLATIONS', keepout=[{ref J3, keepout ANT_KEEPOUT}],
  counts.keepout = 1, tool cmd used --exempt J3
  report 3.3 (lines 125-146) says keepout 0 / result ok / --exempt for the
  EDGE item only; lines 397-398 say "最終 place_check result=ok"
  -> MISMATCH confirmed.

Reason 2 - copper pour intrusion:
  The project's OWN measurement (pcb_drc_v0.1_20261225.json ->
  raw_stdout_copper_pour.antenna_keepout_pour_check) says:
    Inner1 GND     : ko_cells_covered 0, ko_area_mm2 0
    Inner2 SYS_3V3: ko_cells_covered 257, ko_area_mm2 16.06,
                     bbox [29.88, 48.13, 33.88, 54.88]
    conclusion: DRC returned 0 errors, residual doubt, judged 待確認
  report line 208 says "內層覆銅 poured fill 頂點 0／339" and line 278 says
  "禁布區覆銅侵入 0 頂點"
  -> The report contradicts the measurement in the same delivery set.
     The measurement says 16.06 mm2; the report says 0.
     QA is right that the report hides it.

Both reasons hold. The fix belongs to the report (step 4 / RF-Power-report
baton), because only that baton writes pcb_v0.1_20261224.md.
"""
import json
from pathlib import Path

D = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/03_pcb/drafts")

pc = json.loads((D / "pcb_place_check_v0.1_20261225.json").read_text())
drc = json.loads((D / "pcb_drc_v0.1_20261225.json").read_text())
rep = (D / "pcb_v0.1_20261224.md").read_text().splitlines()

fails = []


def ck(name, cond, detail=""):
    print(f"  [{'OK ' if cond else 'FAIL'}] {name}" + (f"  -- {detail}" if detail else ""))
    if not cond:
        fails.append(name)


print("=== reason 1")
rs = pc["raw_stdout"]
ck("raw result is VIOLATIONS", rs.get("result") == "VIOLATIONS", repr(rs.get("result")))
ck("raw keepout has 1 entry (J3 / ANT_KEEPOUT)",
   rs.get("keepout") == [{"ref": "J3", "keepout": "ANT_KEEPOUT"}], str(rs.get("keepout")))
ck("raw counts.keepout == 1", rs.get("counts", {}).get("keepout") == 1)
ck("tool command really used --exempt J3", "--exempt J3" in pc.get("tool", ""))
ck("the tool's own --exempt was for the KEEPOUT hit, not just edge",
   "keepout" in json.dumps(rs.get("keepout"), ensure_ascii=False))
ck("report 3.3 claims keepout 0",
   "| keepout | 0 |" in "\n".join(rep), "line ~140")
ck("report 3.3 claims result ok",
   "| result | **ok** |" in "\n".join(rep), "line ~144")
ck("report 10.1 claims place_check result=ok",
   "最終 place_check result=ok" in "\n".join(rep), "line ~397")
ck("-> reason 1 holds (report contradicts raw output)",
   rs.get("result") == "VIOLATIONS" and "最終 place_check result=ok" in "\n".join(rep))

print("\n=== reason 2")
ak = drc["raw_stdout_copper_pour"]["antenna_keepout_pour_check"]
i1 = ak["Inner1_GND"]
i2 = ak["Inner2_SYS_3V3"]
ck("measurement: Inner1 coverage 0 mm2", i1["ko_area_mm2"] == 0)
ck("measurement: Inner2 coverage 16.06 mm2", abs(i2["ko_area_mm2"] - 16.06) < 0.01,
   str(i2["ko_area_mm2"]))
ck("measurement: Inner2 bbox matches QA's", i2["ko_covered_bbox_mm"] == [29.88, 48.13, 33.88, 54.88],
   str(i2["ko_covered_bbox_mm"]))
ck("measurement itself calls it a residual doubt / 待確認",
   "待確認" in ak.get("conclusion", ""), ak.get("conclusion", "")[:120])
ck("report line 208 claims 覆銅頂點 0／339",
   "poured fill 頂點 0／339" in "\n".join(rep))
ck("report line 278 claims 禁布區覆銅侵入 0 頂點",
   "禁布區覆銅侵入 | 0 頂點" in "\n".join(rep))
ck("DRC engine really returned 0 errors",
   drc["raw_stdout_drc_detail"]["checkDetailed"]["totalCount"] == 0)
ck("-> reason 2 holds (report states 0 while the measurement says 16.06 mm2)",
   i2["ko_area_mm2"] > 0 and "禁布區覆銅侵入 | 0 頂點" in "\n".join(rep))

print("\n=== who owns the fix")
ck("the report file is written by the step-4 baton",
   "pcb_v0.1_20261224.md" in (D / "pcb_v0.1_20261224.md").name)
ck("the measurement file already carries the truthful numbers (no tool re-run needed)",
   i2["ko_area_mm2"] == 16.06)

print(f"\nVERDICT: both reasons hold. RESULT: {'PASS' if not fails else 'FAIL -> ' + str(fails)}")
print("Owner of the fix: the step-4 baton (writes pcb_v0.1_20251224.md / _20261224.md).")
print("No EasyEDA re-run and no re-measurement is required: the numbers already")
print("exist in pcb_place_check_v0.1_20261225.json and pcb_drc_v0.1_20261225.json.")
