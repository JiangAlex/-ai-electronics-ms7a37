#!/usr/bin/env python3
"""sch_export_png.py — high-resolution PNG of the schematic pages, for the G2 full-page review.

2026-12-16 (Redmine #155): the snap.js screenshot is too small to read designators and values.
EasyEDA's own PNG export (sch_ManufactureData.getPngFile, up to 4096 px wide) is readable.

Usage:
  python3 tools/scripts/sch_export_png.py --session <sid> --project esp32s3-barcode-scanner
          [--page Z5] [--width 3600] [--tiles 1|2|3]

  --page   only keep pages whose name contains this text (e.g. Z5, Z7_Touch); default all pages
  --tiles  also cut each page into N×N overlapping tiles (for vision_analyze, one tile at a time)

Output: projects/<project>/02_schematic/drafts/hd/<YYYYMMDD>/<page>.png (+ <page>_r<row>c<col>.png)
Prints one JSON line: {"ok": true, "files": [...]}.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import io
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sch_draw import ROOT, SID_RE, fail, invoke, out, preflight  # noqa: E402

NAME_RE = re.compile(r"SCH_[^_]+_\d+-(.+)_\d{4}-\d{2}-\d{2}\.png$")
PROJ_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
PAGE_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
OVERLAP = 60
MIN_BYTES = 2000          # an empty page exports as a tiny blank PNG


def page_name(member: str) -> str:
    base = member.rsplit("/", 1)[-1]
    m = NAME_RE.search(base)
    name = m.group(1) if m else base[:-4]
    return re.sub(r"[^A-Za-z0-9_.-]", "_", name)


def tiles(png: Path, n: int) -> list[Path]:
    from PIL import Image
    im = Image.open(png)
    w, h = im.size
    tw, th = w // n, h // n
    res = []
    for r in range(n):
        for c in range(n):
            box = (max(0, c * tw - OVERLAP), max(0, r * th - OVERLAP),
                   min(w, (c + 1) * tw + OVERLAP), min(h, (r + 1) * th + OVERLAP))
            p = png.with_name(f"{png.stem}_r{r + 1}c{c + 1}.png")
            im.crop(box).save(p)
            res.append(p)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", required=True)
    ap.add_argument("--project", required=True)
    ap.add_argument("--page", help="keep only pages whose name contains this")
    ap.add_argument("--width", type=int, default=3600)
    ap.add_argument("--tiles", type=int, default=1, choices=(1, 2, 3))
    a = ap.parse_args()
    if not SID_RE.match(a.session):
        fail("--session 要是 EasyEDA open 回傳的 sessionId")
    if not PROJ_RE.match(a.project) or not (ROOT / "projects" / a.project).is_dir():
        fail(f"找不到專案 projects/{a.project}")
    if a.page and not PAGE_RE.match(a.page):
        fail("--page 只能是頁名的一部分，例如 Z5 或 Z7_Touch")
    if not 800 <= a.width <= 4096:
        fail("--width 要在 800–4096 之間")
    preflight(a.session)
    v = invoke(a.session, "export_png.js", {"width": a.width})
    try:
        data = base64.b64decode(v["b64"])
    except Exception as e:  # noqa: BLE001
        fail(f"PNG 資料解碼失敗：{e}")
    dest = ROOT / "projects" / a.project / "02_schematic" / "drafts" / "hd" / dt.date.today().strftime("%Y%m%d")
    dest.mkdir(parents=True, exist_ok=True)
    pages = []
    if data[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for m in z.namelist():
                if m.lower().endswith(".png"):
                    pages.append((page_name(m), z.read(m)))
    elif data[:8] == b"\x89PNG\r\n\x1a\n":
        pages.append((page_name(v.get("name") or "schematic.png"), data))
    else:
        fail("EasyEDA 回傳的不是 zip 或 PNG", type=v.get("type"), size=v.get("size"))
    files, skipped = [], []
    for name, blob in pages:
        if a.page and a.page.lower() not in name.lower():
            continue
        if len(blob) < MIN_BYTES:
            skipped.append(name)
            continue
        p = dest / f"{name}.png"
        p.write_bytes(blob)
        files.append(str(p.relative_to(ROOT)))
        if a.tiles > 1:
            files += [str(t.relative_to(ROOT)) for t in tiles(p, a.tiles)]
    if not files:
        fail("沒有匯出任何頁面", pages=[n for n, _ in pages], skipped_empty=skipped)
    out({"ok": True, "width": a.width, "files": files, "skipped_empty": skipped,
         "note": "用 vision_analyze 逐張核對位號／料號／阻值；--tiles 2 或 3 可再放大"})


if __name__ == "__main__":
    main()
