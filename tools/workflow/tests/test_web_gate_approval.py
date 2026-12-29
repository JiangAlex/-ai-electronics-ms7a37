"""The web (8766) approval channel for G6.

2026-12-21 (owner): "可在 WEB GUI 做完全部 G0~G6" and "Web 批准 G6 時，
另外要求輸入一個一次性確認碼（PM 產生貼給老闆），防止他人誤按".

So the web channel must:
  * approve G6 (the money gate) and nothing else;
  * require a one-time confirmation code the PM generated;
  * refuse a wrong code, a used code and an expired code;
  * refuse a caller without the shared secret;
  * never force past the blockers (no review pack, no evidence, open
    items, previous gate not approved).

The tests run the real tools/scripts/gate_approve.py, copied into a
temporary tree so the real projects are never touched. A pass means
the shipped script behaves this way.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
SECRET = "test-shared-secret-0123456789"


def _install(tmp: Path) -> Path:
    """Copy the real scripts into a temp tree and return the script path."""
    sdir = tmp / "tools" / "scripts"
    sdir.mkdir(parents=True, exist_ok=True)
    shutil.copy(ROOT / "tools" / "scripts" / "gate_approve.py", sdir / "gate_approve.py")
    shutil.copy(ROOT / "tools" / "scripts" / "gate_web.py", sdir / "gate_web.py")
    # 2026-12-26: gate_approve.py checks change requests through change_tool.py
    ct = ROOT / "tools" / "scripts" / "change_tool.py"
    if ct.exists():
        shutil.copy(ct, sdir / "change_tool.py")
    # profile_names.py is imported by gate_approve.py
    pn = ROOT / "tools" / "scripts" / "profile_names.py"
    if pn.exists():
        shutil.copy(pn, sdir / "profile_names.py")
    # profile_names.py reads <root>/host_overrides.json
    ho = ROOT / "host_overrides.json"
    if ho.exists():
        shutil.copy(ho, tmp / "host_overrides.json")
    else:
        (tmp / "host_overrides.json").write_text(
            json.dumps({"profile_names": {"orgarch": "ms7a37-pm"}}), encoding="utf-8")
    # require_pm() checks HERMES_HOME against <root>/../.hermes/profiles/<pm>,
    # so the temp tree needs a matching profile home.
    ph = tmp.parent / ".hermes" / "profiles" / "ms7a37-pm"
    ph.mkdir(parents=True, exist_ok=True)
    (ph / ".env").write_text("ORGARCH_WEB_GATE_SECRET=%s\n" % SECRET, encoding="utf-8")
    # the approval commits the GATES.md change, so the temp tree has to be
    # a git repo with a commit of its own
    subprocess.run(["git", "init", "-q"], cwd=str(tmp), check=True, timeout=60)
    subprocess.run(["git", "config", "user.email", "probe@test.local"],
                   cwd=str(tmp), check=True, timeout=60)
    subprocess.run(["git", "config", "user.name", "probe"], cwd=str(tmp), check=True, timeout=60)
    subprocess.run(["git", "commit", "-q", "--allow-empty", "-m", "probe"],
                   cwd=str(tmp), check=True, timeout=60)
    return sdir / "gate_approve.py"


def _env(secret: str = SECRET, tmp: Path | None = None) -> dict:
    e = dict(os.environ)
    e["ORGARCH_WEB_GATE_SECRET"] = secret
    if tmp is not None:
        e["HERMES_HOME"] = str(tmp.parent / ".hermes" / "profiles" / "ms7a37-pm")
    return e


def _make_project(tmp: Path, gates: list[tuple[str, str, str, str]]) -> Path:
    """gates = [(gate, status, evidence, open_items), ...]

    G0-G5 are always written out, because G6 can only be approved when
    the one before it is approved.
    """
    proj = tmp / "projects" / "probe-proj"
    (proj / "reviews").mkdir(parents=True, exist_ok=True)
    (proj / "logs").mkdir(parents=True, exist_ok=True)
    have = {g[0] for g in gates}
    full = []
    for i in range(7):
        g = f"G{i}"
        if g in have:
            full.append(next(x for x in gates if x[0] == g))
        else:
            full.append((g, "已批准", "spec.md", ""))
    # "（無）" is not the same as an empty cell: the gate script reads a
    # non-empty 待確認事項 as "the owner still has open items", so the
    # cleared state has to be an empty cell.
    full = [(g, s, e, "" if o in ("（無）", "无", "-") else o)
            for (g, s, e, o) in full]
    rows = ["| 關卡 | 內容 | 未批准時 | 狀態 | 批准人 | 批准日期 | AI 草稿 / 證據 | 待確認事項 |",
            "|---|---|---|---|---|---|---|---|"]
    for gate, status, evidence, open_items in full:
        # The row must keep 8 columns. strip("|") eats a trailing empty
        # column, so the last cell is written as "| |" - the pipe stays
        # and the cell between it and the one before it is the empty
        # 待確認事項. A row with 7 cells is ignored entirely.
        rows.append(f"| {gate} | 內容 {gate} | 未批准時 | {status} |  |  | {evidence} | {open_items} | |")
    (proj / "GATES.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return proj


def _write_evidence(proj: Path, name: str = "spec_v0.1_20260101.md") -> Path:
    # the evidence cell names project-relative paths, so the file sits in
    # the project root
    p = proj / name
    p.write_text("# 規格\n", encoding="utf-8")
    return p


def _write_review(proj: Path, gate: str = "G6") -> Path:
    p = proj / "reviews" / f"gate_review_{gate}_v0.1_20260101.md"
    p.write_text("# 審核包\n", encoding="utf-8")
    return p


def _run(script: Path, args: list[str], secret: str = SECRET, cwd: Path | None = None):
    tmp = script.parents[2]
    env = _env(secret, tmp)
    return subprocess.run(
        [sys.executable, str(script)] + args,
        capture_output=True, text=True, env=env,
        cwd=str(cwd or tmp), timeout=120)


def _make_code(tmp: Path, project: str, gate: str) -> str:
    """Generate a code through the real code module, in the temp tree."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "gate_web_t", tmp / "tools" / "scripts" / "gate_web.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    state = tmp / "logs" / "queue"
    res = mod.generate_code(state, project, gate)
    return res["code"]


