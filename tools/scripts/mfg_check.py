#!/usr/bin/env python3
"""Manufacturing package consistency check for manufacturing-qa (phase 2, item 4).

Read-only check of a Gerber / Drill / BOM / CPL package (folder or .zip):
  * required layers present (by Protel/EasyEDA extension)
  * Gerber RS-274X sanity: %FS / %MO header, M02 end, units consistent
  * drill (Excellon) units vs Gerber units
  * file-name version tags consistent (vX.Y)
  * BOM <-> CPL designators: missing on either side, BOM quantity vs designator count
  * board outline extent (from outline layer)
  * SHA256 manifest of every file

Guard rails:
  * Package must be inside projects/<project>/07_manufacturing/drafts/ or
    projects/<project>/03_pcb/drafts/. Zip is read in place, never extracted.
  * Report written only to projects/<project>/07_manufacturing/drafts/,
    never overwritten. Every run appended to projects/<project>/logs/mfg_check.log.

Usage:
  mfg_check.py <absolute path to package folder or .zip>

Prints one JSON summary. Exit 0 when the check ran (even if it found problems);
exit 1 when the check could not run.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import sys
import time
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECTS_ROOT = HERE.parents[1] / "projects"
READ_DIRS = {("07_manufacturing", "drafts"), ("03_pcb", "drafts")}
REPORT_DIR = ("07_manufacturing", "drafts")
MAX_FILES = 200
MAX_TOTAL_BYTES = 100 * 1024 * 1024

LAYERS = {  # extension -> (role, required)
    ".gtl": ("top copper", True), ".gbl": ("bottom copper", True),
    ".gto": ("top silkscreen", True), ".gbo": ("bottom silkscreen", False),
    ".gts": ("top soldermask", True), ".gbs": ("bottom soldermask", True),
    ".gtp": ("top paste", False), ".gbp": ("bottom paste", False),
    ".gko": ("board outline", None), ".gm1": ("board outline", None), ".gml": ("board outline", None),
    ".g1": ("inner 1", False), ".g2": ("inner 2", False),
}
DRILL_EXT = {".drl", ".xln", ".exc"}
VERSION_RE = re.compile(r"(?i)(?:^|[_\-. ])v(\d+(?:\.\d+)*)")

BOM_DESIG = ("designator", "designators", "reference", "references", "位號")
BOM_QTY = ("quantity", "qty", "數量")
CPL_DESIG = ("designator", "ref", "reference")
CPL_HINT = ("mid x", "center-x", "posx", "pos x", "x")


def fail(msg: str, **extra) -> None:
    print(json.dumps({"ok": False, "error": msg, **extra}, ensure_ascii=False))
    sys.exit(1)


def locate(arg: str) -> tuple[Path, Path]:
    p = Path(arg)
    if not p.is_absolute():
        fail("請使用絕對路徑", input=arg)
    p = p.resolve()
    if not p.exists():
        fail("找不到製造包", input=str(p))
    try:
        parts = p.relative_to(PROJECTS_ROOT).parts
    except ValueError:
        fail("製造包不在 projects/ 底下", input=str(p))
    if len(parts) != 4 or tuple(parts[1:3]) not in READ_DIRS or parts[0].startswith("."):
        fail("製造包必須直接放在 projects/<專案>/07_manufacturing/drafts/ 或 03_pcb/drafts/ 底下", input=str(p))
    if p.is_file() and p.suffix.lower() != ".zip":
        fail("只接受資料夾或 .zip", input=str(p))
    return p, PROJECTS_ROOT / parts[0]


def read_package(pkg: Path) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    total = 0
    if pkg.is_dir():
        for f in sorted(pkg.rglob("*")):
            if f.is_symlink():
                fail("製造包內不可有 symlink", file=str(f))
            if f.is_file() and not f.name.startswith("."):
                total += f.stat().st_size
                if len(files) >= MAX_FILES or total > MAX_TOTAL_BYTES:
                    fail("製造包檔案太多或太大")
                files[str(f.relative_to(pkg))] = f.read_bytes()
    else:
        with zipfile.ZipFile(pkg) as z:
            for info in z.infolist():
                if info.is_dir() or Path(info.filename).name.startswith("."):
                    continue
                if ".." in Path(info.filename).parts or info.filename.startswith("/"):
                    fail("zip 內有不安全的路徑", file=info.filename)
                total += info.file_size
                if len(files) >= MAX_FILES or total > MAX_TOTAL_BYTES:
                    fail("製造包檔案太多或太大（解壓後）")
                files[info.filename] = z.read(info)
    if not files:
        fail("製造包是空的")
    return files


def gerber_info(data: bytes) -> dict:
    t = data.decode("ascii", errors="replace")
    fs = re.search(r"%FS([LT])([AI])X(\d)(\d)Y(\d)(\d)\*%", t)
    mo = re.search(r"%MO(MM|IN)\*%", t)
    units = mo.group(1) if mo else ("MM" if "G71" in t else "IN" if "G70" in t else None)
    info = {"has_fs": bool(fs), "units": units, "ends_with_m02": bool(re.search(r"M02\*\s*$", t.strip() + "\n"))}
    if fs:
        dec = int(fs.group(4))
        xs, ys, x, y = [], [], None, None
        for m in re.finditer(r"(?:X(-?\d+))?(?:Y(-?\d+))?D0?[123]\*", t):
            if m.group(1) is not None:
                x = int(m.group(1)) / 10 ** dec
            if m.group(2) is not None:
                y = int(m.group(2)) / 10 ** dec
            if x is not None and y is not None:
                xs.append(x); ys.append(y)
        if xs:
            info["extent"] = {"min": [round(min(xs), 3), round(min(ys), 3)], "max": [round(max(xs), 3), round(max(ys), 3)],
                              "size": [round(max(xs) - min(xs), 3), round(max(ys) - min(ys), 3)]}
    return info


def drill_info(data: bytes) -> dict:
    t = data.decode("ascii", errors="replace").upper()
    units = "MM" if "METRIC" in t else "IN" if "INCH" in t else None
    tools = re.findall(r"^T(\d+)C([\d.]+)", t, re.M)
    hits = len(re.findall(r"^X-?[\d.]+Y-?[\d.]+", t, re.M))
    return {"units": units, "tools": len(tools), "hits": hits, "ends_with_m30": "M30" in t}


def read_csv(data: bytes) -> tuple[list[str], list[dict]]:
    for enc in ("utf-8-sig", "utf-16", "gb18030", "latin-1"):
        try:
            text = data.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    sample = text[:2048]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",\t;")
    except csv.Error:
        dialect = csv.excel
    rows = list(csv.DictReader(io.StringIO(text), dialect=dialect))
    headers = [h.strip() for h in (rows[0].keys() if rows else []) if isinstance(h, str)]
    clean = []
    for r in rows:
        # DictReader puts extra fields under key None as a list; ignore them.
        clean.append({k.strip().lower(): (v or "").strip() for k, v in r.items() if isinstance(k, str) and isinstance(v, (str, type(None)))})
    return headers, clean


def find_col(headers: list[str], names: tuple[str, ...]) -> str | None:
    low = [h.lower() for h in headers]
    for n in names:
        if n in low:
            return n
    return None


def split_desig(s: str) -> list[str]:
    return [d.strip().upper() for d in re.split(r"[,\s;]+", s) if d.strip()]


def classify_csv(name: str, headers: list[str]) -> str | None:
    low = name.lower()
    hs = [h.lower() for h in headers]
    if any(k in low for k in ("cpl", "pick", "place", "pnp", "position", "centroid")) or \
       (find_col(headers, CPL_DESIG) and any(h in hs for h in ("mid x", "center-x", "posx", "pos x", "rotation", "rot"))):
        return "cpl"
    if "bom" in low or find_col(headers, BOM_QTY):
        return "bom"
    return None


def main() -> None:
    if len(sys.argv) != 2:
        fail("用法：mfg_check.py <製造包資料夾或 .zip 的絕對路徑>")
    pkg, project = locate(sys.argv[1])
    files = read_package(pkg)

    issues, warnings = [], []
    manifest = {n: {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()} for n, b in files.items()}
    layers, drills, boms, cpls, others = {}, {}, {}, {}, []
    gerber_units = set()

    for name, data in files.items():
        ext = Path(name).suffix.lower()
        if ext in LAYERS:
            gi = gerber_info(data)
            layers[name] = {"role": LAYERS[ext][0], **gi}
            if not gi["has_fs"]:
                issues.append(f"{name}: 缺少 %FS 格式宣告")
            if not gi["units"]:
                issues.append(f"{name}: 找不到單位（%MO）")
            else:
                gerber_units.add(gi["units"])
            if not gi["ends_with_m02"]:
                issues.append(f"{name}: 沒有以 M02* 結尾（檔案可能不完整）")
        elif ext in DRILL_EXT:
            di = drill_info(data)
            drills[name] = di
            if not di["units"]:
                issues.append(f"{name}: 鑽孔檔找不到單位（METRIC/INCH）")
            if di["tools"] == 0 or di["hits"] == 0:
                warnings.append(f"{name}: 鑽孔檔沒有刀具或孔位")
        elif ext in (".csv", ".txt", ".tsv"):
            headers, rows = read_csv(data)
            kind = classify_csv(name, headers)
            if kind == "bom":
                boms[name] = (headers, rows)
            elif kind == "cpl":
                cpls[name] = (headers, rows)
            else:
                others.append(name)
        else:
            others.append(name)

    roles = {v["role"] for v in layers.values()}
    for ext, (role, req) in LAYERS.items():
        if req and role not in roles:
            issues.append(f"缺少必要 Gerber 層：{role}（{ext.upper()}）")
    if "board outline" not in roles:
        issues.append("缺少板框層（.GKO / .GM1 / .GML）")
    if not drills:
        issues.append("缺少鑽孔檔（.DRL / .XLN）")
    if len(gerber_units) > 1:
        issues.append(f"Gerber 單位不一致：{sorted(gerber_units)}")
    drill_units = {d["units"] for d in drills.values() if d["units"]}
    if gerber_units and drill_units and drill_units != gerber_units:
        warnings.append(f"鑽孔檔單位 {sorted(drill_units)} 與 Gerber {sorted(gerber_units)} 不同（多數廠商可接受，需確認）")

    versions = {}
    for n in files:
        m = VERSION_RE.search(Path(n).stem)
        if m:
            versions[n] = m.group(1)
    if len(set(versions.values())) > 1:
        issues.append(f"檔名版號不一致：{sorted(set(versions.values()))}")
    if not versions:
        warnings.append("檔名沒有版號（建議加 vX.Y）")

    bom_check = None
    if not boms:
        issues.append("缺少 BOM（.csv）")
    if not cpls:
        issues.append("缺少 CPL / Pick-and-Place（.csv）")
    if len(boms) == 1 and len(cpls) == 1:
        (bn, (bh, brows)), (cn, (ch, crows)) = next(iter(boms.items())), next(iter(cpls.items()))
        bd, bq, cd = find_col(bh, BOM_DESIG), find_col(bh, BOM_QTY), find_col(ch, CPL_DESIG)
        if not bd or not cd:
            issues.append("BOM 或 CPL 找不到 Designator 欄位")
        else:
            bom_set, dup = set(), set()
            for r in brows:
                ds = split_desig(r.get(bd, ""))
                for d in ds:
                    (dup if d in bom_set else bom_set).add(d)
                if bq and r.get(bq, "").strip():
                    try:
                        q = int(float(r[bq]))
                        if q != len(ds):
                            issues.append(f"BOM 數量不符：{r.get(bd)} 寫 {q}，位號 {len(ds)} 個")
                    except ValueError:
                        warnings.append(f"BOM 數量不是數字：{r.get(bq)}")
            cpl_list = [r.get(cd, "").strip().upper() for r in crows if r.get(cd, "").strip()]
            cpl_set = set(cpl_list)
            cdup = {d for d in cpl_list if cpl_list.count(d) > 1}
            only_bom, only_cpl = sorted(bom_set - cpl_set), sorted(cpl_set - bom_set)
            if only_bom:
                issues.append(f"BOM 有、CPL 沒有（未擺件或 CPL 漏）：{only_bom}")
            if only_cpl:
                issues.append(f"CPL 有、BOM 沒有：{only_cpl}")
            if dup:
                issues.append(f"BOM 位號重複：{sorted(dup)}")
            if cdup:
                issues.append(f"CPL 位號重複：{sorted(cdup)}")
            bom_check = {"bom": bn, "cpl": cn, "bom_designators": len(bom_set), "cpl_designators": len(cpl_set),
                         "only_in_bom": only_bom, "only_in_cpl": only_cpl}
    elif len(boms) > 1 or len(cpls) > 1:
        warnings.append(f"BOM {len(boms)} 份、CPL {len(cpls)} 份，無法自動配對")

    outline = next((v.get("extent") for v in layers.values() if v["role"] == "board outline"), None)
    ts = time.strftime("%Y%m%d_%H%M%S")
    stem = pkg.stem if pkg.is_file() else pkg.name
    out_dir = project.joinpath(*REPORT_DIR)
    out_json = out_dir / f"{stem}_mfgcheck_{ts}.json"
    out_md = out_dir / f"{stem}_mfgcheck_{ts}.md"
    if out_json.exists() or out_md.exists():
        fail("報告已存在，不覆蓋", output=str(out_json))

    result = {
        "ok": True, "package": str(pkg), "checked_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "verdict": "FAIL" if issues else ("WARN" if warnings else "PASS"),
        "issues": issues, "warnings": warnings,
        "layers": {n: {k: v for k, v in d.items() if k != "extent"} for n, d in layers.items()},
        "drills": drills, "board_outline_extent": outline, "bom_cpl": bom_check,
        "versions": versions, "unclassified": others, "manifest": manifest,
        "note": "自動檢查只涵蓋檔案齊全度與一致性；不代表 DRC、DFM 或可製造。G5 需老闆批准。",
    }
    out_json.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    md = [f"# 製造包一致性檢查：{stem}", "", f"- 檢查時間：{result['checked_at']}", f"- 製造包：`{pkg}`",
          f"- 結論：**{result['verdict']}**（{len(issues)} 個問題、{len(warnings)} 個警告）", ""]
    md += ["## 問題", ""] + ([f"- {i}" for i in issues] or ["- 無"]) + [""]
    md += ["## 警告", ""] + ([f"- {w}" for w in warnings] or ["- 無"]) + [""]
    if outline:
        md += [f"## 板框外形", "", f"- {outline['size'][0]} × {outline['size'][1]}（Gerber 單位 {sorted(gerber_units)}）", ""]
    if bom_check:
        md += ["## BOM ↔ CPL", "", f"- BOM 位號 {bom_check['bom_designators']} 個、CPL 位號 {bom_check['cpl_designators']} 個", ""]
    md += ["## 檔案清單（SHA256）", "", "| 檔案 | bytes | SHA256 |", "|---|---|---|"]
    md += [f"| {n} | {m['bytes']} | `{m['sha256']}` |" for n, m in manifest.items()]
    md += ["", f"> {result['note']}", ""]
    out_md.write_text("\n".join(md), encoding="utf-8")

    logs = project / "logs"
    logs.mkdir(exist_ok=True)
    with open(logs / "mfg_check.log", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"time": result["checked_at"], "package": str(pkg), "verdict": result["verdict"],
                             "issues": len(issues), "warnings": len(warnings), "report": str(out_md)},
                            ensure_ascii=False) + "\n")

    print(json.dumps({"ok": True, "verdict": result["verdict"], "issues": issues, "warnings": warnings,
                      "board_outline_extent": outline, "bom_cpl": bom_check, "files": len(manifest),
                      "report_md": str(out_md), "report_json": str(out_json)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
