#!/usr/bin/env python3
"""Pin-by-pin difference of two design netlists (2026-12-26, change flow S3).

A design netlist is {"pins": {"U1-1": "GND", ...}, "nc": ["U1-4", ...]} or
{"nets": {"GND": ["U1-1", ...]}, "nc": [...]} (the two forms sch_draw.py
accepts). Used by a change request (change_tool.py) to see which parts and
nets a schematic change touched, so the later gates know what to verify.

Usage:
  netlist_diff.py <old.json> <new.json>
Prints JSON:
  {"ok": true, "same": bool,
   "refs_added": [...], "refs_removed": [...],
   "pins_added":   {"C25-1": "GND"},          pin connected only in new
   "pins_removed": {"R9-2": "EN"},            pin connected only in old
   "pins_changed": {"U1-8": ["", "CHG_STAT"]}, net old -> new
   "nc_added": [...], "nc_removed": [...],
   "nets_added": [...], "nets_removed": [...],
   "refs_touched": [...], "nets_touched": [...],
   "counts": {...}}
Exit 0 when both files were read, 1 otherwise. Read-only.
"""
import json
import sys


def load(path):
    d = json.load(open(path, encoding="utf-8"))
    pins = dict(d.get("pins") or {})
    for net, plist in (d.get("nets") or {}).items():
        for p in plist:
            pins[p] = net
    nc = set(d.get("nc") or [])
    return pins, nc


def ref_of(pin):
    return pin.rsplit("-", 1)[0] if "-" in pin else pin


def diff(old_path, new_path):
    op, onc = load(old_path)
    np_, nnc = load(new_path)
    orefs = {ref_of(p) for p in list(op) + list(onc)}
    nrefs = {ref_of(p) for p in list(np_) + list(nnc)}
    added = {p: n for p, n in np_.items() if p not in op}
    removed = {p: n for p, n in op.items() if p not in np_}
    changed = {p: [op[p], np_[p]] for p in op.keys() & np_.keys() if op[p] != np_[p]}
    onets, nnets = set(op.values()), set(np_.values())
    touched_refs = sorted({ref_of(p) for p in list(added) + list(removed) + list(changed)}
                          | (nrefs ^ orefs) | {ref_of(p) for p in (nnc ^ onc)})
    touched_nets = sorted(set(added.values()) | set(removed.values())
                          | {n for pair in changed.values() for n in pair if n} | (nnets ^ onets))
    res = {"ok": True, "old": old_path, "new": new_path,
           "refs_added": sorted(nrefs - orefs), "refs_removed": sorted(orefs - nrefs),
           "pins_added": dict(sorted(added.items())), "pins_removed": dict(sorted(removed.items())),
           "pins_changed": dict(sorted(changed.items())),
           "nc_added": sorted(nnc - onc), "nc_removed": sorted(onc - nnc),
           "nets_added": sorted(nnets - onets), "nets_removed": sorted(onets - nnets),
           "refs_touched": touched_refs, "nets_touched": touched_nets,
           "counts": {"old_pins": len(op), "new_pins": len(np_), "old_nc": len(onc), "new_nc": len(nnc),
                      "old_refs": len(orefs), "new_refs": len(nrefs)}}
    res["same"] = not (res["refs_added"] or res["refs_removed"] or added or removed or changed
                       or res["nc_added"] or res["nc_removed"])
    return res


def main():
    if len(sys.argv) != 3:
        print(json.dumps({"ok": False, "error": "用法：netlist_diff.py <old.json> <new.json>"}, ensure_ascii=False))
        return 1
    try:
        res = diff(sys.argv[1], sys.argv[2])
    except (OSError, ValueError) as e:
        print(json.dumps({"ok": False, "error": f"{type(e).__name__}: {e}"}, ensure_ascii=False))
        return 1
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
