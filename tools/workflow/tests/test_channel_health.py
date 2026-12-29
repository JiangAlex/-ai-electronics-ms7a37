"""The owner must be able to tell whether an agent can take work.

2026-12-22 (owner): "先完成" - a restart of the rd gateway had failed
with "Another gateway instance is already running (PID 3687296)" and
nothing had checked that the agents still answer. The page now has a
button that asks every profile one short question.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
TEST = ROOT / "tools" / "workflow"
sys.path.insert(0, str(TEST))
import queue_core as qc  # noqa: E402

WEB = (TEST / "web_gui_ms7a37.py").read_text(encoding="utf-8")


def test_the_core_can_check_a_channel():
    """The core function exists and returns a verdict."""
    r = qc.check_channel("ms7a37-rd")
    assert "ok" in r
    assert "profile" in r
    assert r["profile"] == "ms7a37-rd"
    # the check has to give a reason when it fails, never a bare False
    assert r["ok"] or r["why"]


def test_a_missing_gateway_is_reported_not_crashed():
    """A profile that is not running must come back with a reason."""
    r = qc.check_channel("ms7a37-no-such-profile")
    assert r["ok"] is False
    assert r["why"]


def test_the_env_values_are_never_shown():
    """The check must not leak the api key into the answer."""
    env = qc.profile_env("ms7a37-rd")
    assert "API_SERVER_KEY" in env
    r = qc.check_channel("ms7a37-rd")
    assert env["API_SERVER_KEY"] not in json_text(r)


def json_text(obj) -> str:
    import json
    return json.dumps(obj, ensure_ascii=False)


def test_the_page_has_the_button():
    assert "data-channel-check" in WEB
    assert "檢查各 Agent 通道是否可收活" in WEB


def test_the_button_is_bound_without_an_inline_handler():
    """CSP is script-src 'self'."""
    # 2026-12-22: the button moved to static HTML and is bound from
    # agents() - the argument name changed with it.
    assert "channelCheck(chkb)" in WEB
    for m in re.finditer(r'["\']\s*(on(?:click|change|input|submit|load))\s*=', WEB):
        raise AssertionError(f"inline handler: {m.group(1)}")


def test_the_endpoint_exists():
    assert "/api/channels/check" in WEB


def test_the_endpoint_calls_the_core():
    assert "qc.check_all_channels()" in WEB


def test_check_all_channels_covers_every_profile():
    r = qc.check_all_channels()
    names = {c["profile"] for c in r}
    assert "ms7a37-rd" in names
    assert "ms7a37-pm" in names


def test_the_rd_profile_can_write_the_two_g1_deliverables():
    """The rd agent has to be allowed to write where the redo puts them."""
    env = qc.profile_env("ms7a37-rd")
    roots = env.get("HERMES_WRITE_SAFE_ROOT", "")
    for p in ("01_research/drafts", "02_schematic/drafts"):
        assert p in roots, p
