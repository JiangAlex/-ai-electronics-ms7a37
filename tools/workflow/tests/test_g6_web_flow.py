"""G6 web approval with the one-time confirmation code, end to end (2026-12-28, #164).

The owner asked to test the G6 confirmation code before the project-delete
feature reuses it. Everything runs in a sandbox copy of the workstation under
tmp_path: its own tools, its own git repo, its own project, its own secret. The
real gates, the real repo and the real secret are never touched.

The chain under test is the one the 8766 page uses:
  queue_core.g6_make_code / g6_web_approve / g6_web_revoke
    -> tools/scripts/gate_approve.py web-code / web-approve / web-revoke
      -> tools/scripts/gate_web.py (code file: hash only, one hour, used once)
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

REAL = Path(__file__).resolve().parents[3]
PROJECT = "sandbox-g6"
SECRET = "test-secret-not-the-real-one"
GATES_HEADER = ("| 關卡 | 內容 | 未批准時 | 狀態 | 批准人 | 批准日期 | AI 草稿 / 證據 | 待確認事項 |\n"
                "|---|---|---|---|---|---|---|---|\n")


def _gates_md(g5: str = "已批准", g6_open: str = "") -> str:
    rows = []
    for i in range(7):
        g = f"G{i}"
        status = "已批准" if i < 5 else (g5 if i == 5 else "待批准")
        by, date = ("測試", "2026-12-28") if status == "已批准" else ("", "")
        rows.append(f"| {g} | 測試關卡 {g} | 不可 | {status} | {by} | {date} | `reviews/evidence_{g}.md` | "
                    f"{g6_open if g == 'G6' else ''} |")
    return "# GATES\n\n" + GATES_HEADER + "\n".join(rows) + "\n"


@pytest.fixture
def sbx(tmp_path, monkeypatch):
    """A sandbox workstation: tmp/ws (root) and tmp/.hermes/profiles/<pm>."""
    ws = tmp_path / "ws"
    for d in ("tools/scripts", "tools/workflow"):
        (ws / d).mkdir(parents=True)
    for f in ("gate_approve.py", "gate_web.py", "profile_names.py", "change_tool.py", "netlist_diff.py",
              "bom_check.py", "relay_queue.py", "eda_awake.py"):
        if (REAL / "tools/scripts" / f).exists():
            shutil.copy2(REAL / "tools/scripts" / f, ws / "tools/scripts" / f)
    for f in (REAL / "tools/workflow").glob("*.py"):
        shutil.copy2(f, ws / "tools/workflow" / f.name)
    shutil.copy2(REAL / "host_overrides.json", ws / "host_overrides.json")
    proj = ws / "projects" / PROJECT
    (proj / "reviews").mkdir(parents=True)
    (proj / "logs").mkdir()
    for i in range(7):
        (proj / "reviews" / f"evidence_G{i}.md").write_text(f"evidence G{i}\n", encoding="utf-8")
    (proj / "reviews" / "gate_review_G6_v0.1_20261228.md").write_text("# G6 審核包（測試）\n", encoding="utf-8")
    (proj / "GATES.md").write_text(_gates_md(), encoding="utf-8")
    (ws / "logs" / "queue").mkdir(parents=True)
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@t")
    subprocess.run(["git", "init", "-q", str(ws)], check=True, env=env)
    subprocess.run(["git", "-C", str(ws), "add", "-A"], check=True, env=env)
    subprocess.run(["git", "-C", str(ws), "commit", "-qm", "sandbox"], check=True, env=env)
    pn = json.loads((ws / "host_overrides.json").read_text(encoding="utf-8"))["profile_names"]["orgarch"]
    pm_home = tmp_path / ".hermes" / "profiles" / pn
    pm_home.mkdir(parents=True)
    monkeypatch.setenv("ORGARCH_WEB_GATE_SECRET", SECRET)
    monkeypatch.delenv("HERMES_HOME", raising=False)
    for k in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_COMMITTER_NAME", "GIT_COMMITTER_EMAIL"):
        monkeypatch.setenv(k, env[k])
    return {"ws": ws, "proj": proj, "pm_home": pm_home}


def _script(sbx, *args, pm: bool = False, secret: str | None = SECRET, hermes_home: str | None = None):
    env = dict(os.environ)
    env.pop("HERMES_HOME", None)
    if pm:
        env["HERMES_HOME"] = str(sbx["pm_home"])
    if hermes_home:
        env["HERMES_HOME"] = hermes_home
    if secret is None:
        env.pop("ORGARCH_WEB_GATE_SECRET", None)
    else:
        env["ORGARCH_WEB_GATE_SECRET"] = secret
    r = subprocess.run([sys.executable, str(sbx["ws"] / "tools/scripts/gate_approve.py"), *args],
                       capture_output=True, text=True, env=env, cwd=str(sbx["ws"]), timeout=120)
    return r.returncode, (r.stdout + r.stderr).strip()


def _make_code(sbx) -> str:
    rc, out = _script(sbx, "web-code", PROJECT, "G6", pm=True)
    assert rc == 0, out
    return out.splitlines()[-1].strip()


def _g6_status(sbx) -> str:
    for line in (sbx["proj"] / "GATES.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("| G6 |"):
            return [c.strip() for c in line.strip().strip("|").split("|")][3]
    raise AssertionError("no G6 row")


def _qc(sbx):
    """The sandbox copy of queue_core (its ROOT is the sandbox)."""
    for k in [k for k in sys.modules if k in ("queue_core", "project_config", "profile_names")]:
        sys.modules.pop(k)
    sys.path.insert(0, str(sbx["ws"] / "tools/workflow"))
    try:
        spec = importlib.util.spec_from_file_location("queue_core", sbx["ws"] / "tools/workflow/queue_core.py")
        qc = importlib.util.module_from_spec(spec)
        sys.modules["queue_core"] = qc
        spec.loader.exec_module(qc)
    finally:
        sys.path.remove(str(sbx["ws"] / "tools/workflow"))
    assert qc.ROOT == sbx["ws"], "the sandbox queue_core must not point at the real workstation"
    return qc


# ---------------------------------------------------------------- the path bug
def test_the_engine_finds_the_real_gate_script():
    """2026-12-28: GATE_SCRIPT was ROOT.parent/tools/..., a file that does not
    exist, so the page's G6 calls never reached gate_approve.py."""
    sys.path.insert(0, str(REAL / "tools/workflow"))
    try:
        import queue_core as qc
    finally:
        sys.path.remove(str(REAL / "tools/workflow"))
    assert qc.GATE_SCRIPT.is_file(), qc.GATE_SCRIPT
    assert qc.GATE_SCRIPT == qc.ROOT / "tools" / "scripts" / "gate_approve.py"


