#!/usr/bin/env python3
"""Check one gate's BOM against the cumulative BOM rule (2026-12-26, owner).

The BOM is one CSV that grows gate by gate. Each gate writes its own copy in
the folder its role can write, starting from the previous gate's copy:

  G1  01_research/drafts/bom_g1_*.csv   main parts chosen (category E)
  G2  02_schematic/drafts/bom_g2_*.csv  every schematic component, one row per ref
  G3  03_pcb/drafts/bom_g3_*.csv        + PCB placement (layer/x/y/rot) and the bare board (category P)
  G4  04_mechanical/drafts/bom_g4_*.csv + mechanical parts (category M)

Rules checked:
  * header is exactly BOM_COLUMNS
  * every item_id of the previous gate is still there (rows are never deleted;
    a dropped part stays with status=刪除 and a reason in notes)
  * a row whose content changed carries changed_in=<this gate>
  * G2/G3: the refs of the active E rows == the component refs of the netlist
  * G3: every active E row has pcb_layer, x_mm, y_mm, rot_deg; at least one P row
  * G4: at least one active M row

Usage:
  bom_check.py --gate G3 --cur <bom_g3.csv> [--prev <bom_g2.csv>] [--netlist <design_netlist.json>]
Prints JSON {"ok": bool, "problems": [...], "counts": {...}}; exit 0 when ok, 1 otherwise.
Read-only.
"""
import argparse
import csv
import json
import re
import sys

BOM_COLUMNS = ["item_id", "category", "ref", "qty", "description", "value", "package",
               "manufacturer", "mpn", "lcsc", "decision", "source",
               "pcb_layer", "x_mm", "y_mm", "rot_deg",
               "me_type", "material",
               "added_in", "changed_in", "status", "notes"]
CATEGORIES = {"E", "P", "M"}
GATES = ["G1", "G2", "G3", "G4"]
INACTIVE = {"刪除", "deleted"}


