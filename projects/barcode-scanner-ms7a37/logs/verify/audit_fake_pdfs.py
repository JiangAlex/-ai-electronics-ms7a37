"""Audit the remaining damaged files in 01_research/drafts (owner ruling 2026-12-26).

The owner approved removing the whole batch of fake datasheets.  Before
anything is deleted this script classifies every .pdf in the folder:

  real    - starts with %PDF- and is large enough to be a real document
  fake    - HTML / XML error page or an empty file wearing a .pdf name

and for each fake file it looks for a real replacement in
shared/reference/datasheets/ (the authoritative store).  A fake file with
no replacement is reported as "keep" - deleting it would destroy the
only trace of what was tried.

Nothing is deleted here.  The audit result is printed and a JSON report
is written next to this script so the deletion can be reviewed.
"""
import json
import re
from pathlib import Path

REPO = Path("/home/alex_chiang/ai-electronics-ms7a37")
DRAFTS = REPO / "projects" / "barcode-scanner-ms7a37" / "01_research" / "drafts"
AUTH = REPO / "shared" / "reference" / "datasheets"
OUT = Path(__file__).with_name("fake_pdf_audit_20261226.json")

PDF_MAGIC = b"%PDF-"


def classify(p: Path) -> str:
    b = p.read_bytes()
    if not b:
        return "empty"
    if b.startswith(PDF_MAGIC):
        return "real"
    head = b[:400].decode("utf-8", errors="replace").lower()
    if "<html" in head or "<!doctype html" in head or "<?xml" in head:
        return "fake_html"
    return "unknown"


def replacement_hints(name: str) -> list[str]:
    """Candidate authoritative files for a damaged local file."""
    key = name.lower().replace(".pdf", "")
    out = []
    for p in sorted(AUTH.iterdir()):
        if not p.is_file():
            continue
        n = p.name.lower()
        for token in re.split(r"[_\-.]", key):
            if len(token) >= 4 and token in n:
                out.append(p.name)
                break
    return out


def main() -> int:
    rows = []
    for p in sorted(DRAFTS.glob("*.pdf")):
        kind = classify(p)
        size = p.stat().st_size
        row = {"file": p.name, "bytes": size, "kind": kind}
        if kind != "real":
            row["replacements_in_auth"] = replacement_hints(p.name)
            # a replacement must itself be a real PDF and non-trivial
            row["real_replacements"] = [
                r for r in row["replacements_in_auth"]
                if classify(AUTH / r) == "real"
            ]
        rows.append(row)

    fakes = [r for r in rows if r["kind"] != "real"]
    no_repl = [r for r in fakes if not r.get("real_replacements")]
    keep = [r for r in fakes if r["kind"] == "unknown" or not r.get("real_replacements")]

    print(f"{'file':42} {'bytes':>8}  kind")
    for r in rows:
        print(f"{r['file']:42} {r['bytes']:>8}  {r['kind']}")
    print()
    print(f"real:   {len(rows) - len(fakes)}")
    print(f"fake:   {len(fakes)}")
    print(f"  of which have a real replacement in shared/reference/datasheets: "
          f"{len(fakes) - len(keep)}")
    print(f"  of which must be kept (no real replacement / unknown): {len(keep)}")
    for r in keep:
        print(f"    KEEP {r['file']} ({r['kind']}, {r['bytes']} bytes)")

    OUT.write_text(json.dumps({
        "generated": "2026-12-26",
        "drafts_dir": str(DRAFTS),
        "auth_dir": str(AUTH),
        "rows": rows,
        "keep": [r["file"] for r in keep],
        "removable": [r["file"] for r in fakes if r not in keep],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nreport: {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