# ---------------------------------------------------------------- making the code
def test_the_owner_cli_can_make_a_code(sbx):
    """2026-12-28 (owner, option a): the code is made in the owner's CLI
    (his terminal, or Kiro's CLI). No HERMES_HOME = not inside an agent."""
    rc, out = _script(sbx, "web-code", PROJECT, "G6", pm=False)
    assert rc == 0, out
    assert len(out.splitlines()[-1].strip()) == 8
    data = json.loads((sbx["ws"] / "logs/queue/gate_codes" / f"{PROJECT}__G6.code.json").read_text("utf-8"))
    assert data["issued_via"] == "owner-cli"


def test_the_pm_can_make_a_code(sbx):
    rc, out = _script(sbx, "web-code", PROJECT, "G6", pm=True)
    assert rc == 0, out
    data = json.loads((sbx["ws"] / "logs/queue/gate_codes" / f"{PROJECT}__G6.code.json").read_text("utf-8"))
    assert data["issued_via"] == "pm"


def test_another_agent_cannot_make_a_code(sbx, tmp_path):
    other = tmp_path / ".hermes" / "profiles" / "ms7a37-rd"
    other.mkdir(parents=True)
    rc, out = _script(sbx, "web-code", PROJECT, "G6", hermes_home=str(other))
    assert rc != 0 and "其他角色不能產生" in out
    assert not (sbx["ws"] / "logs/queue/gate_codes" / f"{PROJECT}__G6.code.json").exists()


def test_a_code_is_only_for_g6(sbx):
    rc, out = _script(sbx, "web-code", PROJECT, "G5", pm=True)
    assert rc != 0 and "G6" in out


def test_the_code_file_keeps_only_a_hash(sbx):
    code = _make_code(sbx)
    assert len(code) == 8
    f = sbx["ws"] / "logs/queue/gate_codes" / f"{PROJECT}__G6.code.json"
    data = json.loads(f.read_text(encoding="utf-8"))
    assert code not in f.read_text(encoding="utf-8")
    assert data["hash"] and data["salt"] and not data["used"]
    assert abs((data["expires_at"] - data["created_at"]) - 3600) < 1   # one hour


# ---------------------------------------------------------------- refusing
def test_the_web_cannot_approve_g0_to_g5(sbx):
    rc, out = _script(sbx, "web-approve", PROJECT, "G5", "--code", "X", "--secret", SECRET)
    assert rc != 0 and "只能批准 G6" in out


def test_a_wrong_secret_is_refused(sbx):
    code = _make_code(sbx)
    rc, out = _script(sbx, "web-approve", PROJECT, "G6", "--code", code, "--secret", "nope")
    assert rc != 0 and "共享密鑰" in out
    assert _g6_status(sbx) == "待批准"


