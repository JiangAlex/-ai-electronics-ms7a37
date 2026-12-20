#!/usr/bin/env python3
"""PM read-only probe: build the SHA-256 / size table for the global datasheet
library and match each migrated file back to its source file.

Read-only. Does not modify the authority repo.
"""
import hashlib
import json
import os
import subprocess
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
AUTH = Path("/home/alex_chiang/ai-electronics/projects/esp32s3-barcode-scanner")
LIB = ROOT / "shared/reference/datasheets"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def is_pdf(p: Path) -> bool:
    with p.open("rb") as f:
        return f.read(5) == b"%PDF-"


def pdf_tail_ok(p: Path) -> bool:
    """A real PDF ends with %%EOF near the end."""
    size = p.stat().st_size
    with p.open("rb") as f:
        f.seek(max(0, size - 2048))
        return b"%%EOF" in f.read()


# ---- library files -------------------------------------------------
lib = sorted(p for p in LIB.iterdir() if p.is_file())
lib_rows = []
for p in lib:
    lib_rows.append({
        "name": p.name,
        "size": p.stat().st_size,
        "sha256": sha256(p),
        "ext": p.suffix.lower(),
    })

# ---- index by hash across the authority repo -----------------------
src_index = {}
for dirpath, dirnames, filenames in os.walk(AUTH):
    dirnames[:] = [d for d in dirnames if d not in (".git",)]
    for fn in filenames:
        fp = Path(dirpath) / fn
        try:
            if fp.stat().st_size == 0:
                continue
            h = sha256(fp)
        except OSError:
            continue
        src_index.setdefault(h, []).append(str(fp.relative_to(AUTH)))

out = {
    "library_dir": str(LIB),
    "library_file_count": len(lib_rows),
    "library": lib_rows,
    "source_hash_index": {k: v for k, v in sorted(src_index.items())},
}

dest = ROOT / "projects/esp32s3-barcode-scanner/logs/verify/pm_probe/ds_hash_probe.json"
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(f"library files: {len(lib_rows)}")
print(f"distinct source hashes in authority repo: {len(src_index)}")
for r in lib_rows:
    matches = src_index.get(r["sha256"], [])
    tag = "; ".join(matches[:3]) if matches else "<no exact source match>"
    print(f"  {r['name']:<62} {r['size']:>9} {r['sha256'][:16]}  {tag}")
print(f"written: {dest}")
