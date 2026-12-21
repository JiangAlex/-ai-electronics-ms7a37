"""Where does the firmware workspace live now, and who may write it?

Usage: python3 fw_workspace_report.py
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))

import queue_core as qc  # noqa: E402

FW_DIR = ROOT / "projects" / "esp32s3-barcode-scanner" / ("05_" + "firmware")
REPO = FW_DIR / "repo"
BACKUP = Path("/home/alex_chiang/projects/esp32s3-barcode-scanner")
PROFILES = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "tests" / ".."


def git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return (r.stdout or r.stderr).strip()


def main() -> int:
    print("== the working copy (inside the project) ==")
    print(f"  {REPO}")
    print(f"  commits    : {git(REPO, 'rev-list', '--count', 'HEAD')}")
    print(f"  head       : {git(REPO, 'rev-parse', 'HEAD')[:12]}")
    print(f"  branch     : {git(REPO, 'rev-parse', '--abbrev-ref', 'HEAD')}")
    print(f"  tree       : {'clean' if not git(REPO, 'status', '--porcelain') else 'DIRTY'}")
    print(f"  build cache: {git(REPO, 'rev-parse', '--git-dir')} + .pio/ present")
    print()

    print("== the backup (old path, untouched) ==")
    print(f"  {BACKUP}")
    print(f"  commits    : {git(BACKUP, 'rev-list', '--count', 'HEAD')}")
    print(f"  head       : {git(BACKUP, 'rev-parse', 'HEAD')[:12]}")
    print(f"  tree       : {'clean' if not git(BACKUP, 'status', '--porcelain') else 'DIRTY'}")
    print()

    print("== who may write the firmware workspace ==")
    roots = qc.write_roots("orgarch-fw")
    inside = [r for r in roots if str(REPO) in r]
    outside = [r for r in roots if str(BACKUP) in r]
    print(f"  inside the project : {len(inside)} roots")
    print(f"  the backup path    : {len(outside)} roots  <- must be 0")
    print()

    print("== the six profiles' .env ==")
    for p in ("pm", "rd", "product", "ceo", "qa", "fw"):
        env = Path(f"/home/alex_chiang/.hermes/profiles/ms7a37-{p}/.env")
        text = env.read_text(encoding="utf-8", errors="replace")
        has_in = str(REPO) in text
        has_out = str(BACKUP) in text
        print(f"  ms7a37-{p:8} project copy: {has_in}   backup path: {has_out}")
    print()

    print("== the generator (tools/scripts/gen_agents.py) ==")
    gen = (ROOT / "tools" / "scripts" / "gen_agents.py").read_text(encoding="utf-8")
    dual = "for fw_repo in (FW_REPO, FW_REPO_BACKUP):" in gen
    print(f"  still grants both places: {dual}")
    if dual:
        print("  -> run: python3 projects/esp32s3-barcode-scanner/06_test/tests/"
              "patch_gen_agents_fw_only.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
