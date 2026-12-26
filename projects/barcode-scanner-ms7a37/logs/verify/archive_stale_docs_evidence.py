"""Archive the stale G2 docs-evidence request (owner approved 2026-12-26).

The request ms7a37-g2-docs-evidence-1 was created on 2026-12-24 to pull
datasheet evidence for three G2 questions (Q2-4 / Q2-6 / Q2-9).  It has
never run: no state file, no output file, not in the archive manifest.

Two of its three questions are closed now:
  - Q2-4  -> D-032 (PS/SYNC stays on GND)
  - Q2-9  -> CST328 address is 0x1A, so D-037's conflict condition
             never triggers and D-014 stands
  - Q2-6  -> still open: D-034 authorised a provisional 20-pin J6 and
             asked for the original document afterwards.  The Waveshare
             original documents are on disk.

The owner approved moving the old id to archive/obsolete (not deleting)
and writing a new request for D-034 only.

This script calls the existing archive_queue() so the move is recorded
in the archive manifest the same way every other move was.
"""
import json
import sys
from pathlib import Path

REPO = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(REPO / "projects" / "esp32s3-barcode-scanner" / "06_test"))

import queue_core as qc  # noqa: E402

OLD_ID = "ms7a37-g2-docs-evidence-1"
REASON = (
    "2026-12-26 老闆裁示：此 request 從未執行（無 state、無產出），"
    "原定服務之三題中 Q2-4 已由 D-032 裁示、Q2-9 已收斂為位址 0x1A，"
    "僅 Q2-6／D-034 仍未收斂且已改由新 request 處理 → 本 id 過時，"
    "搬 archive/obsolete 保留稽核，不刪除"
)


def main() -> int:
    live = qc.REQUESTS_DIR / f"{OLD_ID}.json"
    print(f"live request exists before move: {live.exists()}")
    if not live.exists():
        print("FAIL: nothing to archive")
        return 1

    rec = qc.archive_queue(OLD_ID, REASON, category="obsolete")
    print(json.dumps(rec, ensure_ascii=False, indent=2))

    after = qc.request_path(OLD_ID)
    print(f"resolved request path after move: {after}")
    print(f"still live? {after == live}")

    man = qc.archive_manifest()
    print(f"in manifest: {OLD_ID in man}")
    print(f"manifest entries: {len(man)}")

    archived_dir = qc.archive_queue_dir(OLD_ID, "obsolete")
    print(f"archive dir exists: {archived_dir.is_dir()}")
    for p in sorted(archived_dir.rglob("*")):
        print("  ", p.relative_to(archived_dir))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