def test_no_secret_configured_is_refused(sbx):
    code = _make_code(sbx)
    rc, out = _script(sbx, "web-approve", PROJECT, "G6", "--code", code, "--secret", SECRET, secret=None)
    assert rc != 0 and _g6_status(sbx) == "待批准"


def test_a_wrong_code_is_refused(sbx):
    _make_code(sbx)
    rc, out = _script(sbx, "web-approve", PROJECT, "G6", "--code", "00000000", "--secret", SECRET)
    assert rc != 0 and "確認碼不對" in out
    assert _g6_status(sbx) == "待批准"


def test_no_code_issued_is_refused(sbx):
    rc, out = _script(sbx, "web-approve", PROJECT, "G6", "--code", "ABCD1234", "--secret", SECRET)
    assert rc != 0 and "沒有這次批准的確認碼" in out


def test_an_expired_code_is_refused(sbx):
    code = _make_code(sbx)
    f = sbx["ws"] / "logs/queue/gate_codes" / f"{PROJECT}__G6.code.json"
    data = json.loads(f.read_text(encoding="utf-8"))
    data["expires_at"] = time.time() - 1
    f.write_text(json.dumps(data), encoding="utf-8")
    rc, out = _script(sbx, "web-approve", PROJECT, "G6", "--code", code, "--secret", SECRET)
    assert rc != 0 and "過期" in out and _g6_status(sbx) == "待批准"


def test_g5_not_approved_blocks_and_does_not_burn_the_code(sbx):
    code = _make_code(sbx)                         # made while G5 was approved
    (sbx["proj"] / "GATES.md").write_text(_gates_md(g5="待批准"), encoding="utf-8")   # then G5 revoked
    rc, out = _script(sbx, "web-approve", PROJECT, "G6", "--code", code, "--secret", SECRET)
    assert rc != 0 and "前一關 G5" in out
    assert (sbx["ws"] / "logs/queue/gate_codes" / f"{PROJECT}__G6.code.json").exists(), "code burned too early"


def test_open_items_block_the_approval(sbx):
    (sbx["proj"] / "GATES.md").write_text(_gates_md(g6_open="報價待確認"), encoding="utf-8")
    code = _make_code(sbx)
    rc, out = _script(sbx, "web-approve", PROJECT, "G6", "--code", code, "--secret", SECRET)
    assert rc != 0 and "待確認事項" in out and _g6_status(sbx) == "待批准"


# ---------------------------------------------------------------- approving and revoking
def test_the_right_code_approves_once_and_is_burned(sbx):
    code = _make_code(sbx)
    rc, out = _script(sbx, "web-approve", PROJECT, "G6", "--code", code, "--secret", SECRET)
    assert rc == 0, out
    assert _g6_status(sbx) == "已批准"
    row = [l for l in (sbx["proj"] / "GATES.md").read_text(encoding="utf-8").splitlines() if l.startswith("| G6 |")][0]
    assert "經 8766 網頁" in row
    log = [json.loads(l) for l in (sbx["proj"] / "logs/gate_approvals.jsonl").read_text(encoding="utf-8").splitlines()]
    assert log[-1]["gate"] == "G6" and log[-1]["via"] == "web" and log[-1]["web_code_used"] is True
    assert code not in (sbx["proj"] / "logs/gate_approvals.jsonl").read_text(encoding="utf-8")
    msg = subprocess.run(["git", "-C", str(sbx["ws"]), "log", "-1", "--format=%s"],
                         capture_output=True, text=True).stdout
    assert "G6 approved" in msg
    # used once: the same code cannot approve again
    assert not (sbx["ws"] / "logs/queue/gate_codes" / f"{PROJECT}__G6.code.json").exists()
    assert (sbx["ws"] / "logs/queue/gate_codes" / f"{PROJECT}__G6.code.used.json").exists()
    rc2, out2 = _script(sbx, "web-revoke", PROJECT, "G6", "--secret", SECRET)
    assert rc2 == 0
    rc3, out3 = _script(sbx, "web-approve", PROJECT, "G6", "--code", code, "--secret", SECRET)
    assert rc3 != 0 and "用過" in out3


def test_revoke_needs_the_secret_and_puts_g6_back(sbx):
    code = _make_code(sbx)
    assert _script(sbx, "web-approve", PROJECT, "G6", "--code", code, "--secret", SECRET)[0] == 0
    rc, out = _script(sbx, "web-revoke", PROJECT, "G6", "--secret", "nope")
    assert rc != 0 and _g6_status(sbx) == "已批准"
    rc, out = _script(sbx, "web-revoke", PROJECT, "G6", "--secret", SECRET)
    assert rc == 0 and _g6_status(sbx) == "待批准"


