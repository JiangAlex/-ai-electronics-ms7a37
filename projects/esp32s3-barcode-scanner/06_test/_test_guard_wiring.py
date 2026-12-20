"""Verify the fake-QA guard is wired into BOTH the stage mode and the baton mode.

Both modes had the hole:
  * stage mode: run_stages() accepted any QA report with result == "pass"
  * baton mode: qa_loop() accepted any QA report with result == "pass"

The guard is qa_report_is_fake(), which returns True for the fake agent's
review (every check item is named "fake"). This test asserts that both
decision paths call it before they can mark a QA step as passed.
"""
import importlib.util
import re
import sys
from pathlib import Path

RQ = Path("/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/relay_queue.py")
spec = importlib.util.spec_from_file_location("relay_queue", RQ)
m = importlib.util.module_from_spec(spec)
sys.modules["relay_queue"] = m
spec.loader.exec_module(m)

src = RQ.read_text(encoding="utf-8")
fails = []


def check(name, cond, detail=""):
    print(("  PASS  " if cond else "  FAIL  ") + name + ("  " + detail if not cond else ""))
    if not cond:
        fails.append(name)


print("=== qa_loop (baton mode) ===")
# cut the qa_loop function out of the source
i = src.index("def qa_loop(")
j = src.index("\ndef run_stages(", i)
qa_loop_src = src[i:j]
check("qa_loop calls qa_report_is_fake", "qa_report_is_fake(report)" in qa_loop_src)
check("qa_loop rejects a fake report before the pass branch",
      qa_loop_src.index("qa_report_is_fake(report)") < qa_loop_src.index('if rv["result"] == "pass"'))
check("qa_loop marks a fake report as invalid", 'qa="invalid"' in qa_loop_src)
check("qa_loop stops the queue on a fake report",
      "不算通過" in qa_loop_src and "佇列停止" in qa_loop_src)

print("\n=== run_stages (stage mode) ===")
i2 = src.index("def run_stages(")
j2 = src.index("\ndef ", i2 + 10)
stages_src = src[i2:j2]
check("run_stages calls qa_report_is_fake", "qa_report_is_fake(report)" in stages_src)
check("run_stages rejects a fake report before the pass branch",
      stages_src.index("qa_report_is_fake(report)") < stages_src.index('if rv["result"] == "pass"'))

print("\n=== both paths ===")
check("qa_report_is_fake is defined once", src.count("def qa_report_is_fake(") == 1)
check("output_is_real is defined once", src.count("def output_is_real(") == 1)
check("the placeholder check runs on every produced file",
      "good, why = output_is_real(p)" in src)
check("the done decision needs a real output",
      "ok = rc == 0 and not lacking and not empty" in src)

print("\n=== functional check of the fake-QA detector ===")
tmp = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/_guardtmp")
tmp.mkdir(parents=True, exist_ok=True)
fq = tmp / "fake_qa.json"
fq.write_text('{"result": "pass", "checks": [{"item": "fake", "result": "pass"}]}')
check("detects the fake agent's review", m.qa_report_is_fake(fq) is True)
rq = tmp / "real_qa.json"
rq.write_text('{"result": "pass", "checks": [{"item": "0603 料號是否 18 筆", "result": "pass",'
              ' "evidence": "/home/alex_chiang/ai-electronics-ms7a37/x.md 第 3 行"}]}')
check("accepts a genuine review", m.qa_report_is_fake(rq) is False)
for f in tmp.iterdir():
    f.unlink()
tmp.rmdir()

print("\n" + ("ALL CHECKS PASSED" if not fails else f"{len(fails)} FAILED: {fails}"))
sys.exit(1 if fails else 0)
