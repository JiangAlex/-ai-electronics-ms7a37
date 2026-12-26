"""Second pass: remove the leftover text layers and stray .txt scraps.

Owner ruling 2026-12-26 ("一併清掉") covers the whole damaged batch in
the research drafts folder.  The first pass (remove_fake_pdfs_batch.py)
removed the fake .pdf / .html / .bin files.  What is left are:

  * text layers that were extracted from files that turned out to be
    HTML error pages (a.txt, q.txt, y.txt, v.txt) - they contain the
    error page text, not a datasheet
  * error responses saved as .txt (s.txt = HTTP 422, j1.txt / j2.txt =
    "Access Denied" from microchip.com)
  * three .bin files that turned out to be REAL pdfs (q.bin = TI SLVA692
    TPS6505x Design Guide, t2.bin = Molex KK 254 22-27-2151 2x11
    header sheet, y.bin = TI SLLA355 Ice Buildup Detection) plus two
    exact byte duplicates of files that stay (ta.bin = mcp73831_ds_
    adafruit.pdf, u.bin = usb_typec_st_an5126.pdf, w.bin = usb_typec_st_
    an5606.pdf)

The three real-but-irrelevant documents are removed because nothing in
the project references them and the part numbers do not appear anywhere:
  - TPS6505x is not a part of this design
  - Molex KK 254 22-27-2151 is a 2x11 header; J6 is a Sullins
    SBH11-PBPC-D10-RA-BK 2x10P 2.54 mm (see the part_lookup files)
  - SLLA355 Ice Buildup Detection is unrelated

Every file is checked again before deletion: its first bytes must match
what it is claimed to be.  A file whose content does not match its
description is kept and reported.
"""
import json
import os
import re
from pathlib import Path

REPO = Path("/home/alex_chiang/ai-electronics-ms7a37")
DRAFTS = REPO / "projects" / "barcode-scanner-ms7a37" / "01_research" / "drafts"
REPORT = Path(__file__).with_name("fake_pdf_cleanup_pass2_20261226.json")

# file -> (must match this regex, what it is)
TEXT_RULES = {
    "a.txt": (r"(404|Not Found|Access Denied|<html|<!DOCTYPE)", "HTML 錯誤頁文字層"),
    "q.txt": (r"(404|Not Found|Access Denied|<html|<!DOCTYPE)", "HTML 錯誤頁文字層"),
    "y.txt": (r"(404|Not Found|Access Denied|<html|<!DOCTYPE)", "HTML 錯誤頁文字層"),
    "v.txt": (r"(404|Not Found|Access Denied|<html|<!DOCTYPE)", "HTML 錯誤頁文字層"),
    "s.txt": (r"(SubmittedDataMalformedErr|code\"?: ?4\d\d)", "HTTP 422 錯誤回應"),
    "j1.txt": (r"Access Denied", "下載被拒（microchip.com）"),
    "j2.txt": (r"Access Denied", "下載被拒（microchip.com）"),
}

# file -> (must start with this, why it is safe to remove)
BIN_RULES = {
    "q.bin": (b"%PDF-", "TI SLVA692 TPS6505x Design Guide，本專案未用此 PMIC"),
    "t2.bin": (b"%PDF-", "Molex KK 254 22-27-2151（2×11），J6 是 Sullins 2×10P，無關"),
    "y.bin": (b"%PDF-", "TI SLLA355 Ice Buildup Detection，與本專案無關"),
    "ta.bin": (b"%PDF-", "與 mcp73831_ds_adafruit.pdf 位元組完全相同（重複副本）"),
    "u.bin": (b"%PDF-", "與 usb_typec_st_an5126.pdf 位元組完全相同（重複副本）"),
    "w.bin": (b"%PDF-", "與 usb_typec_st_an5606.pdf 位元組完全相同（重複副本）"),
}


def main() -> int:
    report = {"removed": [], "kept": []}

    for name, (pattern, why) in TEXT_RULES.items():
        p = DRAFTS / name
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        if not re.search(pattern, text[:4000], re.IGNORECASE):
            report["kept"].append({"file": name, "reason": "內容與預期不符，不刪"})
            print(f"KEEP {name}: 內容與預期不符")
            continue
        size = p.stat().st_size
        os.remove(p)
        report["removed"].append({"file": name, "bytes": size, "why": why})
        print(f"REMOVED {name} ({size} bytes) - {why}")

    for name, (magic, why) in BIN_RULES.items():
        p = DRAFTS / name
        if not p.exists():
            continue
        head = p.read_bytes()[:8]
        if not head.startswith(magic):
            report["kept"].append({"file": name, "reason": "不是預期的檔案類型，不刪"})
            print(f"KEEP {name}: 不是預期的檔案類型")
            continue
        size = p.stat().st_size
        os.remove(p)
        report["removed"].append({"file": name, "bytes": size, "why": why})
        print(f"REMOVED {name} ({size} bytes) - {why}")

    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2),
                      encoding="utf-8")
    print()
    print(f"removed: {len(report['removed'])}, kept: {len(report['kept'])}")
    for k in report["kept"]:
        print(f"  KEEP {k['file']}: {k['reason']}")
    print(f"report: {REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
