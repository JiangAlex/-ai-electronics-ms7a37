"""The page must show WHY a QA report will be thrown back.

2026-12-22 23:20. Three G1 QA reports in a row were rejected by
relay_queue for a format reason (a "pass" check cited "交付物 1
第 14–22 行" - line reference but no absolute path). The owner only
learned about it from a runner notification, ten minutes after the
report was written.

The page now says it right away: under the "QA 判定 fail" line there
must be a yellow "QA 報告格式不合規定（會被退回重寫）" line naming the
offending checks.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

WEB = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "web_gui_ms7a37.py"
SRC = WEB.read_text(encoding="utf-8")

QA_DIR = ROOT / "projects/barcode-scanner-ms7a37/logs/verify/qa"


def test_the_page_has_a_place_for_the_evidence_problems():
    assert "evidence_problems" in SRC
    assert "QA 報告格式不合規定" in SRC


def test_the_backend_calls_the_checker():
    assert "qa_evidence_problems(" in SRC
    assert "qc.qa_report_evidence_problems(rv)" in SRC


def test_the_checker_finds_the_problem_in_a_real_rejected_report():
    """At least one report the runner rejected must be flagged here."""
    hit = False
    for p in sorted(QA_DIR.glob("*G1_qa2*.json")):
        rv = json.loads(p.read_text(encoding="utf-8"))
        if qc.qa_report_evidence_problems(rv):
            hit = True
            break
    assert hit, "被 runner 退回過的報告，這裡也要看得出問題"


def test_a_missing_report_is_not_an_error():
    """The helper must not raise when the report is gone."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("webgui_probe", WEB)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.qa_evidence_problems("") == []
    assert mod.qa_evidence_problems("no-such-report.json") == []