def _age_code(tmp: Path, project: str, gate: str) -> None:
    """Push the code's expiry into the past."""
    p = tmp / "logs" / "queue" / "gate_codes" / f"{project}__{gate}.code.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    data["expires_at"] = 1.0
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


# --------------------------------------------------------------------- tests


def test_web_channel_refuses_g0_to_g5(tmp_path):
    """The web channel is for G6 only - the PM's gates stay the PM's."""
    script = _install(tmp_path)
    proj = _make_project(tmp_path, [("G0", "待批准", "spec.md", "（無）")])
    _write_evidence(proj, "spec.md")
    r = _run(script, ["web-approve", "probe-proj", "G0", "--code", "ABCDEF12", "--secret", SECRET])
    assert r.returncode != 0, r.stdout
    assert "G6" in (r.stdout + r.stderr), r.stdout + r.stderr
    assert "待批准" in (proj / "GATES.md").read_text(encoding="utf-8")


def test_web_channel_needs_the_shared_secret(tmp_path):
    """Finding the script is not enough - the caller must be the 8766 service."""
    script = _install(tmp_path)
    proj = _make_project(tmp_path, [("G0", "待批准", "spec.md", "（無）"),
                                   ("G6", "待批准", "spec.md", "（無）")])
    _write_evidence(proj, "spec.md")
    r = _run(script, ["web-approve", "probe-proj", "G6", "--code", "ABCDEF12",
                       "--secret", "wrong-secret-entirely"])
    assert r.returncode != 0, r.stdout
    assert "密鑰" in (r.stdout + r.stderr), r.stdout + r.stderr
    assert "待批准" in (proj / "GATES.md").read_text(encoding="utf-8")


def test_web_code_is_generated_and_works_once(tmp_path):
    """The code approves once, then it is burned."""
    script = _install(tmp_path)
    proj = _make_project(tmp_path, [("G0", "已批准", "spec.md", "（無）"),
                                   ("G6", "待批准", "spec.md", "（無）")])
    _write_evidence(proj, "spec.md")
    _write_review(proj, "G6")
    code = _make_code(tmp_path, "probe-proj", "G6")

    r = _run(script, ["web-approve", "probe-proj", "G6", "--code", code, "--secret", SECRET])
    assert r.returncode == 0, r.stdout + r.stderr
    assert "已批准" in (proj / "GATES.md").read_text(encoding="utf-8")

    # the same code a second time must not approve anything
    proj2 = _make_project(tmp_path, [("G0", "已批准", "spec.md", "（無）"),
                                      ("G6", "待批准", "spec.md", "（無）")])
    _write_evidence(proj2, "spec.md")
    _write_review(proj2, "G6")
    r2 = _run(script, ["web-approve", "probe-proj", "G6", "--code", code, "--secret", SECRET])
    assert r2.returncode != 0, r2.stdout
    assert "用過" in (r2.stdout + r2.stderr), r2.stdout + r2.stderr
    assert "待批准" in (proj2 / "GATES.md").read_text(encoding="utf-8")


def test_web_code_must_match(tmp_path):
    """A wrong code does not approve."""
    script = _install(tmp_path)
    proj = _make_project(tmp_path, [("G0", "已批准", "spec.md", "（無）"),
                                   ("G6", "待批准", "spec.md", "（無）")])
    _write_evidence(proj, "spec.md")
    _write_review(proj, "G6")
    _make_code(tmp_path, "probe-proj", "G6")
    r = _run(script, ["web-approve", "probe-proj", "G6", "--code", "ZZZZZZZZ", "--secret", SECRET])
    assert r.returncode != 0, r.stdout
    assert "不對" in (r.stdout + r.stderr), r.stdout + r.stderr
    assert "待批准" in (proj / "GATES.md").read_text(encoding="utf-8")


