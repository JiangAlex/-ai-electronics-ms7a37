#!/usr/bin/env python3
"""pcb_setup.py — guarded PCB steps for G3 (Kiro 2026-12-17, Redmine #155).

The PCB twin of sch_draw.py: one operation per call, every operation reads back what it did, and the
result is one JSON line. It does not place or route; EasyEDA's own autoLayout / startAutoRouting do that
later, and this tool checks what they leave behind.

  python3 tools/scripts/pcb_setup.py --session <sid> --pcb <pcbUuid> status
  python3 tools/scripts/pcb_setup.py --session <sid> --pcb <pcbUuid> layers --copper 4
  python3 tools/scripts/pcb_setup.py --session <sid> --pcb <pcbUuid> rules --name "JLCPCB Capability(Multiple Layers Board)"
  python3 tools/scripts/pcb_setup.py --session <sid> --pcb <pcbUuid> import
  python3 tools/scripts/pcb_setup.py --session <sid> --pcb <pcbUuid> parity --netlist <design_netlist.json>
  python3 tools/scripts/pcb_setup.py --session <sid> --pcb <pcbUuid> drc
  python3 tools/scripts/pcb_setup.py --session <sid> --pcb <pcbUuid> place_check --spec <outline.json> [--edge 0.75] [--exempt J1,L4,L5,J_QL]
  python3 tools/scripts/pcb_setup.py --session <sid> --pcb <pcbUuid> outline --spec <outline.json>   # also: outline_clear

parity compares the parts and pin→net bindings now in the PCB with the design netlist JSON (the same
file sch_draw uses) and lists every difference. Nothing here writes outside EasyEDA.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sch_draw import SID_RE, fail, invoke, out, preflight  # noqa: E402

PCB_RE = re.compile(r"^[0-9a-f]{8,40}$")


def netlist_bindings(path: Path):
    d = json.loads(path.read_text(encoding="utf-8"))
    pins = d.get("pins", d)
    return {k: v for k, v in pins.items()}, set(d.get("nc", []))


def parity(parts, netlist_path: Path):
    """Connectivity comparison. EasyEDA names unlabelled nets "$<page>N<n>" (e.g. $5N20) in the PCB, so
    a net whose PCB name starts with "$" matches by its pin set only; a named net must match name and pins."""
    want, nc = netlist_bindings(netlist_path)
    want_nets: dict[str, set] = {}
    for k, v in want.items():
        want_nets.setdefault(v, set()).add(k)
    have_nets: dict[str, set] = {}
    for p in parts:
        for pin in p["pins"]:
            if pin["net"]:
                have_nets.setdefault(pin["net"], set()).add(f"{p['ref']}-{pin['num']}")
    refs_pcb = {p["ref"] for p in parts}
    refs_net = {k.rsplit("-", 1)[0] for k in want} | {k.rsplit("-", 1)[0] for k in nc}
    pin_set = {frozenset(v): n for n, v in have_nets.items()}
    problems = []
    for name, pins in sorted(want_nets.items()):
        if len(pins) < 2:
            continue                                  # a one-pin net cannot be compared by connectivity
        pcb_name = pin_set.get(frozenset(pins))
        if pcb_name is None:
            # find the PCB net that holds most of these pins to show what differs
            best = max(have_nets.items(), key=lambda kv: len(kv[1] & pins), default=(None, set()))
            problems.append({"net": name, "problem": "pin set differs",
                             "missing_in_pcb": sorted(pins - best[1]), "extra_in_pcb": sorted(best[1] - pins), "pcb_net": best[0]})
        elif not pcb_name.startswith("$") and pcb_name != name:
            problems.append({"net": name, "problem": "name differs", "pcb_net": pcb_name})
    want_sets = {frozenset(v) for v in want_nets.values() if len(v) > 1}
    pcb_only = [{"pcb_net": n, "pins": sorted(v)} for n, v in have_nets.items()
                if len(v) > 1 and frozenset(v) not in want_sets]
    named_ok = sum(1 for n in want_nets if not any(pr["net"] == n for pr in problems))
    return {
        "refs_only_in_netlist": sorted(refs_net - refs_pcb),
        "refs_only_in_pcb": sorted(refs_pcb - refs_net),
        "net_problems": problems,
        "pcb_nets_not_in_netlist": pcb_only,
        "counts": {"parts_pcb": len(refs_pcb), "parts_netlist": len(refs_net),
                   "nets_netlist": len(want_nets), "nets_pcb": len(have_nets), "nets_ok": named_ok},
    }


def check_placement(parts, spec, edge=0.75, exempt=(), hole_clear=1.0, gap=0.0):
    """Placement rules on part bounding boxes (mm, origin lower-left). A part completely outside the board is "off_board"
    (not placed yet), not a violation. Rules: edge margin (exempt refs may touch the edge), keep-out regions, mounting-hole
    clearance, and bbox overlap between parts on the same side (gap = extra spacing required)."""
    W, H = float(spec["W"]), float(spec["H"])
    exempt = set(exempt)
    res = {"off_board": [], "edge": [], "keepout": [], "hole": [], "overlap": [], "no_bbox": []}
    on = []
    for p in parts:
        bb = p.get("bbox")
        if not bb:
            res["no_bbox"].append(p["ref"]); continue
        x1, y1, x2, y2 = bb
        if x2 <= 0 or x1 >= W or y2 <= 0 or y1 >= H:
            res["off_board"].append(p["ref"]); continue
        on.append(p)
        if p["ref"] not in exempt:
            m = [round(x1, 2), round(y1, 2), round(W - x2, 2), round(H - y2, 2)]
            if min(m) < edge:
                res["edge"].append({"ref": p["ref"], "margins_mm(left,bottom,right,top)": m, "need": edge})
        for k in spec.get("keepouts", []):
            if x1 < k["x2"] and x2 > k["x1"] and y1 < k["y2"] and y2 > k["y1"]:
                res["keepout"].append({"ref": p["ref"], "keepout": k.get("name", "keepout")})
        for h in spec.get("holes", []):
            cx = min(max(h["x"], x1), x2); cy = min(max(h["y"], y1), y2)
            d = ((cx - h["x"]) ** 2 + (cy - h["y"]) ** 2) ** 0.5
            if d < h["d"] / 2 + hole_clear:
                res["hole"].append({"ref": p["ref"], "distance_to_hole_edge_mm": round(d - h["d"] / 2, 2), "need": hole_clear})
    for i in range(len(on)):
        for j in range(i + 1, len(on)):
            a, b = on[i], on[j]
            if a["layer"] != b["layer"]:
                continue
            ax1, ay1, ax2, ay2 = a["bbox"]; bx1, by1, bx2, by2 = b["bbox"]
            if ax1 < bx2 + gap and ax2 + gap > bx1 and ay1 < by2 + gap and ay2 + gap > by1:
                res["overlap"].append([a["ref"], b["ref"]])
    res["counts"] = {"parts": len(parts), "on_board": len(on), "off_board": len(res["off_board"]),
                     "edge": len(res["edge"]), "keepout": len(res["keepout"]), "hole": len(res["hole"]),
                     "overlap": len(res["overlap"]), "no_bbox": len(res["no_bbox"])}
    res["result"] = "ok" if not (res["edge"] or res["keepout"] or res["hole"] or res["overlap"] or res["no_bbox"]) else "VIOLATIONS"
    res["placed_all"] = not res["off_board"] and not res["no_bbox"]
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", required=True)
    ap.add_argument("--pcb", required=True, help="PCB document uuid (from dmt_Pcb.getAllPcbsInfo)")
    sub = ap.add_subparsers(dest="op", required=True)
    sub.add_parser("status")
    sp = sub.add_parser("layers"); sp.add_argument("--copper", type=int, required=True, choices=(2, 4, 6))
    sp = sub.add_parser("rules"); sp.add_argument("--name", required=True)
    sub.add_parser("import")
    sp = sub.add_parser("parity"); sp.add_argument("--netlist", required=True)
    sub.add_parser("drc")
    sp = sub.add_parser("outline", help="board outline + NPTH holes + keep-outs from a JSON file (mm, origin lower-left, Y up)")
    sp.add_argument("--spec", required=True)
    sub.add_parser("outline_clear", help="remove outline, regions and free pads (parts untouched)")
    sp = sub.add_parser("autolayout", help="run EasyEDA's own auto placement (cancellable job) and then place_check")
    sp.add_argument("--spec", required=True)
    sp.add_argument("--max-wait", type=int, default=600, help="seconds before the job is cancelled")
    sp.add_argument("--exempt", default="")
    sp = sub.add_parser("place_check", help="edge margin / keep-out / hole clearance / overlap on part bounding boxes")
    sp.add_argument("--spec", required=True, help="the same outline JSON used by the outline op")
    sp.add_argument("--edge", type=float, default=0.75, help="min margin to the board edge in mm (G4 frozen 0.75)")
    sp.add_argument("--exempt", default="", help="comma list of refs allowed to touch the edge (connectors)")
    sp.add_argument("--hole-clear", type=float, default=1.0)
    sp.add_argument("--gap", type=float, default=0.0, help="extra spacing between part bounding boxes in mm")
    a = ap.parse_args()
    if not SID_RE.match(a.session):
        fail("--session 要是 EasyEDA open 回傳的 sessionId")
    if not PCB_RE.match(a.pcb):
        fail("--pcb 要是 PCB 文件的 uuid")
    preflight(a.session)
    args = {"pcb": a.pcb}
    if a.op == "parity":
        nl = Path(a.netlist).resolve()
        if not nl.is_file():
            fail(f"找不到網表 {nl}")
        r = invoke(a.session, "pcb_ops.js", {**args, "op": "parts"})
        res = parity(r["parts"], nl)
        ok = not (res["refs_only_in_netlist"] or res["refs_only_in_pcb"] or res["net_problems"] or res["pcb_nets_not_in_netlist"])
        out({"ok": True, "parity": "ok" if ok else "MISMATCH", **res})
    if a.op == "autolayout":
        import time
        spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
        st = invoke(a.session, "pcb_ops.js", {**args, "op": "autolayout_start"})
        job, t0, last = st["jobId"], time.time(), None
        while True:
            time.sleep(5)
            last = invoke(a.session, "pcb_ops.js", {**args, "op": "autolayout_status", "jobId": job})
            state = ((last.get("status") or {}).get("state") or "").lower()   # running / completed / failed / cancelled
            if state and state != "running":
                break
            if time.time() - t0 > a.max_wait:
                invoke(a.session, "pcb_ops.js", {**args, "op": "autolayout_cancel", "jobId": job})
                fail(f"自動擺件超過 {a.max_wait} 秒，已取消（取消會丟棄已算出的結果）", job=job, status=last.get("status"))
        r = invoke(a.session, "pcb_ops.js", {**args, "op": "bboxes"})
        res = check_placement(r["parts"], spec, 0.75, [x for x in a.exempt.split(",") if x])
        out({"ok": True, "job": job, "seconds": round(time.time() - t0), "status": last.get("status"), "log_tail": last.get("log"), "check": res})
    if a.op == "place_check":
        spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
        r = invoke(a.session, "pcb_ops.js", {**args, "op": "bboxes"})
        res = check_placement(r["parts"], spec, a.edge, [x for x in a.exempt.split(",") if x], a.hole_clear, a.gap)
        out({"ok": True, **res})
    if a.op == "outline":
        spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
        args.update({k: spec[k] for k in ("W", "H", "holes", "keepouts") if k in spec})
    if a.op == "layers":
        args["copper"] = a.copper
    if a.op == "rules":
        args["name"] = a.name
    r = invoke(a.session, "pcb_ops.js", {**args, "op": a.op})
    if a.op == "drc":
        # EasyEDA nests the result: category -> net -> items. Give counts so a caller can see "0 errors" at a glance.
        cats = {}
        for cat in r.get("drc") or []:
            n = 0
            for grp in cat.get("list", []):
                n += len(grp.get("list", [])) if isinstance(grp, dict) and "list" in grp else 1
            cats[cat.get("name", "?")] = n
        r["summary"] = {"total": sum(cats.values()), "by_category": cats, "clean": sum(cats.values()) == 0}
    out({"ok": True, **r})


if __name__ == "__main__":
    main()
