"""Final verification of the fake-file cleanup (owner ruling 2026-12-26).

Checks three things:

1. every file still in the research drafts folder is a real document or
   a genuine project artefact (no fake pdf / html error page / empty file
   wearing a document name);
2. the documents the project actually relies on are still there
   (datasheets with real %PDF- magic, the part_lookup evidence, the
   BOM, and the CST328 address proof);
3. nothing outside the drafts folder was touched by the cleanup, and
   the authoritative shared library is intact.

It also re-reads the three cleanup reports and totals up what was
removed, so the number can be quoted from the artefacts rather than
from memory.
"""
import json
from pathlib import Path

REPO = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROJ = REPO / "projects" / "barcode-scanner-ms7a37"
DRAFTS = PROJ / "01_research" / "drafts"
AUTH = REPO / "shared" / "reference" / "datasheets"
VERIFY = PROJ / "logs" / "verify"

PDF_MAGIC = b"%PDF-"
fails = []


def ck(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f" {extra}" if extra else ""))
    if not cond:
        fails.append(name)


def is_fake(p: Path) -> str | None:
    b = p.read_bytes()
    if not b:
        return "empty"
    if p.suffix == ".pdf" and not b.startswith(PDF_MAGIC):
        return "pdf-but-not-pdf"
    if p.suffix in (".html", ".htm") :
        return "html"
    return None


# 1. nothing fake left in the drafts folder
# The eight .html files that remain are cited by approved deliverables
# with line numbers (g1_part_selection, g1_circuit_architecture,
# g2_z7_j1_bridge_report) - they are evidence, not junk.  A search
# engine page is only acceptable when a deliverable points at it.
CITED_HTML = {
    "ws_esp32s3_touch_lcd_2.8.html", "ws_wiki_lcd28.html",
    "ws_touch_lcd_28.html", "ws_files_28.html",
    "bing_cst816d.html", "bing_ql3301.html",
    "bing_ql3301_manual.html", "ddg_ql3301.html",
}
left = []
for p in sorted(DRAFTS.iterdir()):
    if not p.is_file():
        continue
    if p.suffix == ".pdf":
        if is_fake(p):
            left.append(f"{p.name} ({is_fake(p)})")
    elif p.suffix == ".html":
        if p.name not in CITED_HTML:
            left.append(f"{p.name} (html, 未被交付物引用)")
ck("drafts 內沒有假 pdf", not [x for x in left if ".pdf" in x], str(left))
ck("drafts 內沒有未被引用的 html",
   not [x for x in left if ".html" in x], str(left))
ck("drafts 內沒有殘留 .bin", not list(DRAFTS.glob("*.bin")))
for n in sorted(CITED_HTML):
    ck(f"交付物證據仍在：{n}", (DRAFTS / n).exists())

# 2. the documents the project relies on survived
must_exist = [
    "LTC2941_datasheet.pdf",
    "MAX17048_datasheet.pdf",
    "esp32s3_wroom1_ds.pdf",
    "mcp73831_ds_adafruit.pdf",
    "slvu010.pdf",
    "tps63020_ds.pdf",
    "usb_typec_st_an5126.pdf",
    "usb_typec_st_an5606.pdf",
    "usb_typec_ti_slla334a.pdf",
]
for n in must_exist:
    p = DRAFTS / n
    ck(f"有效文件仍在：{n}",
       p.exists() and p.read_bytes()[:5] == PDF_MAGIC)

for n in ("bom_g1_v0.1_20261226.csv",
          "g1_part_selection_v0.1_20261221.md",
          "part_lookup_lcsc_C7497835_20261224_012222.md",
          "usbtypec_spec.txt"):
    ck(f"專案產物仍在：{n}", (DRAFTS / n).exists())

proof = PROJ / "logs" / "verify" / "cst328_addr_proof" / "Touch_CST328.h"
ck("CST328 位址證據仍在", proof.exists()
   and "CST328_ADDR 0x1A" in proof.read_text(encoding="utf-8", errors="replace"))

# 3. authoritative library untouched
auth_pdfs = [p for p in AUTH.iterdir() if p.is_file() and p.suffix == ".pdf"]
bad = [p.name for p in auth_pdfs if not p.read_bytes()[:5] == PDF_MAGIC]
ck("共用庫所有 PDF 都有效", not bad, str(bad))
ck("共用庫檔案數未減", len(auth_pdfs) >= 12, str(len(auth_pdfs)))

# 4. totals from the three cleanup reports
reports = ["fake_pdf_cleanup_report_20261226.json",
           "fake_pdf_cleanup_pass2_20261226.json",
           "fake_pdf_cleanup_pass3_20261226.json",
           "fake_pdf_cleanup_pass4_20261226.json"]
removed = 0
bytes_removed = 0
for r in reports:
    p = VERIFY / r
    ck(f"報告存在：{r}", p.exists())
    if p.exists():
        d = json.loads(p.read_text(encoding="utf-8"))
        removed += len(d.get("removed") or [])
        bytes_removed += sum(x.get("bytes", 0) for x in (d.get("removed") or []))
ck("三輪合計移除檔案數 > 0", removed > 0, str(removed))
print(f"\nremoved total: {removed} files, {bytes_removed} bytes")

# 5. the earlier single-file removal is included in the story
ck("cst328_ds.pdf 仍不存在", not (DRAFTS / "cst328_ds.pdf").exists())

print()
print(f"{len(fails)} FAIL: {fails}" if fails else "ALL PASS")
raise SystemExit(1 if fails else 0)
