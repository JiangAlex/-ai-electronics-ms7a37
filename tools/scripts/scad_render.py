#!/usr/bin/env python3
"""Render an OpenSCAD draft to STL for the mechanical-cad agent (phase 2, item 1).

Guard rails (spec §12: least privilege, project-dir only, no overwrite):
  * Input must be a .scad file inside
    /home/alex_chiang/ai-electronics-ms7a37/projects/<project>/04_mechanical/drafts/
  * include/use/import may only reference files in that same drafts/ dir
    (no absolute paths, no "..").
  * Output STL goes next to the input with the same base name; an existing
    STL is never overwritten (save a new version of the .scad instead).
  * OpenSCAD runs with a time limit; input size is capped.
  * Every run is appended to projects/<project>/logs/openscad.log.

Usage:
  scad_render.py <path/to/file.scad>

Prints one JSON object. Exit code 0 only when the STL was written.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

PROJECTS_ROOT = Path(__file__).resolve().parents[2] / "projects"  # tools/scripts/ -> repo root
DRAFTS_PART = ("04_mechanical", "drafts")
MAX_SCAD_BYTES = 256 * 1024
TIMEOUT_SEC = 120
REF_RE = re.compile(r"""\b(?:include|use)\s*<([^>]+)>|\bimport\s*\(\s*(?:file\s*=\s*)?["']([^"']+)["']""")


def fail(msg: str, **extra) -> None:
    print(json.dumps({"ok": False, "error": msg, **extra}, ensure_ascii=False))
    sys.exit(1)


def check_input(arg: str) -> tuple[Path, Path]:
    p = Path(arg)
    if not p.is_absolute():
        fail("請使用絕對路徑", input=arg)
    p = p.resolve()
    if p.suffix != ".scad":
        fail("只接受 .scad 檔", input=str(p))
    if not p.is_file():
        fail("檔案不存在", input=str(p))
    try:
        rel = p.relative_to(PROJECTS_ROOT)
    except ValueError:
        fail("檔案不在 projects/ 底下", input=str(p))
    parts = rel.parts
    # <project>/04_mechanical/drafts/<file>.scad  (no deeper nesting)
    if len(parts) != 4 or parts[1:3] != DRAFTS_PART or parts[0].startswith("."):
        fail("只能處理 projects/<專案>/04_mechanical/drafts/ 內的檔案", input=str(p))
    if p.stat().st_size > MAX_SCAD_BYTES:
        fail(f".scad 超過 {MAX_SCAD_BYTES} bytes", input=str(p))
    return p, PROJECTS_ROOT / parts[0]


def check_refs(scad: Path) -> list[str]:
    refs = []
    for m in REF_RE.finditer(scad.read_text(encoding="utf-8", errors="replace")):
        ref = m.group(1) or m.group(2)
        refs.append(ref)
        if ref.startswith(("/", "~")) or ".." in Path(ref).parts:
            fail("include/use/import 只能引用同一個 drafts/ 內的檔案", reference=ref)
        target = (scad.parent / ref).resolve()
        if target.parent != scad.parent:
            fail("include/use/import 只能引用同一個 drafts/ 內的檔案", reference=ref)
    return refs


def stl_bbox(path: Path) -> dict | None:
    data = path.read_bytes()
    pts = []
    if data[:5] == b"solid" and b"facet" in data[:400]:
        for m in re.finditer(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", data):
            pts.append(tuple(float(x) for x in m.groups()))
    elif len(data) >= 84:
        n = struct.unpack_from("<I", data, 80)[0]
        for i in range(n):
            off = 84 + i * 50 + 12
            for v in range(3):
                pts.append(struct.unpack_from("<3f", data, off + v * 12))
    if not pts:
        return None
    lo = [min(p[i] for p in pts) for i in range(3)]
    hi = [max(p[i] for p in pts) for i in range(3)]
    vol = 0.0
    for i in range(0, len(pts) - 2, 3):
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = pts[i], pts[i + 1], pts[i + 2]
        vol += (ax * (by * cz - bz * cy) - ay * (bx * cz - bz * cx) + az * (bx * cy - by * cx)) / 6.0
    return {"min": [round(x, 3) for x in lo], "max": [round(x, 3) for x in hi],
            "size_mm": [round(hi[i] - lo[i], 3) for i in range(3)], "triangles": len(pts) // 3,
            "volume_mm3": round(abs(vol), 2)}


def log_run(project: Path, record: dict) -> None:
    logs = project / "logs"
    logs.mkdir(exist_ok=True)
    with open(logs / "openscad.log", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def main() -> None:
    if len(sys.argv) != 2:
        fail("用法：scad_render.py <絕對路徑.scad>")
    openscad = shutil.which("openscad")
    if not openscad:
        fail("找不到 openscad")

    scad, project = check_input(sys.argv[1])
    refs = check_refs(scad)
    out = scad.with_suffix(".stl")
    if out.exists():
        fail("STL 已存在，不覆蓋；請另存新版本的 .scad（例如 v0.2）再輸出", output=str(out))

    start = time.time()
    try:
        proc = subprocess.run(
            [openscad, "-o", str(out), str(scad)],
            cwd=scad.parent, capture_output=True, text=True, timeout=TIMEOUT_SEC,
        )
    except subprocess.TimeoutExpired:
        out.unlink(missing_ok=True)
        fail(f"OpenSCAD 超過 {TIMEOUT_SEC} 秒", input=str(scad))
    elapsed = round(time.time() - start, 2)
    stderr_tail = [l for l in proc.stderr.splitlines() if l.strip()][-15:]
    warnings = [l for l in proc.stderr.splitlines() if "WARNING" in l or "ERROR" in l]

    record = {
        "time": time.strftime("%Y-%m-%d %H:%M:%S"), "input": str(scad), "references": refs,
        "returncode": proc.returncode, "seconds": elapsed, "warnings": warnings,
    }
    if proc.returncode != 0 or not out.exists() or out.stat().st_size == 0:
        out.unlink(missing_ok=True)
        record["ok"] = False
        log_run(project, record)
        fail("OpenSCAD 輸出失敗", returncode=proc.returncode, stderr_tail=stderr_tail)

    record.update({
        "ok": True, "output": str(out), "bytes": out.stat().st_size,
        "sha256": hashlib.sha256(out.read_bytes()).hexdigest(), "bbox": stl_bbox(out),
    })
    log_run(project, record)
    record["note"] = "草稿輸出，非正式製造版本；尺寸未經 FreeCAD 干涉檢查"
    print(json.dumps(record, ensure_ascii=False))


if __name__ == "__main__":
    main()
