"""Bad-version calibration for verify_gates_rule_update.py.

A verifier that only ever sees the good version proves nothing.  Each
case below breaks one thing and must be caught.  The good version must
pass.

Cases
  1. good                      -> must pass
  2. stale rule still present  -> must fail (舊規則已移除)
  3. new rule missing          -> must fail (新規則：G0～G5 由 PM 批准)
  4. PM-may-approve-G6 wording -> must fail (G6 僅老闆 / PM 不得批 G6)
  5. --force allowed           -> must fail (不得 --force)
  6. a gate row has 9 columns  -> must fail (8 欄)
  7. a gate state changed      -> must fail (狀態未變)
  8. approver changed          -> must fail (批准人未變)
  9. date changed              -> must fail (批准日期未變)
 10. open items changed        -> must fail (待確認事項未變)
 11. revoke rule dropped       -> must fail (revoke 僅老闆)
 12. jsonl audit dropped       -> must fail (jsonl 稽核)
 13. show-before-approve dropped-> must fail (先跑 show)
 14. G6 recorded as approved   -> must fail (G6 未被批准)

Every case works on a copy of the repo tree, never on the live files.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path("/home/alex_chiang/ai-electronics-ms7a37")
VERIFY = REPO / "projects" / "barcode-scanner-ms7a37" / "logs" / "verify"
VERIFIER = VERIFY / "verify_gates_rule_update.py"
BAK = REPO / "projects" / "barcode-scanner-ms7a37" / "logs" / "bak"

REL = "projects/barcode-scanner-ms7a37/GATES.md"


def make_tree(tmp: Path) -> Path:
    """Copy just enough of the tree for the verifier to run."""
    root = tmp / "repo"
    for rel in [REL,
                "projects/esp32s3-barcode-scanner/GATES.md",
                "projects/PROJECT_TEMPLATE/GATES.md",
                "projects/barcode-scanner-ms7a37/logs/gate_approvals.jsonl",
                "tools/scripts/gate_approve.py"]:
        dst = root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO / rel, dst)
    bdst = root / "projects/barcode-scanner-ms7a37/logs/bak"
    bdst.mkdir(parents=True, exist_ok=True)
    for b in BAK.glob("GATES_*before_rule_update_20261226.md"):
        shutil.copy2(b, bdst / b.name)
    # the verifier uses absolute paths - rewrite them to the temp root
    v = root / "verify_gates_rule_update.py"
    body = VERIFIER.read_text(encoding="utf-8")
    body = body.replace(str(REPO), str(root))
    v.write_text(body, encoding="utf-8")
    return root


def run(root: Path) -> tuple[int, str]:
    p = subprocess.run([sys.executable, str(root / "verify_gates_rule_update.py")],
                       capture_output=True, text=True, timeout=120)
    return p.returncode, p.stdout + p.stderr


def edit(path: Path, old: str, new: str, count: int = 1) -> None:
    t = path.read_text(encoding="utf-8")
    assert old in t, f"pattern not found in {path}: {old[:40]}"
    path.write_text(t.replace(old, new, count), encoding="utf-8")


CASES = []


def case(name, expect_fail, fn):
    CASES.append((name, expect_fail, fn))


def c_stale(root):
    edit(root / REL, "> - **G0～G5 由 PM 批准**",
         "> - 狀態欄位只能由老闆本人批准")


def c_new_missing(root):
    edit(root / REL, "> - **G0～G5 由 PM 批准**", "> - 審核規則")


def c_pm_g6(root):
    edit(root / REL, "**G6（花錢下單）只能由老闆批准**",
         "**G0～G6 由 PM 批准**")


def c_force(root):
    edit(root / REL, "不得使用 `--force`", "必要時可使用 `--force`")


def c_cols(root):
    p = root / REL
    t = p.read_text(encoding="utf-8")
    t = t.replace("| G6 | 使用者最終批准 | 不可送交製造 | 待批准 | | | | |",
                  "| G6 | 使用者最終批准 | 不可送交製造 | 待批准 | | | | | |")
    p.write_text(t, encoding="utf-8")


def c_state(root):
    edit(root / REL, "| G4 | 機殼、PCB 干涉、公差 | 不可輸出正式機構版本 | 已批准 |",
         "| G4 | 機殼、PCB 干涉、公差 | 不可輸出正式機構版本 | 待批准 |")


def c_approver(root):
    edit(root / REL, "| G3 | PCB Layout、DRC、RF / Power 審查 | 不可輸出正式 Gerber | 已批准 | PM（ms7a37-pm） |",
         "| G3 | PCB Layout、DRC、RF / Power 審查 | 不可輸出正式 Gerber | 已批准 | Alex Chiang |")


def c_date(root):
    edit(root / REL, "| G2 | Schematic、Datasheet、ERC | 不可進入 PCB Release | 已批准 | PM（ms7a37-pm） | 2026-12-24 |",
         "| G2 | Schematic、Datasheet、ERC | 不可進入 PCB Release | 已批准 | PM（ms7a37-pm） | 2026-12-25 |")


def c_open(root):
    # put a marker into the last cell (待確認事項) of the G1 row
    p = root / REL
    lines = p.read_text(encoding="utf-8").splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("| G1 |"):
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            cells[7] = "壞版：待確認事項被動過"
            lines[i] = "| " + " | ".join(cells) + " |"
            break
    else:
        raise AssertionError("G1 row not found")
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")


def c_revoke(root):
    edit(root / REL, "> - **撤銷批准（revoke）只能由老闆執行**（G0～G5 也不例外）。",
         "> - 撤銷批准由 PM 執行。")


def c_jsonl(root):
    edit(root / REL, "寫入 `logs/gate_approvals.jsonl`", "寫入某處")


def c_show(root):
    edit(root / REL, "只有在顯示「✓ 可以批准」時", "直接執行即可")


def c_g6_approved(root):
    p = root / "projects/barcode-scanner-ms7a37/logs/gate_approvals.jsonl"
    lines = p.read_text(encoding="utf-8").splitlines()
    lines.append(json.dumps({
        "time": "2026-12-27T00:00:00", "action": "approve",
        "project": "barcode-scanner-ms7a37", "gate": "G6",
        "by": "PM（ms7a37-pm）", "via": "pm"}, ensure_ascii=False))
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")


case("good", False, lambda root: None)
case("stale rule present", True, c_stale)
case("new rule missing", True, c_new_missing)
case("PM may approve G6", True, c_pm_g6)
case("--force allowed", True, c_force)
case("gate row 9 columns", True, c_cols)
case("gate state changed", True, c_state)
case("approver changed", True, c_approver)
case("date changed", True, c_date)
case("open items changed", True, c_open)
case("revoke rule dropped", True, c_revoke)
case("jsonl audit dropped", True, c_jsonl)
case("show-before-approve dropped", True, c_show)
case("G6 recorded approved", True, c_g6_approved)


def main() -> int:
    bad = []
    for name, expect_fail, fn in CASES:
        with tempfile.TemporaryDirectory() as td:
            root = make_tree(Path(td) / "x")
            fn(root)
            rc, out = run(root)
            caught = (rc != 0)
            ok = caught == expect_fail
            print(f"{'OK  ' if ok else 'BAD '} {name}: "
                  f"rc={rc} expect_fail={expect_fail} -> {'擋下' if caught else '放行'}")
            if not ok:
                bad.append(name)
                print(out[-1500:])
    print()
    print(f"{len(bad)} BAD: {bad}" if bad else
          f"ALL PASS ({len(CASES)} 個案例，含好版)")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
