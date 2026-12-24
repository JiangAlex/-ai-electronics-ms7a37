"""Tests for the 2026-12-24 G2 fixes: screen-lock detection (eda_awake) and the
relay_queue retry when the model prints a tool call as text instead of calling it."""
import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- eda_awake
@pytest.fixture
def ea(tmp_path, monkeypatch):
    m = load("eda_awake")
    monkeypatch.setattr(m, "STATE", tmp_path)
    monkeypatch.setattr(m, "UNTIL", tmp_path / "until")
    monkeypatch.setattr(m, "PIDF", tmp_path / "keeper.pid")
    return m


def fake_runs(answers):
    """answers: {first word of the command: CompletedProcess or None}."""
    def run(cmd):
        key = " ".join(cmd[:2]) if cmd[0] == "xwininfo" else cmd[0]
        a = answers.get(key)
        return a(cmd) if callable(a) else a
    return run


def cp(out="", rc=0):
    return subprocess.CompletedProcess([], rc, out, "")


TREE_LOCKED = ('  0x1e00001 "light-locker": ("light-locker" "Light-locker")  1366x768+0+0  +0+0\n'
               '  0x3200007 "EasyEDA Pro": ("easyeda-pro" "EasyEDA Pro")  1366x740+0+28  +0+28\n')


def test_query_active_is_locked(ea, monkeypatch):
    monkeypatch.setattr(ea.shutil, "which", lambda n: "/usr/bin/" + n)
    monkeypatch.setattr(ea, "_run", fake_runs({"loginctl": cp(""), "light-locker-command": cp("The screensaver is active\n")}))
    assert ea.lock_state() == ("locked", "query")
    assert ea.locked() is True


def test_query_inactive_is_unlocked(ea, monkeypatch):
    monkeypatch.setattr(ea.shutil, "which", lambda n: "/usr/bin/" + n)
    monkeypatch.setattr(ea, "_run", fake_runs({"loginctl": cp(""), "light-locker-command": cp("The screensaver is inactive\n")}))
    assert ea.lock_state() == ("unlocked", "query")


def test_window_fallback_viewable_is_locked(ea, monkeypatch):
    monkeypatch.setattr(ea.shutil, "which", lambda n: "/usr/bin/" + n)
    monkeypatch.setattr(ea, "_run", fake_runs({
        "loginctl": cp(""),
        "light-locker-command": cp("** Message: Locker is not running!", rc=1),
        "xwininfo -root": cp(TREE_LOCKED),
        "xwininfo -id": lambda cmd: cp("  Map State: IsViewable\n" if cmd[2] == "0x1e00001" else "  Map State: IsUnMapped\n"),
    }))
    assert ea.lock_state() == ("locked", "window")


def test_window_fallback_unmapped_is_unlocked(ea, monkeypatch):
    monkeypatch.setattr(ea.shutil, "which", lambda n: "/usr/bin/" + n)
    monkeypatch.setattr(ea, "_run", fake_runs({
        "loginctl": cp(""), "light-locker-command": None,
        "xwininfo -root": cp(TREE_LOCKED), "xwininfo -id": cp("  Map State: IsUnMapped\n")}))
    assert ea.lock_state() == ("unlocked", "window")


def test_no_tools_is_unknown_and_does_not_block(ea, monkeypatch):
    monkeypatch.setattr(ea.shutil, "which", lambda n: None)
    monkeypatch.setattr(ea, "_run", fake_runs({"loginctl": None}))
    assert ea.lock_state() == ("unknown", "none")
    assert ea.locked() is False


def test_greeter_session_still_counts(ea, monkeypatch):
    monkeypatch.setattr(ea.shutil, "which", lambda n: None)
    def run(cmd):
        if cmd[:2] == ["loginctl", "list-sessions"]:
            return cp("5 108 lightdm seat0 900 greeter - no -\n")
        if cmd[:2] == ["loginctl", "show-session"]:
            return cp("lightdm\ngreeter\nactive\n")
        return None
    monkeypatch.setattr(ea, "_run", run)
    assert ea.lock_state() == ("locked", "greeter")


