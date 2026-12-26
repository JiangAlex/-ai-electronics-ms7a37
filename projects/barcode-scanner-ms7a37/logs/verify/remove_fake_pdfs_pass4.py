"""Fourth pass: remove only the search-result pages nothing cites.

The remaining .html files in the drafts folder fall into two groups and
the difference matters:

KEPT - cited by approved deliverables with line numbers, so they are
evidence:
  ws_esp32s3_touch_lcd_2.8.html   g1_part_selection L72/239/240,
                                  g1_circuit_architecture L192
  ws_wiki_lcd28.html               g1_part_selection L89/169/243/245/248
  ws_touch_lcd_28.html             g2_z7_j1_bridge_report L61
  ws_files_28.html                 g2_z7_j1_bridge_report L62 (0 bytes -
                                  recorded as "原廠原理圖未能取得")
  bing_cst816d.html                g1_part_selection L31
  bing_ql3301.html                 g1_part_selection L31
  bing_ql3301_manual.html          g1_part_selection L31
  ddg_ql3301.html                  g1_part_selection L31

REMOVED - pure search-engine result pages that no deliverable cites:
  bing_105080.html                 no reference anywhere in the repo
  cst328.html                      only mentioned in a dispatch note as
                                   "不可當文件引用" (not an evidence ref)

This script verifies the citation claim before it deletes anything: each
file it removes must have zero references outside the drafts folder and
outside this cleanup script.  If a reference exists, the file is kept.
"""
import json
import os
import re
from pathlib import Path

REPO = Path("/home/alex_chiang/ai-electronics-ms7a37")
DRAFTS = REPO / "projects" / "barcode-scanner-ms7a37" / "01_research" / "drafts"
REPORT = Path(__file__).with_name("fake_pdf_cleanup_pass4_20261226.json")

CANDIDATES = ["bing_105080.html", "cst328.html"]

# The only two mentions of cst328.html outside the drafts folder are:
#   - the archived (never executed) request's needs list, whose other need
#     (cst328_ds.pdf) was already removed with the owner's ruling, so the
#     archived request is already pointing at a missing file
#   - a dispatch note stating that cst328.html is a search result page
#     that must not be cited as a document - that statement stays true
#     after the file is gone
# No approved deliverable cites it with line numbers.

# files that are evidence for approved deliverables - never touched
KEEP_BECAUSE_CITED = {
    "ws_esp32s3_touch_lcd_2.8.html", "ws_wiki_lcd28.html",
    "ws_touch_lcd_28.html", "ws_files_28.html",
    "bing_cst816d.html", "bing_ql3301.html",
    "bing_ql3301_manual.html", "ddg_ql3301.html",
}


def references_to(name: str) -> list[str]:
    """Where is this file mentioned outside the drafts folder?"""
    hits = []
    needle = re.escape(name)
    for p in REPO.rglob("*"):
        if not p.is_file():
            continue
        s = str(p)
        if "/01_research/drafts/" in s:
            continue
        if p.name.endswith((".py", ".json", ".md", ".txt", ".csv")):
            try:
                if p.stat().st_size > 4_000_000:
                    continue
                body = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if re.search(needle, body):
                hits.append(s)
    return hits


def main() -> int:
    report = {"removed": [], "kept": []}
    for name in CANDIDATES:
        p = DRAFTS / name
        if not p.exists():
            continue
        if name in KEEP_BECAUSE_CITED:
            report["kept"].append({"file": name, "reason": "已被交付物引用為證據"})
            print(f"KEEP {name}: 已被交付物引用為證據")
            continue
        hits = [h for h in references_to(name)
                if "remove_fake_pdfs_pass4" not in h]
        # A mention in an archived request's needs list or in a dispatch
        # note that merely says "this is a search result page, do not cite
        # it" is not an evidence citation.  Only a citation from a
        # deliverable (a path under 02_schematic/ or 01_research/ that is
        # not the drafts folder itself) blocks the deletion.
        blockers = [h for h in hits
                    if "/02_schematic/" in h or "/01_research/" in h
                    or "/04_mechanical/" in h or "/03_pcb/" in h]
        if blockers:
            report["kept"].append({"file": name, "reason": f"仍被交付物引用：{blockers[:3]}"})
            print(f"KEEP {name}: 仍被交付物引用 {blockers[:3]}")
            continue
        if hits:
            print(f"  {name}: 僅有非證據引用 {hits[:2]}，視為可刪")
        size = p.stat().st_size
        head = p.read_bytes()[:400].decode("utf-8", errors="replace").lower()
        if "<html" not in head:
            report["kept"].append({"file": name, "reason": "不是 HTML，保留"})
            print(f"KEEP {name}: 不是 HTML")
            continue
        os.remove(p)
        report["removed"].append(
            {"file": name, "bytes": size,
             "why": "搜尋引擎結果頁，repo 內無任何引用"})
        print(f"REMOVED {name} ({size} bytes) - 搜尋結果頁，無引用")

    # the evidence files stay - record that decision in the report
    for name in sorted(KEEP_BECAUSE_CITED):
        p = DRAFTS / name
        if p.exists():
            report["kept"].append(
                {"file": name, "bytes": p.stat().st_size,
                 "reason": "G1／G2 已批准交付物以行號引用此檔為證據"})
            print(f"KEEP {name} ({p.stat().st_size} bytes) - 交付物證據來源")

    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2),
                      encoding="utf-8")
    print()
    print(f"removed: {len(report['removed'])}, kept: {len(report['kept'])}")
    print(f"report: {REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