def read_bom(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        r = csv.DictReader(f)
        return list(r.fieldnames or []), list(r)


def field_count_problems(path):
    """Rows whose field count differs from the header (usually an unquoted comma)."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    if not rows:
        return ["檔案是空的"]
    n = len(rows[0])
    return [f"第 {i} 行有 {len(r)} 欄，表頭是 {n} 欄（多半是含逗號的欄位沒有加雙引號）"
            for i, r in enumerate(rows[1:], 2) if r and len(r) != n]


def _num(v):
    try:
        float(v)
        return True
    except (TypeError, ValueError):
        return False


def netlist_refs(path):
    d = json.load(open(path, encoding="utf-8"))
    keys = list((d.get("pins") or {}).keys()) + list(d.get("nc") or [])
    return {k.rsplit("-", 1)[0] for k in keys if "-" in k}


def check(gate, cur, prev=None, netlist=None):
    probs = []
    head, rows = read_bom(cur)
    if head != BOM_COLUMNS:
        probs.append(f"表頭必須是 {','.join(BOM_COLUMNS)}；目前是 {','.join(head)}")
        return probs, {}
    probs += field_count_problems(cur)
    ids = {}
    for i, r in enumerate(rows, 2):
        iid = (r.get("item_id") or "").strip()
        if not iid:
            probs.append(f"第 {i} 行沒有 item_id")
            continue
        if iid in ids:
            probs.append(f"item_id 重複：{iid}（第 {ids[iid]} 與 {i} 行）")
        ids[iid] = i
        if r["category"] not in CATEGORIES:
            probs.append(f"{iid}：category 要是 E／P／M，目前是 {r['category']!r}")
        if r["added_in"] not in GATES:
            probs.append(f"{iid}：added_in 要是 G1～G4，目前是 {r['added_in']!r}")
        elif GATES.index(r["added_in"]) > GATES.index(gate):
            probs.append(f"{iid}：added_in={r['added_in']} 晚於本關 {gate}")
    active = [r for r in rows if r.get("status", "").strip() not in INACTIVE]

    if prev:
        phead, prows = read_bom(prev)
        if phead == BOM_COLUMNS:
            cur_by = {r["item_id"]: r for r in rows}
            for pr in prows:
                cr = cur_by.get(pr["item_id"])
                if cr is None:
                    probs.append(f"上一關的 {pr['item_id']} 不見了（不得刪列；不用的料改 status=刪除 並寫理由）")
                    continue
                changed = [c for c in BOM_COLUMNS if c not in ("changed_in",) and pr[c] != cr[c]
                           and pr[c] != ""]  # filling an empty field is adding, not changing
                if changed and cr["changed_in"] != gate:
                    probs.append(f"{pr['item_id']} 改了 {','.join(changed)}，changed_in 要寫 {gate}")
        else:
            probs.append(f"上一關 BOM 表頭不符，無法比對：{prev}")

    e_rows = [r for r in active if r["category"] == "E"]
    if gate in ("G2", "G3", "G4") and netlist:
        want = netlist_refs(netlist)
        have = {r["ref"].strip() for r in e_rows if r["ref"].strip()}
        miss, extra = sorted(want - have), sorted(have - want)
        if miss:
            probs.append(f"網表有、BOM 沒有的位號 {len(miss)} 個：{','.join(miss)}")
        if extra:
            probs.append(f"BOM 有、網表沒有的位號 {len(extra)} 個：{','.join(extra)}")
        for r in e_rows:
            if not r["ref"].strip():
                probs.append(f"{r['item_id']}：{gate} 起每個 E 列都要有位號（G1 的候選列不用了請改 status=刪除）")
    if gate in ("G3", "G4"):
        for r in e_rows:
            if r["pcb_layer"] not in ("Top", "Bottom") or not all(_num(r[c]) for c in ("x_mm", "y_mm", "rot_deg")):
                probs.append(f"{r['item_id']}（{r['ref']}）：G3 起要有 pcb_layer（Top／Bottom）與 x_mm／y_mm／rot_deg 數值")
        if not any(r["category"] == "P" for r in active):
            probs.append("G3 起要有 PCB 本體列（category P）")
    if gate == "G4" and not any(r["category"] == "M" for r in active):
        probs.append("G4 要有機構件列（category M）")
    for r in active:
        if r["lcsc"] and not re.fullmatch(r"C\d+", r["lcsc"]):
            probs.append(f"{r['item_id']}：lcsc 格式要是 C<數字>，目前是 {r['lcsc']!r}")
        if re.fullmatch(r"C99\d*", r["lcsc"] or ""):
            probs.append(f"{r['item_id']}：{r['lcsc']} 是 C99 偽編號，不可採購")
    counts = {"rows": len(rows), "active": len(active),
              **{c: sum(1 for r in active if r["category"] == c) for c in sorted(CATEGORIES)}}
    return probs, counts


def bom_diff(base, cur):
    """Row-level difference of two BOM files of the same table (S4, change flow)."""
    _, brows = read_bom(base)
    _, crows = read_bom(cur)
    b = {r["item_id"]: r for r in brows if r.get("item_id")}
    c = {r["item_id"]: r for r in crows if r.get("item_id")}
    changed = {}
    for iid in b.keys() & c.keys():
        fields = {k: [b[iid].get(k) or "", c[iid].get(k) or ""] for k in BOM_COLUMNS
                  if (b[iid].get(k) or "") != (c[iid].get(k) or "")}
        if fields:
            changed[iid] = fields
    marked = sorted(i for i in b.keys() & c.keys()
                    if (b[i].get("status") or "") not in INACTIVE and (c[i].get("status") or "") in INACTIVE)
    return {"base": base, "cur": cur, "added": sorted(c.keys() - b.keys()),
            "removed": sorted(b.keys() - c.keys()), "marked_deleted": marked,
            "changed": dict(sorted(changed.items())),
            "refs_touched": sorted({(c.get(i) or b.get(i) or {}).get("ref", "")
                                    for i in list(changed) + list(c.keys() - b.keys()) + marked} - {""})}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--gate", required=True, choices=GATES)
    ap.add_argument("--cur", required=True)
    ap.add_argument("--prev")
    ap.add_argument("--netlist")
    ap.add_argument("--diff", help="2026-12-26: also list the row changes against this BOM (e.g. the approved version)")
    a = ap.parse_args()
    if a.gate != "G1" and not a.prev:
        print(json.dumps({"ok": False, "problems": [f"{a.gate} 要給 --prev（上一關的 BOM）"]}, ensure_ascii=False))
        return 1
    try:
        probs, counts = check(a.gate, a.cur, a.prev, a.netlist)
    except (OSError, ValueError, KeyError) as e:
        probs, counts = [f"讀檔失敗：{type(e).__name__}: {e}"], {}
    out = {"ok": not probs, "gate": a.gate, "cur": a.cur, "prev": a.prev,
           "problems": probs, "counts": counts}
    if a.diff:
        try:
            out["diff"] = bom_diff(a.diff, a.cur)
        except (OSError, ValueError, KeyError) as e:
            out["diff"] = {"error": f"{type(e).__name__}: {e}"}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0 if not probs else 1


if __name__ == "__main__":
    sys.exit(main())