def test_user_session_alone_is_not_locked_by_greeter_check(ea, monkeypatch):
    """The D500MA case: session 3 is alex_chiang / user / active."""
    def run(cmd):
        if cmd[:2] == ["loginctl", "list-sessions"]:
            return cp("1 1000 alex_chiang - 6089 manager - no -\n3 1000 alex_chiang seat0 7172 user - no -\n")
        if cmd[:2] == ["loginctl", "show-session"]:
            return cp("alex_chiang\nuser\nactive\n")
        return None
    monkeypatch.setattr(ea, "_run", run)
    assert ea._by_greeter() is None


def _quiet_hold(ea, monkeypatch, is_locked=False):
    monkeypatch.setattr(ea, "_applies", lambda: True)
    monkeypatch.setattr(ea, "locked", lambda: is_locked)
    monkeypatch.setattr(ea, "_keeper_alive", lambda: True)
    monkeypatch.setattr(ea.subprocess, "run", lambda *a, **k: cp())


def test_hold_sets_and_never_shortens(ea, monkeypatch):
    _quiet_hold(ea, monkeypatch)
    assert ea.hold(3600) is None
    long_until = ea._until()
    assert abs(long_until - (time.time() + 3600)) < 5
    assert ea.hold(60) is None
    assert ea._until() == long_until
    ea.release()
    assert ea._until() <= time.time()


def test_hold_refuses_when_locked(ea, monkeypatch):
    _quiet_hold(ea, monkeypatch, is_locked=True)
    err = ea.hold(600)
    assert err and "鎖定" in err
    assert not ea.UNTIL.exists()


def test_hold_noop_without_light_locker(ea, monkeypatch):
    monkeypatch.setattr(ea, "_applies", lambda: False)
    assert ea.hold(600) is None
    assert not ea.UNTIL.exists()


# ---------------------------------------------------------------- relay_queue
@pytest.fixture
def rq(tmp_path, monkeypatch):
    m = load("relay_queue")
    monkeypatch.setattr(m, "STATE_DIR", tmp_path / "queue")
    monkeypatch.setattr(m, "PENDING_DIR", tmp_path / "queue" / "pending")
    monkeypatch.setattr(m, "LOCK_DIR", tmp_path / "locks")
    monkeypatch.setattr(m, "POLL", 0.2)
    return m


def one_baton(rq, tmp_path, fake, easyeda=False):
    out = tmp_path / "out" / "result.md"
    b = {"id": "w1", "profile": rq.PM, "prompt": "測試", "produces": [str(out)], "fake": fake,
         "easyeda": easyeda, "timeout": 60}
    q = {"name": "t-malformed", "batons": [b]}
    sp = tmp_path / "state.json"
    st = rq.State(sp, {"name": q["name"], "batons": [{"id": "w1", "profile": rq.PM, "status": "queued"}]})
    return q, st, out


def test_malformed_once_is_retried_and_passes(rq, tmp_path):
    q, st, out = one_baton(rq, tmp_path, "malformed_once")
    rq.run_baton(q, st, 0, SimpleNamespace(dry_run=True), rq.Locks())
    sb = st.baton("w1")
    # the fake agent writes "fake output", which the queue rejects on purpose as a placeholder;
    # what matters here is that the second attempt ran and wrote the file
    assert out.exists()
    assert sb.get("malformed_retry", "").endswith(".try1.log")
    assert Path(sb["malformed_retry"]).exists()
    assert "已自動重跑一次" in sb["note"]
    assert "重跑後模型仍" not in sb["note"]
    assert "沒有產出" not in sb["note"]


def test_malformed_twice_fails_with_reason(rq, tmp_path):
    q, st, out = one_baton(rq, tmp_path, "malformed")
    ok = rq.run_baton(q, st, 0, SimpleNamespace(dry_run=True), rq.Locks())
    sb = st.baton("w1")
    assert not ok
    assert "重跑後模型仍把工具呼叫寫成文字" in sb["note"]
    assert not out.exists()


def test_normal_baton_is_not_retried(rq, tmp_path):
    q, st, out = one_baton(rq, tmp_path, "ok")
    rq.run_baton(q, st, 0, SimpleNamespace(dry_run=True), rq.Locks())
    sb = st.baton("w1")
    assert out.exists()
    assert "malformed_retry" not in sb
    assert "重跑" not in sb["note"]