def test_web_code_expires(tmp_path):
    """An old code stops working."""
    script = _install(tmp_path)
    proj = _make_project(tmp_path, [("G0", "已批准", "spec.md", "（無）"),
                                   ("G6", "待批准", "spec.md", "（無）")])
    _write_evidence(proj, "spec.md")
    _write_review(proj, "G6")
    code = _make_code(tmp_path, "probe-proj", "G6")
    _age_code(tmp_path, "probe-proj", "G6")
    r = _run(script, ["web-approve", "probe-proj", "G6", "--code", code, "--secret", SECRET])
    assert r.returncode != 0, r.stdout
    assert "過期" in (r.stdout + r.stderr), r.stdout + r.stderr
    assert "待批准" in (proj / "GATES.md").read_text(encoding="utf-8")


def test_web_approval_still_needs_the_review_pack(tmp_path):
    """The code does not remove the blockers: no review pack, no approval."""
    script = _install(tmp_path)
    proj = _make_project(tmp_path, [("G0", "已批准", "spec.md", "（無）"),
                                   ("G6", "待批准", "spec.md", "（無）")])
    _write_evidence(proj, "spec.md")
    # no review pack written on purpose
    code = _make_code(tmp_path, "probe-proj", "G6")
    r = _run(script, ["web-approve", "probe-proj", "G6", "--code", code, "--secret", SECRET])
    assert r.returncode != 0, r.stdout
    assert "審核包" in (r.stdout + r.stderr), r.stdout + r.stderr
    assert "待批准" in (proj / "GATES.md").read_text(encoding="utf-8")


def test_web_approval_needs_the_previous_gate(tmp_path):
    """G6 cannot be approved before G5 - the gates run in order."""
    script = _install(tmp_path)
    # G5 is explicitly still 待批准 here
    proj = _make_project(tmp_path, [("G0", "已批准", "spec.md", ""),
                                   ("G5", "待批准", "spec.md", ""),
                                   ("G6", "待批准", "spec.md", "")])
    _write_evidence(proj, "spec.md")
    _write_review(proj, "G6")
    code = _make_code(tmp_path, "probe-proj", "G6")
    r = _run(script, ["web-approve", "probe-proj", "G6", "--code", code, "--secret", SECRET])
    assert r.returncode != 0, r.stdout
    assert "前一關" in (r.stdout + r.stderr), r.stdout + r.stderr
    assert "待批准" in (proj / "GATES.md").read_text(encoding="utf-8")


def test_web_approval_records_the_channel(tmp_path):
    """The approval says it came from the web, not from a terminal."""
    script = _install(tmp_path)
    proj = _make_project(tmp_path, [("G0", "已批准", "spec.md", "（無）"),
                                   ("G6", "待批准", "spec.md", "（無）")])
    _write_evidence(proj, "spec.md")
    _write_review(proj, "G6")
    code = _make_code(tmp_path, "probe-proj", "G6")
    r = _run(script, ["web-approve", "probe-proj", "G6", "--code", code, "--secret", SECRET])
    assert r.returncode == 0, r.stdout + r.stderr
    gates = (proj / "GATES.md").read_text(encoding="utf-8")
    assert "網頁" in gates, gates
    log = (proj / "logs" / "gate_approvals.jsonl").read_text(encoding="utf-8")
    entry = json.loads(log.strip().splitlines()[-1])
    assert entry["via"] == "web", entry
    assert entry["web_code_used"] is True, entry


def test_web_code_only_for_g6(tmp_path):
    """The PM cannot make a code for G0-G5."""
    script = _install(tmp_path)
    _make_project(tmp_path, [("G3", "待批准", "spec.md", "")])
    r = _run(script, ["web-code", "probe-proj", "G3"])
    assert r.returncode != 0, r.stdout
    assert "G6" in (r.stdout + r.stderr), r.stdout + r.stderr


def test_web_revoke_needs_the_shared_secret(tmp_path):
    """Revoking is the owner's action - the PM may not do it."""
    script = _install(tmp_path)
    proj = _make_project(tmp_path, [("G6", "已批准", "spec.md", "")])
    r = _run(script, ["web-revoke", "probe-proj", "G6", "--secret", "wrong-secret"])
    assert r.returncode != 0, r.stdout
    assert "密鑰" in (r.stdout + r.stderr), r.stdout + r.stderr
    assert "已批准" in (proj / "GATES.md").read_text(encoding="utf-8")


def test_web_revoke_undoes_the_approval(tmp_path):
    """A revoked gate goes back to 待批准 and says it came from the web."""
    script = _install(tmp_path)
    proj = _make_project(tmp_path, [("G6", "已批准", "spec.md", "")])
    _write_evidence(proj, "spec.md")
    r = _run(script, ["web-revoke", "probe-proj", "G6", "--secret", SECRET])
    assert r.returncode == 0, r.stdout + r.stderr
    gates = (proj / "GATES.md").read_text(encoding="utf-8")
    assert "| G6 |" in gates
    g6_line = [l for l in gates.splitlines() if l.startswith("| G6 |")][0]
    assert "待批准" in g6_line, g6_line
    log = (proj / "logs" / "gate_approvals.jsonl").read_text(encoding="utf-8")
    entry = json.loads(log.strip().splitlines()[-1])
    assert entry["action"] == "revoke", entry
    assert entry["via"] == "web", entry