# ---------------------------------------------------------------- through the engine (what the page calls)
def test_the_page_chain_approves_and_revokes(sbx):
    qc = _qc(sbx)
    code = _make_code(sbx)                         # the PM makes it in its own profile
    st = qc.g6_web_status(PROJECT)
    assert st["code_state"] == "ready" and st["prev_gate_ok"] and not st["approved"]
    assert qc.g6_web_approve(PROJECT, "WRONG123")[0] == 400
    rc, msg = qc.g6_web_approve(PROJECT, code)
    assert rc == 200, msg
    assert qc.g6_web_status(PROJECT)["approved"] is True
    rc, msg = qc.g6_web_revoke(PROJECT)
    assert rc == 200, msg
    assert qc.g6_web_status(PROJECT)["approved"] is False


def test_the_page_cannot_make_a_code(sbx):
    """2026-12-28 (owner, option a): the page only takes the code."""
    qc = _qc(sbx)
    assert not hasattr(qc, "g6_make_code")
    web = (sbx["ws"] / "tools/workflow/web_gui_ms7a37.py").read_text(encoding="utf-8")
    assert "/api/g6/code" not in web and "g6MakeCode" not in web


def _plugin(sbx):
    src = REAL / "tools/plugins/gate-approval/__init__.py"
    dst = sbx["ws"] / "tools/plugins/gate-approval/__init__.py"
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    spec = importlib.util.spec_from_file_location("gate_approval_under_test", dst)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.GATE_SCRIPT == sbx["ws"] / "tools/scripts/gate_approve.py"
    return mod


def test_telegram_gate_code_makes_a_code_that_approves(sbx):
    """/gate code <project> G6 in the owner's Telegram chat (runs in the PM gateway)."""
    plug = _plugin(sbx)
    reply = plug._run(["code", PROJECT, "G6"], {})
    assert reply.startswith("🔑"), reply
    code = reply.split("：", 1)[1].split()[0]
    assert len(code) == 8
    data = json.loads((sbx["ws"] / "logs/queue/gate_codes" / f"{PROJECT}__G6.code.json").read_text("utf-8"))
    assert data["issued_via"] == "telegram"
    rc, out = _script(sbx, "web-approve", PROJECT, "G6", "--code", code, "--secret", SECRET)
    assert rc == 0, out
    assert _g6_status(sbx) == "已批准"


def test_telegram_gate_code_is_only_for_g6(sbx):
    plug = _plugin(sbx)
    assert plug._run(["code", PROJECT, "G5"], {}).startswith("❌")


def test_the_profile_copy_of_the_plugin_finds_the_script(tmp_path):
    """The PM profile keeps its own copy of the plugin. The old rule looked for
    ~/.hermes/profiles/scripts/gate_approve.py, which does not exist."""
    copy = tmp_path / ".hermes" / "profiles" / "ms7a37-pm" / "plugins" / "gate-approval" / "__init__.py"
    copy.parent.mkdir(parents=True)
    shutil.copy2(REAL / "tools/plugins/gate-approval/__init__.py", copy)
    spec = importlib.util.spec_from_file_location("gate_approval_profile_copy", copy)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.GATE_SCRIPT.is_file(), mod.GATE_SCRIPT


def test_no_g6_code_before_g5_is_approved(sbx):
    """2026-12-29 (owner): "還沒到 G5 要確認碼 show G6 最終下單批准：這是不對的"."""
    (sbx["proj"] / "GATES.md").write_text(_gates_md(g5="待批准"), encoding="utf-8")
    for pm in (True, False):
        rc, out = _script(sbx, "web-code", PROJECT, "G6", pm=pm)
        assert rc != 0 and "G5 還沒批准" in out
    assert not (sbx["ws"] / "logs/queue/gate_codes" / f"{PROJECT}__G6.code.json").exists()
    plug = _plugin(sbx)
    assert plug._run(["code", PROJECT, "G6"], {}).startswith("❌")


def test_no_g6_code_once_g6_is_approved(sbx):
    code = _make_code(sbx)
    assert _script(sbx, "web-approve", PROJECT, "G6", "--code", code, "--secret", SECRET)[0] == 0
    rc, out = _script(sbx, "web-code", PROJECT, "G6", pm=True)
    assert rc != 0 and "已經批准" in out


def test_the_g6_box_shows_only_when_g5_is_approved_or_g6_is():
    web = (REAL / "tools/workflow/web_gui_ms7a37.py").read_text(encoding="utf-8")
    line = next(l for l in web.splitlines() if l.strip().startswith("const show=") and "approved" in l)
    assert "st.prev_gate_ok" in line and "st.approved" in line
    assert "code_state" not in line and "pack.exists" not in line, "a waiting code or a review pack must not show the box"
