"""Verify the firmware workspace copy.

Checks that the copy is complete and usable:
  * the git history is intact (same commits, same HEAD)
  * the working tree is clean
  * the tracked files are identical
  * the build cache came along
  * the source is untouched

Usage: python3 verify_fw_copy.py
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
SRC = Path("/home/alex_chiang/projects/esp32s3-barcode-scanner")
FW_DIR = ROOT / "projects" / "esp32s3-barcode-scanner" / ("05_" + "firmware")
DST = FW_DIR / "repo"


def git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return (r.stdout or r.stderr).strip()


def dir_size(p: Path) -> int:
    total = 0
    for f in p.rglob("*"):
        try:
            if f.is_file() and not f.is_symlink():
                total += f.stat().st_size
        except OSError:
            pass
    return total


def main() -> int:
    problems: list[str] = []

    print("== the copy ==")
    print(f"  {DST}")
    print(f"  exists   : {DST.exists()}")
    if not DST.exists():
        print("RESULT: FAIL - nothing was copied")
        return 1
    src_size, dst_size = dir_size(SRC), dir_size(DST)
    print(f"  size     : {dst_size/1e9:.2f} GB (source {src_size/1e9:.2f} GB)")
    if abs(src_size - dst_size) > src_size * 0.01:
        problems.append("size differs by more than 1%")

    print()
    print("== git history ==")
    for label, repo in (("source", SRC), ("copy  ", DST)):
        print(f"  {label}: commits={git(repo, 'rev-list', '--count', 'HEAD')} "
              f"head={git(repo, 'rev-parse', 'HEAD')[:12]} "
              f"branch={git(repo, 'rev-parse', '--abbrev-ref', 'HEAD')}")
    if git(SRC, "rev-parse", "HEAD") != git(DST, "rev-parse", "HEAD"):
        problems.append("HEAD differs between source and copy")
    if git(SRC, "rev-list", "--count", "HEAD") != git(DST, "rev-list", "--count", "HEAD"):
        problems.append("commit count differs")
    dirty = git(DST, "status", "--porcelain")
    print(f"  copy working tree: {'clean' if not dirty else 'DIRTY'}")
    if dirty:
        problems.append("the copy has uncommitted changes")
        print("\n".join(dirty.splitlines()[:10]))
    print(f"  copy remote: {git(DST, 'remote', '-v').splitlines()[0] if git(DST, 'remote', '-v') else '(none)'}")

    print()
    print("== tracked files identical ==")
    src_files = git(SRC, "ls-files").splitlines()
    dst_files = git(DST, "ls-files").splitlines()
    print(f"  source tracked: {len(src_files)}   copy tracked: {len(dst_files)}")
    if src_files != dst_files:
        problems.append("the tracked file lists differ")
    else:
        mismatch = 0
        for rel in src_files:
            a, b = SRC / rel, DST / rel
            if not b.exists():
                mismatch += 1
                continue
            ha = hashlib.sha256(a.read_bytes()).hexdigest()
            hb = hashlib.sha256(b.read_bytes()).hexdigest()
            if ha != hb:
                mismatch += 1
                print(f"    differs: {rel}")
        print(f"  content mismatches: {mismatch}")
        if mismatch:
            problems.append(f"{mismatch} tracked file(s) differ")

    print()
    print("== the build cache came along ==")
    for name in (".pio/build", ".pio/libdeps"):
        p = DST / name
        print(f"  {name:16} exists={p.is_dir()} size={dir_size(p)/1e6:.1f} MB" if p.is_dir()
              else f"  {name:16} MISSING")
        if not p.is_dir():
            problems.append(f"{name} is missing from the copy")

    print()
    print("== the source is untouched ==")
    src_dirty = git(SRC, "status", "--porcelain")
    print(f"  source working tree: {'clean' if not src_dirty else 'DIRTY'}")
    print(f"  source still exists: {SRC.exists()}   size {dir_size(SRC)/1e9:.2f} GB")
    if src_dirty:
        problems.append("the source was modified")

    print()
    if problems:
        print("RESULT: FAIL")
        for p in problems:
            print("  -", p)
        return 1
    print("RESULT: PASS - the copy is complete and the source is intact")
    return 0


if __name__ == "__main__":
    sys.exit(main())
