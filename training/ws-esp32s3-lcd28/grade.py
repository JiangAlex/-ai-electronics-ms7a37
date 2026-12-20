#!/usr/bin/env python3
"""Grade a student's netlist against the Waveshare answer key.

  grade.py <check.out.json> <designator> [<designator> ...]

Nets are compared by connectivity, not by name: two pins must share a net in the
student's drawing exactly when they share a net in the answer key (net names may
differ, e.g. VCC vs VBUS). Net names that differ are reported as notes.
"""
import json, sys, collections
from pathlib import Path
KEY = json.loads((Path(__file__).parent / "reference" / "answer_key.json").read_text())
out = json.loads(Path(sys.argv[1]).read_text())
val = out.get("value", out)
raw = val["pinNets"]
refs = sys.argv[2:]
if refs == ["ALL"]:  # every graded component on the page so far
    refs = sorted({k.rsplit("-", 1)[0] for k in raw} & set(KEY["components"]))
# EasyEDA pin numbers -> Waveshare pin numbers where the symbols differ (reference/pin_map.json,
# made by teacher_demo/gen_lessons.py). null = pad not in the official netlist (not graded).
MAP_FILE = Path(__file__).parent / "reference" / "pin_map.json"
PIN_MAP = json.loads(MAP_FILE.read_text()) if MAP_FILE.exists() else {}
student, map_errors = {}, []
for k, net in raw.items():
    ref, pin = k.split("-", 1) if "-" in k else (k, "")
    m = PIN_MAP.get(ref, {})
    ans = m[pin] if pin in m else pin
    if ans is None:
        continue
    key = f"{ref}-{ans}"
    if key in student and student[key] != net:
        map_errors.append(f"{key}：EasyEDA 上對應的幾支腳接到不同網路 {sorted({student[key], net})}")
    student.setdefault(key, net)
want_pins = [p for r in refs for p in KEY["components"][r]]
key = {p: KEY["pin_to_net"][p] for p in want_pins}
nc = {p for p in want_pins if key[p].startswith("Net") and len(KEY["nets"][key[p]]) == 1}
errors, notes = list(map_errors), []
missing = [p for p in want_pins if p not in student and p not in nc]
if missing: errors.append(f"缺少接腳（元件沒放或位號錯）：{missing}")
for p in sorted(nc):
    s = student.get(p)
    if s and any(q != p and student.get(q) == s for q in student): errors.append(f"{p} 應該空接（NC），卻接到 {s}")
# connectivity: group pins of these refs by key net and by student net
kg = collections.defaultdict(set); sg = collections.defaultdict(set)
for p in want_pins:
    if p in nc or p not in student: continue
    if not student[p]:
        errors.append(f"{p} 沒有接線（標準答案：{key[p]}）"); continue
    kg[key[p]].add(p); sg[student[p]].add(p)
for knet, pins in kg.items():
    snets = {student[p] for p in pins}
    if len(snets) > 1: errors.append(f"網路 {knet} 被拆成 {sorted(snets)}：{sorted(pins)}")
for snet, pins in sg.items():
    knets = {key[p] for p in pins}
    if len(knets) > 1: errors.append(f"短路：{snet} 把不同網路接在一起 {sorted(knets)}：{sorted(pins)}")
    elif snet != next(iter(knets)): notes.append(f"網路名稱 {snet} ≠ 標準答案 {next(iter(knets))}")
erc = val.get("ercList")
print(json.dumps({"refs": refs, "pins_checked": len(want_pins), "nc_pins": sorted(nc),
                  "errors": errors, "notes": sorted(set(notes)), "pass": not errors,
                  "erc_pass": val.get("ercPass"),
                  "erc_items": len(erc) if isinstance(erc, list) else erc}, ensure_ascii=False, indent=1))
