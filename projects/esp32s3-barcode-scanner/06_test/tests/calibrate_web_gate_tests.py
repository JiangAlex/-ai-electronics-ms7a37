"""Reverse calibration for the web G6 approval tests.

A test that passes on a broken script proves nothing. This injects one
bug at a time into the shipped gate_approve.py / gate_web.py and checks
that the matching test fails. If a broken version still passes, the
test is too weak and has to be fixed.

Usage:
    python3 calibrate_web_gate_tests.py
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
TEST = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "tests" / "test_web_gate_approval.py"
APPROVE = ROOT / "tools" / "scripts" / "gate_approve.py"
WEB = ROOT / "tools" / "scripts" / "gate_web.py"

# (name, file, old, new, test that must fail)
CASES = [
    ("web channel approves G0 too",
     APPROVE,
     'raise GateError("網頁只能批准 G6（花錢下單）；G0–G5 走 PM 管道")',
     'pass  # broken: the G6-only rule is gone',
     "test_web_channel_refuses_g0_to_g5",
     # the rule exists in two places (approve() and web_approve()); the
     # broken version has to lose both, otherwise the second one still
     # catches it and the test proves nothing
     2),

    ("the code is not checked",
     APPROVE,
     "    ok, why = gate_web.check_code(WEB_STATE_DIR, project, gate, code)\n"
     "    if not ok:\n"
     "        raise GateError(why)",
     "    ok, why = True, \"\"",
     "test_web_code_must_match"),

    ("the code is not burned",
     WEB,
     '    data["used"] = True\n'
     '    data["used_at"] = time.time()\n'
     '    data["used_from"] = who\n'
     '    p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")\n'
     '    used = p.with_suffix(".used.json")\n'
     '    try:\n'
     '        p.rename(used)\n'
     '    except OSError:\n'
     '        pass',
     "    pass",
     "test_web_code_is_generated_and_works_once"),

    ("an expired code still works",
     WEB,
     "    if time.time() > float(data.get(\"expires_at\", 0)):\n"
     "        return False, \"確認碼已過期，請請 PM 重新產生\"",
     "    if False:\n"
     "        return False, \"確認碼已過期，請請 PM 重新產生\"",
     "test_web_code_expires"),

    ("the shared secret is not checked",
     APPROVE,
     '                raise GateError("web 通道的共享密鑰不對，這不是 8766 服務發出的請求")',
     "                pass",
     "test_web_channel_needs_the_shared_secret"),

    ("the review pack blocker is skipped",
     APPROVE,
     '        blockers.append(f"沒有審核包（reviews/gate_review_{gate}_*.md）")',
     "        pass",
     "test_web_approval_still_needs_the_review_pack"),

    ("the previous gate blocker is skipped",
     APPROVE,
     '            blockers.append(f"前一關 {prev} 還沒批准")',
     "            pass",
     "test_web_approval_needs_the_previous_gate"),

    ("a code can be made for any gate",
     WEB,
     '    if gate not in ("G6",):\n'
     '        raise ValueError("一次性確認碼只能用於 G6")',
     "    pass",
     "test_web_code_only_for_g6"),

    ("the channel is not recorded in the log",
     APPROVE,
     '    entry.update({k: v for k, v in (evidence or {}).items()\n'
     '                  if k.startswith("telegram_") or k.startswith("web_")})',
     "    pass",
     "test_web_approval_records_the_channel"),

    ("the web revoke does not check the shared secret",
     APPROVE,
     '            if not web_secret_ok(args.secret):\n'
     '                raise GateError("web 通道的共享密鑰不對，這不是 8766 服務發出的請求")\n'
     '            msg = revoke(args.project, args.gate, via="web",',
     '            msg = revoke(args.project, args.gate, via="web",',
     "test_web_revoke_needs_the_shared_secret"),
    ("the revoke does not put the gate back",
     APPROVE,
     '            cells[COL_STATUS], cells[COL_BY], cells[COL_DATE] = "待批准", "", ""',
     '            cells[COL_STATUS], cells[COL_BY], cells[COL_DATE] = "已批准", cells[COL_BY], cells[COL_DATE]',
     "test_web_revoke_undoes_the_approval"),
]


def _run_test(test: str) -> tuple[bool, str]:
    r = subprocess.run(
        [sys.executable, "-m", "pytest", f"{TEST}::{test}", "-q"],
        capture_output=True, text=True, cwd=str(ROOT), timeout=300)
    return r.returncode == 0, (r.stdout + r.stderr)[-600:]


def main() -> int:
    backups = {}
    for path in (APPROVE, WEB):
        backups[path] = path.read_text(encoding="utf-8")

    failures = []
    try:
        for case in CASES:
            name, path, old, new, test = case[:5]
            count = case[5] if len(case) > 5 else 1
            text = backups[path]
            if old not in text:
                failures.append(f"[{name}] 壞版沒改到：找不到那段原文")
                print(f"✗ {name}: 原文找不到，跳過")
                continue
            broken = text.replace(old, new) if count > 1 else text.replace(old, new, 1)
            if broken.count(new) < count:
                failures.append(f"[{name}] 壞版沒改到：只替換到 {broken.count(new)}/{count} 處")
                print(f"✗ {name}: 替換處數不足，跳過")
                continue
            path.write_text(broken, encoding="utf-8")
            try:
                ok, out = _run_test(test)
            finally:
                path.write_text(text, encoding="utf-8")
            if ok:
                failures.append(f"[{name}] 壞版竟然通過了 → 測試太弱")
                print(f"✗ {name}: 壞版通過，測試抓不到")
            else:
                print(f"✓ {name}: 壞版被 {test} 抓到")
    finally:
        for path, text in backups.items():
            path.write_text(text, encoding="utf-8")

    print()
    if failures:
        print("反向校準失敗：")
        for f in failures:
            print("  -", f)
        return 1
    print("反向校準全部通過：每一個壞版都被對應的測試抓到。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
