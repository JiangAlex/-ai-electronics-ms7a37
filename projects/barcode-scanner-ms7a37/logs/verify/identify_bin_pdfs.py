"""Identify the six .bin files that turned out to be real PDFs.

The batch cleanup kept them because they did not look like HTML.  Their
magic bytes say %PDF-1.x, so they are genuine documents that merely carry
a .bin extension.  This script hashes every file in the drafts folder and
in shared/reference/datasheets, and reports which known document each
.bin file duplicates - so the owner can decide whether to rename them
into their proper place or leave them alone.  Nothing is changed here.
"""
import hashlib
from pathlib import Path

REPO = Path("/home/alex_chiang/ai-electronics-ms7a37")
DRAFTS = REPO / "projects" / "barcode-scanner-ms7a37" / "01_research" / "drafts"
AUTH = REPO / "shared" / "reference" / "datasheets"

BINS = ["q.bin", "t2.bin", "ta.bin", "u.bin", "w.bin", "y.bin"]


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    # hash everything that could be the same document
    pool = {}
    for d in (DRAFTS, AUTH):
        for p in sorted(d.rglob("*")):
            if p.is_file() and p.stat().st_size > 1000:
                pool.setdefault(sha(p), []).append(p)

    for name in BINS:
        p = DRAFTS / name
        if not p.exists():
            print(f"{name}: 不存在")
            continue
        d = sha(p)
        same = pool.get(d, [])
        others = [str(x) for x in same if x != p]
        print(f"\n{name} ({p.stat().st_size} bytes)")
        print(f"  sha256 {d}")
        if others:
            for o in others:
                print(f"  = 同一份文件: {o}")
        else:
            print("  = 本機無同 hash 的檔案（獨立內容）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
