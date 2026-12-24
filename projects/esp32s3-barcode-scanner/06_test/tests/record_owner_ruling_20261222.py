"""Record the owner's ruling of 2026-12-22.

2026-12-22 (owner): "MAX17048 的 TDFN-EP 封裝為 8 腳位超薄雙排
無引腳封裝（8-Lead TDFN-EP，尺寸 2.0mm × 2.0mm × 0.75mm，
腳距 0.5mm）"

The ruling goes into DECISIONS.md as D-024 (a fact, not a choice) and
into logs/owner_rulings.jsonl, so that a dispatch written afterwards
carries it to the agent that does the work.

The timestamp has to be real, so it is written through the helper
rather than by hand.
"""
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

TEXT = ("MAX17048 的 TDFN-EP 封裝為 8 腳位超薄雙排無引腳封裝"
        "（8-Lead TDFN-EP，尺寸 2.0mm × 2.0mm × 0.75mm，腳距 0.5mm）。"
        "已登錄為 D-024（事實確認）；封裝是否為 D-017 手焊友善封裝限制之例外，"
        "仍待 G1 查證後由老闆裁示。")

rec = qc.append_owner_ruling("barcode-scanner-ms7a37", TEXT, kind="fact")
print("recorded:", rec["date"], rec["kind"], len(rec["text"]), "chars")
print("path:", qc.owner_rulings_path("barcode-scanner-ms7a37"))
for r in qc.owner_rulings("barcode-scanner-ms7a37"):
    print("  -", r["date"], r["text"][:80])
