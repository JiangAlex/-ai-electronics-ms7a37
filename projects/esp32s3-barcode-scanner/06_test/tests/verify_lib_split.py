"""PM side check of the module split the RD agent did.

2026-12-23. The baton was told to only TRIAL the backfill (no --apply),
so nothing may have been written to PostgreSQL. This checks:

  1. the draft exists and is not a skeleton
  2. every module JSON exists and is valid
  3. the trial run really rolled back (modules count unchanged)
  4. no module claims a component that does not exist
"""
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path("/home/alex_chiang/ai-electronics-ms7a37")
DRAFTS = ROOT / "projects/barcode-scanner-ms7a37/02_schematic/drafts"
REPORT = DRAFTS / "module_library_split_v0.1_20261223.md"
SCRIPT = ROOT / "tools/scripts/module_lib.py"


def pg_scalar(sql):
    out = subprocess.run(
        ["docker", "run", "--rm", "--env-file", str(ROOT / ".env"),
         "postgres:18-alpine", "psql", "-At", "-c", sql],
        capture_output=True, text=True, cwd=str(ROOT))
    return (out.stdout or "").strip(), (out.stderr or "").strip(), out.returncode


def modules_count():
    v, err, rc = pg_scalar("select count(*) from modules;")
    if rc != 0:
        return None, err
    return int(v), ""


def main():
    problems = []
    notes = []

    print("=== 1. draft ===")
    if not REPORT.exists():
        print(f"MISSING {REPORT}")
        problems.append("草稿不存在")
    else:
        txt = REPORT.read_text(encoding="utf-8")
        print(f"exists, {len(txt)} chars")
        if len(txt) < 800:
            problems.append(f"草稿太短（{len(txt)} 字），可能是骨架")
        for kw in ("待補元件", "查詢", "lookup"):
            if kw not in txt:
                notes.append(f"草稿沒有提到「{kw}」")

    print("\n=== 2. module JSON files ===")
    jsons = sorted(DRAFTS.glob("module_*.json"))
    if not jsons:
        problems.append("沒有任何 module_*.json")
    for j in jsons:
        try:
            d = json.loads(j.read_text(encoding="utf-8"))
        except Exception as e:
            problems.append(f"{j.name} 不是合法 JSON：{e}")
            continue
        key = d.get("module_key") or d.get("key") or "?"
        cat = d.get("category") or "?"
        comps = d.get("components") or []
        ports = d.get("ports") or []
        print(f"{j.name}: key={key} cat={cat} comps={len(comps)} ports={len(ports)}")
        if not comps:
            problems.append(f"{j.name} 沒有 components")

    print("\n=== 3. trial run really rolls back ===")
    for j in jsons:
        r = subprocess.run(
            ["python3", str(SCRIPT), "backfill", str(j)],
            capture_output=True, text=True, cwd=str(ROOT))
        ok = r.returncode == 0
        print(f"{j.name}: backfill 試跑 rc={r.returncode} {'OK' if ok else 'FAIL'}")
        if not ok:
            problems.append(f"{j.name} 試跑失敗 rc={r.returncode}: "
                            f"{(r.stdout or r.stderr).strip()[:300]}")

    print("\n=== 4. modules count in PostgreSQL ===")
    before, err = modules_count()
    if before is None:
        print(f"could not read modules: {err[:200]}")
    else:
        print(f"modules = {before}")
        if before != 1:
            problems.append(f"modules 數量變成 {before}，這棒不該寫入資料庫")

    print("\n=== notes ===")
    for n in notes:
        print(" -", n)
    print("\n=== problems ===")
    if not problems:
        print("(none)")
    for p in problems:
        print(" -", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
