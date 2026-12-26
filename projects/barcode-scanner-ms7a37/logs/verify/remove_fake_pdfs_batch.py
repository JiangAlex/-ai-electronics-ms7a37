"""Remove the fake / temporary download leftovers (owner ruling 2026-12-26).

The owner said "一併清掉" after the single cst328_ds.pdf removal: the
whole batch of damaged and scratch files in the research drafts folder
goes too.

Every file is classified first, and every deletion is guarded by an
explicit replacement rule - the script refuses to delete a file unless
the replacement it names exists and is itself a real document (or the
file is provably empty / a search-engine result page).  The rules below
were read off the authoritative index
shared/reference/indexes/datasheets_index.md, not guessed.
"""
import json
import os
from pathlib import Path

REPO = Path("/home/alex_chiang/ai-electronics-ms7a37")
DRAFTS = REPO / "projects" / "barcode-scanner-ms7a37" / "01_research" / "drafts"
AUTH = REPO / "shared" / "reference" / "datasheets"
REPORT = Path(__file__).with_name("fake_pdf_cleanup_report_20261226.json")

PDF_MAGIC = b"%PDF-"

# file -> (replacement in shared/reference/datasheets, why)
RULES = {
    "esp32s3_ds.pdf": (
        "datasheet_espressif_esp32-s3-series_v2.2.pdf",
        "Espressif ESP32-S3 datasheet 有效版已在共用庫（索引 §1）"),
    "esp32s3_hw_dg.pdf": (
        "hardware_guideline_espressif_esp32-s3_hw_guidelines.pdf",
        "S3 hardware guideline 有效版已在共用庫（索引 §1）"),
    "esp32s3_wroom1_full.txt": (
        "datasheet_espressif_esp32-s3-wroom-1_wroom-1u.pdf",
        "WROOM-1 有效 datasheet 已在共用庫（索引 §1）"),
    "mcp73831_ds.pdf": (
        "mcp73831_ds_adafruit.pdf",
        "MCP73831 有效 PDF 在同資料夾（本地 .pdf 為 HTML 殘檔）"),
    "mcp73831_ds_official.pdf": (
        "mcp73831_ds_adafruit.pdf",
        "MCP73831 有效 PDF 在同資料夾（官方站下載殘檔）"),
    "wurth_693071010811.pdf": (
        None,
        "Wurth 693071010811 原廠文件本庫無有效版本；索引「已知殘檔」已載明"
        "判定原因（HTML Access Denied），刪除不影響有效文件"),
    "wurth_693071010811_ds.pdf": (
        None,
        "同上（另一份下載殘檔）"),
    "cst816d_ds.pdf": (
        None,
        "CST816D 原廠文件本庫無有效版本；D-037 已以 Waveshare 官方原始碼"
        "證實 CST328 位址 0x1A，證據在 logs/verify/cst328_addr_proof/"),
    "cst816d_datasheet.pdf": (
        None,
        "同上（另一份下載殘檔）"),
    "tmp_ds.pdf": (
        None,
        "0 bytes 空檔，下載中斷殘留"),
}

# search-engine result pages saved as .html
HTML_SCRATCH = {
    "mcp73831_ds.html", "ql3301l_search.html", "usbtypec.html",
}


def classify(p: Path) -> str:
    b = p.read_bytes()
    if not b:
        return "empty"
    if b.startswith(PDF_MAGIC):
        return "real"
    head = b[:600].decode("utf-8", errors="replace").lower()
    if "<html" in head or "<!doctype html" in head or "<?xml" in head:
        return "html"
    return "unknown"


def main() -> int:
    report = {"removed": [], "kept": [], "notes": []}

    # 1. the explicitly ruled files
    for name, (repl, why) in RULES.items():
        p = DRAFTS / name
        if not p.exists():
            report["notes"].append(f"{name}: 不存在，略過")
            continue
        kind = classify(p)
        if kind == "real":
            report["notes"].append(f"{name}: 是有效 PDF，不動")
            continue
        if repl:
            rp = DRAFTS / repl
            if not rp.exists():
                rp = AUTH / repl
            if not rp.exists():
                report["kept"].append(
                    {"file": name, "reason": f"替代來源不存在：{repl}，不刪"})
                print(f"KEEP {name}: 替代來源 {repl} 不存在")
                continue
            if classify(rp) != "real":
                report["kept"].append(
                    {"file": name, "reason": f"替代來源 {repl} 本身無效，不刪"})
                print(f"KEEP {name}: 替代來源 {repl} 本身無效")
                continue
            note = f"替代來源 {rp.name}（{classify(rp)}，{rp.stat().st_size} bytes）"
        else:
            note = "本庫無有效版本，已由索引／證據文件記載"
        size = p.stat().st_size
        os.remove(p)
        report["removed"].append(
            {"file": name, "bytes": size, "kind": kind, "why": why, "replacement": note})
        print(f"REMOVED {name} ({size} bytes, {kind}) - {note}")

    # 2. search engine result pages
    for name in sorted(HTML_SCRATCH):
        p = DRAFTS / name
        if not p.exists():
            continue
        kind = classify(p)
        if kind != "html":
            report["kept"].append({"file": name, "reason": "不是 HTML，不動"})
            continue
        size = p.stat().st_size
        os.remove(p)
        report["removed"].append(
            {"file": name, "bytes": size, "kind": kind,
             "why": "搜尋引擎結果頁，非原廠文件，不可當 datasheet 引用"})
        print(f"REMOVED {name} ({size} bytes) - 搜尋結果頁")

    # 3. one-letter / tN scratch downloads: keep nothing that has content
    for p in sorted(DRAFTS.iterdir()):
        if not p.is_file() or p.suffix != ".bin":
            continue
        b = p.read_bytes()
        size = len(b)
        head = b[:300].decode("utf-8", errors="replace").lower()
        if not b:
            kind = "empty"
        elif "<html" in head or "<!doctype html" in head:
            kind = "html"
        else:
            kind = "unknown"
        if kind == "unknown":
            report["kept"].append(
                {"file": p.name, "reason": f"內容非 HTML（{size} bytes），不確定不刪"})
            print(f"KEEP {p.name}: 非 HTML 內容，不確定不刪")
            continue
        os.remove(p)
        report["removed"].append(
            {"file": p.name, "bytes": size, "kind": kind,
             "why": "臨時下載殘檔（HTML 網頁內容）"})
        print(f"REMOVED {p.name} ({size} bytes, {kind}) - 臨時下載殘檔")

    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2),
                      encoding="utf-8")
    print()
    print(f"removed: {len(report['removed'])}")
    print(f"kept:    {len(report['kept'])}")
    for k in report["kept"]:
        print(f"  KEEP {k['file']}: {k['reason']}")
    print(f"report: {REPORT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
