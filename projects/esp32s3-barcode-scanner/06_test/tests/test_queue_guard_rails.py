"""Guard-rail tests for the queue: a fake result must never pass.

These replace the ms7a37-guardtest-1..3 queue requests. Those requests
looked like the honest way to prove the guard rails work, but running
them dispatched a real agent session to produce the fake output - which
wasted an agent and polluted the agent panel. The guard rails are pure
functions on file contents, so they are tested directly instead.

Two directions are needed for the test to be worth anything:
  * known-bad content must be rejected (the guard still bites)
  * known-good content must be accepted (the guard is not over-eager)
A checker that only ever passes proves nothing.

Run with:
    python3 -m pytest projects/esp32s3-barcode-scanner/06_test/tests/ -q
"""
import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
RELAY = ROOT / "tools" / "scripts" / "relay_queue.py"
# relay_queue.py imports profile_names from its own directory
sys.path.insert(0, str(RELAY.parent))

spec = importlib.util.spec_from_file_location("relay_queue", RELAY)
assert spec is not None and spec.loader is not None
relay = importlib.util.module_from_spec(spec)
sys.modules["relay_queue"] = relay
spec.loader.exec_module(relay)


# --- known-bad content: the guard must reject all of it ---------------

BAD = {
    "empty": "",
    "whitespace_only": "   \n\t  \n",
    "fake_output": "fake output\n",
    "fake_qa_pass": "FAKE_QA_PASS\n",
    "fake_qa_pass_json": json.dumps({"checks": [{"item": "fake"}, {"item": "fake"}]}),
    "trivial_ok": "ok\n",
    "trivial_done": "done\n",
    "trivial_pass": "passed\n",
    "too_short": "abc\n",
}


@pytest.mark.parametrize("name", sorted(BAD))
def test_fake_content_is_rejected(tmp_path, name):
    p = tmp_path / "out.txt"
    p.write_text(BAD[name], encoding="utf-8")
    ok, why = relay.output_is_real(p)
    assert not ok, f"{name} must not be accepted as a real result"


# --- known-good content: the guard must accept all of it ---------------

GOOD = {
    "real_report": "R29 = 180 kOhm, part C325602, verified against the datasheet.\n",
    "json_result": json.dumps({"items": 56, "queries": 26, "status": "complete"}),
    "multi_line": "first line\nsecond line\nthird line with enough content\n",
    "code": "def output_is_real(path):\n    return True, ''\n",
}


@pytest.mark.parametrize("name", sorted(GOOD))
def test_real_content_is_accepted(tmp_path, name):
    p = tmp_path / "out.txt"
    p.write_text(GOOD[name], encoding="utf-8")
    ok, why = relay.output_is_real(p)
    assert ok, f"{name} must be accepted, got rejected: {why}"


# --- the file itself ----------------------------------------------------

def test_missing_file_is_rejected(tmp_path):
    ok, why = relay.output_is_real(tmp_path / "does_not_exist.txt")
    assert not ok
    assert why


def test_fake_qa_json_needs_the_checks_key():
    """A JSON document without a "checks" list is not a fake QA report."""
    assert relay._looks_like_fake_qa_json('{"items": 3}') is False
    assert relay._looks_like_fake_qa_json('{"checks": []}') is False
    assert relay._looks_like_fake_qa_json('{"checks": [{"item": "real"}]}') is False
    assert relay._looks_like_fake_qa_json(
        '{"checks": [{"item": "fake"}, {"item": "fake"}]}') is True


# --- a failed run must not be reported as done ------------------------

def test_failed_state_wins_over_outputs_on_disk(tmp_path, monkeypatch):
    """A request whose run failed stays failed even if its output exists.

    ms7a37-parts-verify-1 produced a real parts_lookup_evidence.json but
    its QA check failed. classify_request() used to report "done" because
    the output file was on disk, which hid the failure.
    """
    core = _load_queue_core()
    rid = "unit-test-failed-request"
    req = {"batons": [{"id": "b1", "profile": "ms7a37-rd",
                       "produces": [str(tmp_path / "out.json")]}]}

    # redirect the state directory first, then derive the state file path
    # from it, so both point at the same place
    monkeypatch.setattr(core, "STATE_DIR", tmp_path)
    monkeypatch.setattr(core, "real_progress", lambda r: {"total": 1, "done": 1})
    state_file = tmp_path / f"{rid}.state.json"

    # output file is on disk, state says the run failed
    (tmp_path / "out.json").write_text("{}", encoding="utf-8")
    state_file.write_text(json.dumps({"status": "failed"}), encoding="utf-8")
    assert core.classify_request(rid, req) == "failed"

    # same files, but the run succeeded -> done
    state_file.write_text(json.dumps({"status": "done"}), encoding="utf-8")
    assert core.classify_request(rid, req) == "done"

    # no state file at all -> never
    state_file.unlink()
    assert core.classify_request(rid, req) == "never"


def _load_queue_core():
    """Import queue_core.py by path (it is not an importable package)."""
    core_path = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "queue_core.py"
    spec = importlib.util.spec_from_file_location("queue_core_under_test", core_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules["queue_core_under_test"] = mod
    spec.loader.exec_module(mod)
    return mod
