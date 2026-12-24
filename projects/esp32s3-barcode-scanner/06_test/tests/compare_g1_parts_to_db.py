"""Compare the ms7a37 G1 part choices against the metadata component library.

Read-only. Prints, for every part the G1 selection document names with an LCSC
code, whether that code exists in the shared component library (PostgreSQL
`components.supplier_part_code`) and what the library has instead.
"""
import json
import subprocess
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
G1 = ROOT / "projects/barcode-scanner-ms7a37/01_research/drafts/g1_part_selection_v0.1_20261221.md"

SQL = ("select coalesce(supplier_part_code,'')||' | '||coalesce(mpn,'')||' | '||"
       "coalesce(value,'')||' | '||coalesce(package,'') from components order by id;")


def db_rows():
    r = subprocess.run(
        ["docker", "run", "--rm", "-i", "--env-file", str(ROOT / ".env"),
         "postgres:18-alpine", "psql", "-v", "ON_ERROR_STOP=1", "-At", "-c", SQL],
        capture_output=True, text=True, timeout=180)
    if r.returncode != 0:
        raise SystemExit(r.stderr)
    rows = []
    for line in r.stdout.splitlines():
        p = line.split(" | ")
        if len(p) == 4:
            rows.append(p)
    return rows


def main():
    rows = db_rows()
    by_code = {r[0]: r for r in rows}
    text = G1.read_text(encoding="utf-8")
    # every "C####" that sits in the same table cell as an mpn-ish token
    import re
    codes = sorted(set(re.findall(r"C\d{4,}", text)))
    print(f"G1 文件提到 {len(codes)} 個 LCSC 碼；資料庫有 {len(rows)} 筆元件\n")
    missing = []
    for c in codes:
        if c in by_code:
            r = by_code[c]
            print(f"[在] {c:12} {r[1]:32} {r[2]:8} {r[3]}")
        else:
            missing.append(c)
    print(f"\n不在資料庫的 {len(missing)} 個：")
    for c in missing:
        print(f"  [缺] {c}")


if __name__ == "__main__":
    main()