def test_easyeda_hold_and_release(rq, monkeypatch):
    calls = []
    monkeypatch.setattr(rq.eda_awake, "hold", lambda s=None: calls.append(("hold", s)))
    monkeypatch.setattr(rq.eda_awake, "release", lambda: calls.append(("release",)))
    b = {"easyeda": True, "timeout": 3600}
    assert rq.awake_hold(b, SimpleNamespace(dry_run=False)) is None
    rq.awake_release(b, SimpleNamespace(dry_run=False))
    assert calls == [("hold", 3900), ("release",)]
    calls.clear()
    rq.awake_hold({"easyeda": False}, SimpleNamespace(dry_run=False))
    rq.awake_hold(b, SimpleNamespace(dry_run=True))
    assert calls == []


def test_locked_screen_stops_easyeda_baton_before_it_starts(rq, tmp_path, monkeypatch):
    q, st, out = one_baton(rq, tmp_path, "ok", easyeda=True)
    monkeypatch.setattr(rq, "awake_hold", lambda b, a: "D500MA 的螢幕已鎖定：測試")
    released = []
    monkeypatch.setattr(rq, "awake_release", lambda b, a: released.append(1))
    ok = rq.run_baton(q, st, 0, SimpleNamespace(dry_run=True), rq.Locks())
    sb = st.baton("w1")
    assert not ok
    assert "螢幕已鎖定" in sb["note"]
    assert sb.get("started") is None  # the agent was never started
    assert released == [1]
    assert not out.exists()


# ---------------------------------------------------------------- sch_check
def test_sch_check_compare():
    sc = load("sch_check")
    design = {"U3-1": "VBAT", "U3-2": "GND", "U3-8": "IND_L1", "L1-1": "IND_L1", "L1-2": "IND_L2",
              "U3-6": "IND_L2", "R9-1": "X", "C1-1": "GND"}
    readback = {"U3-1": "VBAT", "U3-2": "SYS_3V3", "U3-14": "", "L1-1": "$2N89", "U3-8": "$2N89",
                "U3-6": "$2N88", "C1-1": "GND2"}
    diffs, notes = sc.compare(readback, design, {"U3-14"})
    assert "讀回網路名稱 SYS_3V3，設計網表是 GND：U3-2" in diffs
    assert "L1-2：設計網表接 IND_L2，圖上沒有這支腳" in diffs
    assert any("IND_L1 在圖上沒有網路標籤（EasyEDA 自動命名 $2N89）" in n for n in notes)
    assert not any("$2N89" in d for d in diffs)           # auto-named but correctly connected
    assert not any(d.startswith("U3-14") for d in diffs)  # nc pin read back empty is fine
    assert not any(d.startswith("R9") for d in diffs)     # R9 is not on this schematic
    assert any("GND2" in d for d in diffs)                # a labelled net with the wrong name


def test_sch_check_compare_short_and_split():
    sc = load("sch_check")
    design = {"A-1": "N1", "B-1": "N2", "C-1": "N3", "D-1": "N3"}
    diffs, _ = sc.compare({"A-1": "$1", "B-1": "$1", "C-1": "$5", "D-1": "$6"}, design, set())
    assert any("把設計上不同的網路接在一起" in d for d in diffs)
    assert any("設計網路 N3 在圖上斷成 2 段" in d for d in diffs)


def test_sch_check_rejects_out_outside_drafts(tmp_path):
    r = subprocess.run([sys.executable, str(SCRIPTS / "sch_check.py"), "--session", "657f7ca9-e50c-4337",
                        "--page", "c1677f317d802079", "--out", str(tmp_path / "x.json")],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 1
    assert "02_schematic/drafts" in json.loads(r.stdout.strip().splitlines()[-1])["error"]


def test_sch_check_rejects_bad_page():
    r = subprocess.run([sys.executable, str(SCRIPTS / "sch_check.py"), "--session", "657f7ca9-e50c-4337",
                        "--page", "Z1; rm -rf", "--out", "x.json"], capture_output=True, text=True, timeout=60)
    assert r.returncode == 1
    assert "pageUuid" in json.loads(r.stdout.strip().splitlines()[-1])["error"]
