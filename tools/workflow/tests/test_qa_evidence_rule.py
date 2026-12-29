"""The QA report must carry an absolute path AND a line number.

2026-12-22 23:15. relay_queue rejected three G1 QA reports in a row
(qa-3, qa-4, qa-5). The reason was NOT that the QA found the work
bad - the content was good. The runner's evidence rule is literal
(relay_queue.py:836-837, 849-854):

    EVIDENCE_PATH_RX = /home/alex_chiang/\\S+
    EVIDENCE_LINE_RX = 第 N 行 | :N | LN | line N

Every check that is judged "pass" must contain BOTH. The QA wrote
"交付物 1 第 14–22 行": the line reference is there, the absolute
path is not, so the whole report was sent back. The owner was told
"沒有產出" and the gate did not move.

queue_core.qa_report_evidence_problems() is a copy of that rule, so
the web page can point at the exact problem. This test locks both
halves: the copy must agree with the runner on the reports the runner
actually rejected, and it must not cry wolf on a well-formed report.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import queue_core as qc  # noqa: E402

QA_DIR = ROOT / "projects/barcode-scanner-ms7a37/logs/verify/qa"


def _load(name):
    p = QA_DIR / name
    if not p.exists():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def test_the_rule_matches_the_runner_regex():
    """The copy must use the same two regexes as relay_queue.

    2026-12-26 (Redmine #164 S2): the path rule is now built from the real
    home directory in both files, so the patterns are compared as loaded
    objects, not by reading a string literal out of the source.
    """
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "relay_queue_for_rule_test", ROOT / "tools/scripts/relay_queue.py")
    rq = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rq)
    assert rq.EVIDENCE_PATH_RX.pattern, "relay_queue.py 的 EVIDENCE_PATH_RX 不見了"
    assert qc._EVIDENCE_PATH_RX.pattern == rq.EVIDENCE_PATH_RX.pattern
    assert qc._EVIDENCE_LINE_RX.pattern == rq.EVIDENCE_LINE_RX.pattern
    # the rule must still accept a real absolute path and refuse a relative one
    real = str(pathlib.Path.home() / "ai-electronics" / "projects" / "p" / "a.md") + " 第 3 行"   # any path under home
    assert qc._EVIDENCE_PATH_RX.search(real) and rq.EVIDENCE_PATH_RX.search(real)
    assert not qc._EVIDENCE_PATH_RX.search("projects/p/a.md 第 3 行")


def test_a_line_reference_without_a_path_is_reported():
    """This is the exact shape that got three reports thrown back."""
    rv = {"result": "fail", "checks": [
        {"item": "1j. 寫法規定：每個料號有來源",
         "result": "pass",
         "evidence": "交付物 1 第 14–22 行列查詢方式與查詢日期 2026-12-22。"}],
        "reasons": ["x"]}
    probs = qc.qa_report_evidence_problems(rv)
    assert probs, "沒有絕對路徑的 pass 項目必須被指出來"
    assert "沒有絕對路徑" in probs[0]


def test_a_path_without_a_line_number_is_reported():
    rv = {"result": "fail", "checks": [
        {"item": "2b. 料號查詢結果有可重現證據",
         "result": "pass",
         "evidence": "本次 QA 親跑 /home/alex_chiang/ai-electronics-ms7a37/"
                     "tools/scripts/part_lookup.py 查了三個料號"}],
        "reasons": ["x"]}
    probs = qc.qa_report_evidence_problems(rv)
    assert probs, "沒有行號的 pass 項目必須被指出來"
    assert "沒有行號" in probs[0]


def test_a_well_formed_report_has_no_problems():
    rv = {"result": "fail", "checks": [
        {"item": "1a. 產出檔存在",
         "result": "pass",
         "evidence": "/home/alex_chiang/ai-electronics-ms7a37/projects/"
                     "barcode-scanner-ms7a37/01_research/drafts/"
                     "g1_part_selection_v0.1_20261221.md 第 14–22 行"}],
        "reasons": ["x"]}
    assert qc.qa_report_evidence_problems(rv) == []


def test_the_reports_the_runner_rejected_are_detected():
    """The three reports the runner threw back must show up here too.

    2026-12-22: qa-3 (23:52), qa-4 (_r2) and qa-5 were all rejected
    with "evidence 沒有寫讀過的檔案絕對路徑與行號". If this test finds
    no problems in them, the copy of the rule is wrong.
    """
    found = 0
    for name in sorted(p.name for p in QA_DIR.glob("*G1_qa2*.json")):
        rv = _load(name)
        if not rv:
            continue
        if qc.qa_report_evidence_problems(rv):
            found += 1
    assert found, "被 runner 退回過的報告，這裡應該也看得出問題"


def test_a_fail_verdict_without_reasons_is_reported():
    rv = {"result": "fail", "checks": [
        {"item": "x", "result": "fail", "evidence": "whatever"}]}
    probs = qc.qa_report_evidence_problems(rv)
    assert any("沒有 reasons" in p for p in probs)
