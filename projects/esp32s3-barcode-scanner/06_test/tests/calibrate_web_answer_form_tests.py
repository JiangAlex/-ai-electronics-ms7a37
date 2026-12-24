"""Negative calibration for the answer form tests.

Puts the input window (text box + plan buttons) back and checks that
the tests fail, then restores the dropdown and checks that they pass
again.

Usage: python3 calibrate_web_answer_form_tests.py
"""
from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
WEB = ROOT / "projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py"
TEST = ROOT / "projects/esp32s3-barcode-scanner/06_test/tests/test_web_answer_form.py"

DROPDOWN_ANCHOR = '   const opts=(a.options&&a.options.length)\n'
TEXTBOX = (
    '   const opts=(a.options&&a.options.length)?a.options:[];\n'
    '   const plan=opts.length\n'
    '    ? `<div class="aq-plan">方案：`+opts.map(o=>\n'
    '       `<button type="button" class="aq-o" data-fill="${esc(dk)}" data-val="${esc(o)}">${esc(o)}</button>`\n'
    '      ).join("")+`</div>`\n'
    '    : "";\n'
    '   const sug=(a.suggest)?`<div class="small">PM 建議：${esc(a.suggest)}</div>`:"";\n'
    '   return `<div class="aq"><div class="aq-t"><b>${esc(a.id)}</b> ${esc(a.text)}</div>`+\n'
    '    `<textarea class="inp aq-inp" rows="3" data-answer="${esc(dk)}">${esc(cur)}</textarea>`+\n'
    '    plan+sug+`</div>`;'
)


def run_tests() -> tuple[int, str]:
    p = subprocess.run(["/usr/bin/pytest", str(TEST), "-q"],
                       capture_output=True, text=True, cwd=str(ROOT))
    out = (p.stdout or "").strip().splitlines()
    return p.returncode, (out[-1] if out else "(no output)")


def main() -> int:
    web = WEB.read_text(encoding="utf-8")
    print("=== 1. the good version must pass ===")
    rc, last = run_tests()
    print(last)
    if rc != 0:
        print("FAIL: the good version does not pass")
        return 1
    print("PASS as expected\n")

    try:
        print("=== 2. the input window version must fail ===")
        i = web.index(DROPDOWN_ANCHOR)
        j = web.index('   const sug=(a.suggest)?', i)
        broken = web[:i] + TEXTBOX + web[j + len('   const sug=(a.suggest)?`<div class="small">PM 建議：${esc(a.suggest)}</div>`:"";\n'):]
        assert broken != web, "the dropdown block was not found - the test would be blind"
        WEB.write_text(broken, encoding="utf-8")
        rc, last = run_tests()
        print(last)
        if rc == 0:
            print("FAIL: the input window version still passes")
            return 1
        print("the input window version fails as expected\n")

        print("=== 3. a section that always stays must fail ===")
        broken2 = web.replace(
            '  sec.hidden=true;',
            '  el.innerHTML=\'<div class="list"><div class="empty">目前沒有等待回答的問題</div></div>\';')
        assert broken2 != web, "the hidden line was not found - the test would be blind"
        WEB.write_text(broken2, encoding="utf-8")
        rc, last = run_tests()
        print(last)
        if rc == 0:
            print("FAIL: the always-visible section still passes")
            return 1
        print("the always-visible section fails as expected\n")
    finally:
        WEB.write_text(web, encoding="utf-8")
        print("the file was restored")

    print("\n=== 4. the restored version must pass again ===")
    rc, last = run_tests()
    print(last)
    if rc != 0:
        print("FAIL: the restored version does not pass")
        return 1
    print("\nRESULT: PASS - the tests really check the dropdown and the hiding section")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
