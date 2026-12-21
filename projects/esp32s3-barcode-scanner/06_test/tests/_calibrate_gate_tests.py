"""Negative calibration for the gate-start tests.

Break a check on purpose and confirm the suite catches it. A suite that
only ever passes proves nothing.

Every guard is broken one at a time:

  1. the gate button listener must be bound to the button, not to window
  2. a waiting_owner baton must be answerable by the owner
  3. the front end must show the instruction box for a dead run
  4. an instruction must reach the stage prompt of a stages queue

Run with:
    python3 /home/alex_chiang/ai-electronics-ms7a37/_calibrate_gate_tests.py
"""
import shutil
import subprocess
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
CORE = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "queue_core.py"
WEB = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "web_gui_ms7a37.py"
TESTS = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "tests"

CORE_BAK = CORE.with_suffix(".py.calib-bak")
WEB_BAK = WEB.with_suffix(".py.calib-bak")
shutil.copy2(CORE, CORE_BAK)
shutil.copy2(WEB, WEB_BAK)


def run_suite() -> tuple[str, bool]:
    """Return the last pytest line and whether the suite is clean."""
    r = subprocess.run(["python3", "/usr/bin/pytest", str(TESTS), "-q"],
                       capture_output=True, text=True, cwd=str(ROOT))
    out = r.stdout.strip().splitlines()
    last = out[-1] if out else ""
    clean = "failed" not in last and "error" not in last
    return last, clean


def apply(path: Path, old: str, new: str) -> None:
    orig = path.read_text(encoding="utf-8")
    if old not in orig:
        raise SystemExit(f"calibration patch did not apply to {path.name}: {old[:60]}")
    path.write_text(orig.replace(old, new, 1), encoding="utf-8")


CASES = [
    ("gate listener 綁到 window",
     WEB,
     'querySelectorAll("button[data-start-gate]").forEach(b=>b.addEventListener("click"',
     'querySelectorAll("button[data-start-gate]").forEach(b=>addEventListener("click"'),
    ("waiting_owner 不給指示框",
     CORE,
     'needs_text = st in ("failed", "stuck", "waiting_owner")',
     'needs_text = st in ("failed", "stuck")'),
    ("前端過期分支吃掉指示框",
     WEB,
     "const body=dead&&!inst",
     "const body=dead"),
    ("stages 指示找不到棒次",
     CORE,
     "hit = _instruction_into_stages(rq, baton, text)",
     "hit = False"),
]

results = []
try:
    for label, path, old, new in CASES:
        shutil.copy2(CORE_BAK, CORE)
        shutil.copy2(WEB_BAK, WEB)
        apply(path, old, new)
        last, clean = run_suite()
        failed = not clean
        print(f"壞版（{label}）:")
        print("  ", last)
        print("   有測試失敗 :", failed)
        results.append((label, failed))
finally:
    shutil.copy2(CORE_BAK, CORE)
    shutil.copy2(WEB_BAK, WEB)
    CORE_BAK.unlink(missing_ok=True)
    WEB_BAK.unlink(missing_ok=True)

last, good_ok = run_suite()
print("好版（還原後）:")
print("  ", last)

print()
all_caught = all(f for _, f in results)
for label, f in results:
    print(f"  {label}: {'抓到' if f else '沒抓到'}")
print("RESULT:", "THE SUITE IS TRUSTWORTHY" if (all_caught and good_ok)
      else "THE SUITE IS NOT TRUSTWORTHY")
