#!/usr/bin/env python3
"""sch_check.py — read the schematic back from EasyEDA and run ERC, with a fixed script (Kiro 2026-12-24).

Why: in G2 (2026-12-24) the agent wrote its own JavaScript for the netlist read-back / ERC and sent it
through the EasyEDA MCP. In four batons the model printed that call as text instead of making it, and
the baton ended without output. This tool runs the fixed tools/easyeda/check.js (the same one the
training course uses), so the agent only passes data and gets a file with the raw result.

  python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_check.py --session <sessionId> \
      --page <pageUuid> --out <projects/<p>/02_schematic/drafts/xxx.json> [--netlist <design netlist json>]

Writes --out (JSON): time, session, page, the raw check.js result (pinNets, parts, ERC list) and,
with --netlist, the pin-by-pin comparison against the design netlist (only parts that are on the
schematic). Prints a short JSON summary.
Exit 0 = no shorted nets and (with --netlist) no mismatch; 2 = checked, problems found; 1 = could not check.
Guard rails: fixed JavaScript, data only; --out and --netlist must be under projects/<p>/02_schematic/drafts/.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sch_draw import SID_RE, fail, in_allowed, invoke, load_netlist, out, preflight  # noqa: E402

PAGE_RE = re.compile(r"^[0-9a-f]{8,40}$")


AUTO_NET = re.compile(r"^\$\w+$")   # EasyEDA's own name for a net without a label, e.g. $2N89

# 2026-12-24, owner ruling D-033: J5 is a 4-pin connector. Pins 3 and 4 exist on
# the physical symbol but are deliberately NOT declared in the design netlist -
# neither in "pins" nor in "nc". sch_check.py therefore reports them as
# "設計網表沒有這支腳" on every run. That is the intended state, not a difference,
# so they are whitelisted here. The drawing must NOT be changed because of this.
WHITELIST_UNDECLARED = {"J5-3", "J5-4"}


def compare(pin_nets: dict, design_pins: dict, design_nc: set) -> tuple[list[str], list[str]]:
    """(differences, notes) between the read-back and the design netlist, for the parts on the schematic.

    Connectivity is compared, not only names: a net EasyEDA named itself ($2N89) is fine when all of
    its pins are one design net and no other read-back net carries that design net. A labelled net
    with a different name is reported as a difference."""
    refs = {k.rsplit("-", 1)[0] for k in pin_nets}
    bad, notes = [], []
    groups: dict[str, list[str]] = {}
    for k, v in sorted(pin_nets.items()):
        want = design_pins.get(k)
        if want is None:
            if k in WHITELIST_UNDECLARED:
                # D-033: deliberately undeclared, not a difference.
                notes.append(f"{k}：依 D-033 不列於網表（讀回 {v or '空'}），不列為差異")
                continue
            if k in design_nc:
                if v:
                    bad.append(f"{k}：讀回接到 {v}，設計網表是不接（nc）")
            else:
                bad.append(f"{k}：設計網表沒有這支腳（讀回 {v or '空'}）")
            continue
        if not v:
            bad.append(f"{k}：讀回 空，設計網表是 {want}")
            continue
        groups.setdefault(v, []).append(k)
    carried: dict[str, list[str]] = {}
    for net, pins in sorted(groups.items()):
        wants = sorted({design_pins[p] for p in pins})
        if len(wants) > 1:
            bad.append(f"讀回網路 {net} 把設計上不同的網路接在一起：" + "、".join(
                f"{p}={design_pins[p]}" for p in pins))
            continue
        carried.setdefault(wants[0], []).append(net)
        if net != wants[0]:
            if AUTO_NET.match(net):
                notes.append(f"{wants[0]} 在圖上沒有網路標籤（EasyEDA 自動命名 {net}），連線正確：{'、'.join(pins)}")
            else:
                bad.append(f"讀回網路名稱 {net}，設計網表是 {wants[0]}：{'、'.join(pins)}")
    for want, nets in sorted(carried.items()):
        if len(nets) > 1:
            bad.append(f"設計網路 {want} 在圖上斷成 {len(nets)} 段：{'、'.join(nets)}")
    for k, v in sorted(design_pins.items()):
        if k.rsplit("-", 1)[0] in refs and k not in pin_nets:
            bad.append(f"{k}：設計網表接 {v}，圖上沒有這支腳")
    return bad, notes


def main() -> None:
    ap = argparse.ArgumentParser(description="EasyEDA schematic read-back + ERC (fixed script)")
    ap.add_argument("--session", required=True)
    ap.add_argument("--page", required=True, help="pageUuid to open first")
    ap.add_argument("--out", required=True, help="result JSON, under projects/<p>/02_schematic/drafts/")
    ap.add_argument("--netlist", help="design netlist JSON to compare with")
    a = ap.parse_args()
    if not SID_RE.match(a.session):
        fail("--session 要是 EasyEDA open 回傳的 sessionId")
    if not PAGE_RE.match(a.page):
        fail("--page 要是原理圖頁的 pageUuid")
    dest = Path(a.out).resolve()
    if dest.suffix != ".json" or not in_allowed(dest):
        fail("--out 必須是 projects/<專案>/02_schematic/drafts/ 底下的 .json 檔")
    design = load_netlist(Path(a.netlist)) if a.netlist else None
    preflight(a.session)
    r = invoke(a.session, "check.js", {"page": a.page})
    pin_nets = r.get("pinNets") or {}
    diffs, notes = compare(pin_nets, design[1], design[2]) if design else (None, [])
    result = {"time": dt.datetime.now().isoformat(timespec="seconds"), "session": a.session, "page": a.page,
              "tool": "tools/easyeda/check.js via sch_check.py",
              "netlist": str(design[0]) if design else None, "diffs": diffs, "notes": notes, "readback": r}
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    problems = (r.get("shorted") or 0) > 0 or bool(diffs)
    out({"ok": not problems, "out": str(dest), "consistent": r.get("consistent"), "pins": len(pin_nets),
         "parts": len(r.get("parts") or []), "ercPass": r.get("ercPass"), "ercCount": r.get("ercCount"),
         "shorted": r.get("shorted"), "diffs": (diffs or [])[:20], "diff_count": len(diffs or []),
         "notes": notes[:10], "note_count": len(notes)},
        2 if problems else 0)


if __name__ == "__main__":
    main()
