"""Third pass: remove the four orphan text layers of unrelated documents.

a.txt / q.txt / y.txt / v.txt are pdftotext output of real TI documents,
but of devices this design does not use:

  a.txt  -> TI SLVU371  TPS54240EVM-605  (2.5-A buck EVM; this design
            uses the TPS63020, and a real TPS63020 datasheet is in the
            folder)
  q.txt  -> TI SLVA692  TPS6505x Design Guide (PMIC not used; its PDF
            twin q.bin was removed in pass 2)
  y.txt  -> TI SLLA355  Ice Buildup Detection (unrelated; PDF twin y.bin
            removed in pass 2)
  v.txt  -> TI SLLA366  Mode Pin Precautions for TPD2S701-Q1/TPD2S703-Q1
            (this design charges with the MCP73831)

Nothing in the project references these four document numbers - a repo
wide search for SLVU371/SLVA692/SLLA355/SLLA366/TPS54240/TPD2S70 finds
only the files themselves and this cleanup script.

Each file is matched against its expected document title before it is
removed, so a file whose content changed is kept.
"""
import json
import os
import re
from pathlib import Path

REPO = Path("/home/alex_chiang/ai-electronics-ms7a37")
DRAFTS = REPO / "projects" / "barcode-scanner-ms7a37" / "01_research" / "drafts"
REPORT = Path(__file__).with_name("fake_pdf_cleanup_pass3_20261226.json")

RULES = {
    "a.txt": (r"SLVU371", "TI TPS54240EVM-605 使用者指南，本專案用 TPS63020"),
    "q.txt": (r"SLVA692", "TI TPS6505x Design Guide，本專案未用此 PMIC"),
    "y.txt": (r"SLLA355", "TI Ice Buildup Detection，與本專案無關"),
    "v.txt": (r"SLLA366", "TI TPD2S701-Q1/TPD2S703-Q1 Mode Pin，本專案用 MCP73831"),
}


def main() -> int:
    report = {"removed": [], "kept": []}
    for name, (pattern, why) in RULES.items():
        p = DRAFTS / name
        if not p.exists():
            continue
        head = p.read_text(encoding="utf-8", errors="replace")[:4000]
        if not re.search(pattern, head):
            report["kept"].append({"file": name, "reason": "內容與預期不符，不刪"})
            print(f"KEEP {name}: 內容與預期不符")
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
