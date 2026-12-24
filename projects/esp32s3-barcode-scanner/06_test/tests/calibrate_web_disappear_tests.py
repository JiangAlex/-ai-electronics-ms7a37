"""Negative calibration for the "an answered question disappears" tests.

Puts the answered-questions list back and checks that the tests fail,
then restores it and checks that they pass again.

Usage: python3 calibrate_web_disappear_tests.py
"""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
WEB = ROOT / "projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py"
TEST = ROOT / "projects/esp32s3-barcode-scanner/06_test/tests/test_web_answered_questions_disappear.py"


def run_tests() -> tuple[int, str]:
    p = subprocess.run(["/usr/bin/pytest", str(TEST), "-q"],
                       capture_output=True, text=True, cwd=str(ROOT))
    return p.returncode, (p.stdout or "")[-400:]


def main() -> int:
    web = WEB.read_text(encoding="utf-8")

    print("=== 1. the good version must pass ===")
    rc, out = run_tests()
    print(out.strip().splitlines()[-1] if out.strip() else "(no output)")
    if rc != 0:
        print("FAIL: the good version does not pass")
        return 1
    print("PASS as expected\n")

    try:
        print("=== 2. the broken version must fail ===")
        # break: the answered questions are put back into asks.now
        broken = web.replace(
            '        for q in queue_questions(g["project"]):\n'
            '            asks["now"].append(q)',
            '        asks["answered"] = []\n'
            '        for q in queue_questions(g["project"]):\n'
            '            asks["now"].append(q)\n'
            '        asks["answered"].append({"id": "Qn1", "text": "封裝基準？",\n'
            '                                 "domain": "req", "from": "已回答",\n'
            '                                 "queue": "q1", "gate": "G0",\n'
            '                                 "type": "choice", "options": [],\n'
            '                                 "suggest": ""})\n'
            '        asks["now"].append(asks["answered"][0])')
        assert broken != web, "the break was not applied"
        WEB.write_text(broken, encoding="utf-8")
        rc, out = run_tests()
        print(out.strip().splitlines()[-1] if out.strip() else "(no output)")
        if rc == 0:
            print("FAIL: the broken version still passes")
            return 1
        print("the broken version fails as expected\n")

        print("=== 3. a section that stays on the page must fail too ===")
        broken2 = web.replace(
            '  sec.hidden=true;',
            '  el.innerHTML=\'<div class="list"><div class="empty">目前沒有等待回答的問題</div></div>\';')
        assert broken2 != web, "the break was not applied"
        WEB.write_text(broken2, encoding="utf-8")
        rc, out = run_tests()
        print(out.strip().splitlines()[-1] if out.strip() else "(no output)")
        if rc == 0:
            print("FAIL: the version with the always-visible section still passes")
            return 1
        print("the version with the always-visible section fails as expected\n")
    finally:
        WEB.write_text(web, encoding="utf-8")
        print("the file was restored")

    print("\n=== 4. the restored version must pass again ===")
    rc, out = run_tests()
    print(out.strip().splitlines()[-1] if out.strip() else "(no output)")
    if rc != 0:
        print("FAIL: the restored version does not pass")
        return 1
    print("\nRESULT: PASS - the tests really check that an answered question disappears")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
