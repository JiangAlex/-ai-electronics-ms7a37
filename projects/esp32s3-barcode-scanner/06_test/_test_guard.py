"""Regression-test the placeholder-output guard in relay_queue.py.

The guard was added on 2026-12-20 because two queues were marked "done"
while their produces files contained nothing but "fake output", and the QA
review that should have caught it was itself produced by the fake agent
(FAKE_QA_PASS).

This test drives the real functions out of relay_queue.py:
  * output_is_real()    - must reject a placeholder file, accept a real one
  * qa_report_is_fake() - must reject FAKE_QA_PASS, accept a real review
and it also checks the guard is actually wired into the code paths that
decide "done" and "QA passed".

It is a self-contained check: it does not run a queue and it does not touch
the live databases.
"""
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

RQ = Path("/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/relay_queue.py")
spec = importlib.util.spec_from_file_location("relay_queue", RQ)
m = importlib.util.module_from_spec(spec)
sys.modules["relay_queue"] = m
spec.loader.exec_module(m)

fails = []


def check(name, cond, detail=""):
    if cond:
        print(f"  PASS  {name}")
    else:
        print(f"  FAIL  {name}  {detail}")
        fails.append(name)


def real(p):
    """output_is_real returns (ok, why)."""
    ok, why = m.output_is_real(p)
    return ok, why


print("=== 1. output_is_real ===")
tmp = Path(tempfile.mkdtemp())

p = tmp / "fake.txt"
p.write_text("fake output")
ok, why = real(p)
check("rejects 'fake output'", ok is False, f"got {ok} ({why})")

p2 = tmp / "fakeqa.json"
p2.write_text(json.dumps({"result": "pass", "checks": [{"item": "fake", "result": "pass"}]}))
ok, why = real(p2)
check("rejects FAKE_QA_PASS json", ok is False, f"got {ok} ({why})")

p3 = tmp / "empty.txt"
p3.write_text("")
ok, why = real(p3)
check("rejects empty file", ok is False, f"got {ok} ({why})")

p4 = tmp / "missing.txt"
ok, why = real(p4)
check("rejects missing file", ok is False, f"got {ok} ({why})")

p5 = tmp / "real.sql"
p5.write_text("-- migration\nCREATE TABLE x(a TEXT);\nINSERT INTO x VALUES ('y');\n")
ok, why = real(p5)
check("accepts real content", ok is True, f"got {ok} ({why})")

p6 = tmp / "short.md"
p6.write_text("OK")
ok, why = real(p6)
check("rejects trivially short 'OK'", ok is False, f"got {ok} ({why})")

p7 = tmp / "placeholderword.md"
p7.write_text("done")
ok, why = real(p7)
check("rejects filler word 'done'", ok is False, f"got {ok} ({why})")

p8 = tmp / "real_report.md"
p8.write_text("# 0603 料號查核\n\n實查 LCSC 0603 電容 18 筆、電阻 9 筆，料號與 migration 一致。\n")
ok, why = real(p8)
check("accepts a real report", ok is True, f"got {ok} ({why})")

print("\n=== 2. qa_report_is_fake ===")
r1 = tmp / "qa_fake.json"
r1.write_text(json.dumps({"result": "pass", "checks": [{"item": "fake", "result": "pass"}]}))
check("rejects fake QA report", m.qa_report_is_fake(r1) is True)

r2 = tmp / "qa_fake2.json"
r2.write_text(json.dumps({"result": "pass", "checks": [
    {"item": "fake", "result": "pass"}, {"item": "fake", "result": "pass"}]}))
check("rejects all-fake multi-check report", m.qa_report_is_fake(r2) is True)

r3 = tmp / "qa_real.json"
r3.write_text(json.dumps({"result": "fail", "checks": [
    {"item": "0603 料號是否 18 筆", "result": "fail"},
    {"item": "migration 是否可重跑", "result": "pass"}]}))
check("accepts real QA report", m.qa_report_is_fake(r3) is False)

r4 = tmp / "qa_plain.txt"
r4.write_text("QA 檢驗通過，實查 18 筆料號都在。")
check("accepts plain-text report", m.qa_report_is_fake(r4) is False)

print("\n=== 3. guard is wired into the decision paths ===")
src = RQ.read_text(encoding="utf-8")
check("output_is_real used in the baton-done path",
      "good, why = output_is_real(" in src,
      "caller not found")
check("the done decision requires a real output",
      "ok = rc == 0 and not lacking and not empty" in src,
      "done-decision line changed")
check("qa_report_is_fake used in the QA pass decision",
      "qa_report_is_fake(report)" in src)
check("fake QA result is recorded as invalid",
      '"result": "invalid"' in src)
check("a fake QA pass stops the stage instead of continuing",
      "不算通過" in src and "退回重做" in src)

print("\n=== 4. the known damaged artefacts are recognised ===")
cands = [
    ("/home/alex_chiang/ai-electronics-ms7a37/shared/metadata/backups/008_seed_passive_parts.sql.fake_20261220_150131", "fake 008 migration"),
    ("/home/alex_chiang/ai-electronics-ms7a37/shared/metadata/backups/008_seed_passive_parts.sql.bak_20261220_150131", "damaged 008 backup"),
]
for path, why in cands:
    f = Path(path)
    if f.exists():
        ok, why2 = real(f)
        check(f"recognises {why}", ok is False, f"got {ok} ({why2})")
    else:
        print(f"  SKIP  {why} (not found: {f.name})")

print("\n" + ("ALL CHECKS PASSED" if not fails else f"{len(fails)} FAILED: {fails}"))
sys.exit(1 if fails else 0)
