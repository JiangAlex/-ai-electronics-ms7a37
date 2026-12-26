"""Remove the fake cst328_ds.pdf (owner approved 2026-12-26).

01_research/drafts/cst328_ds.pdf is 138 bytes of nginx "404 Not Found"
HTML wearing a .pdf extension.  It is not a datasheet.  The real evidence
for the CST328 I2C address (0x1A) was collected on 2026-12-24 and lives
in logs/verify/cst328_addr_proof/Touch_CST328.h - this script checks that
copy still exists and still carries the address before removing the bad
file, so the removal can never destroy the only proof.

Nothing else in 01_research/drafts is touched: the owner approved this
one file only.  The other damaged files in that folder (all of them
already excluded by .gitignore lines 95-97) are listed for the report.
"""
import os
from pathlib import Path

BASE = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37")
BAD = BASE / "01_research" / "drafts" / "cst328_ds.pdf"
PROOF = BASE / "logs" / "verify" / "cst328_addr_proof" / "Touch_CST328.h"
PROOF2 = BASE / "logs" / "verify" / "cst328_addr_proof" / "Touch_CST328_i2c_usage.txt"
EVIDENCE_DOC = BASE / "logs" / "verify" / "cst328_i2c_address_evidence_20261224.md"


def main() -> int:
    ok = True

    for p in (PROOF, PROOF2, EVIDENCE_DOC):
        if not p.exists():
            print(f"FAIL: proof missing -> {p}")
            ok = False
    if ok:
        text = PROOF.read_text(encoding="utf-8", errors="replace")
        if "CST328_ADDR 0x1A" not in text:
            print("FAIL: proof does not carry CST328_ADDR 0x1A")
            ok = False
        else:
            print("PASS: proof copy still carries CST328_ADDR 0x1A")
            print("PASS: evidence doc present",
                  EVIDENCE_DOC.stat().st_size, "bytes")

    if not ok:
        return 1

    if not BAD.exists():
        print("note: bad file already gone")
        return 0

    size = BAD.stat().st_size
    head = BAD.read_bytes()[:40].decode("utf-8", errors="replace")
    print(f"removing: {BAD} ({size} bytes)")
    print(f"content head: {head!r}")
    os.remove(BAD)
    print(f"exists after removal: {BAD.exists()}")
    print("PASS: removed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
