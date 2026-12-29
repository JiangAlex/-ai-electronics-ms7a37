"""project_delete.py end to end, in a sandbox (2026-12-28, owner; Redmine #164).

A sandbox workstation under tmp_path: its own copy of the tools, its own git
repo, its own projects, its own HOME (so its own EasyEDA folder) and its own
secret. The real projects, the real EasyEDA folders and the real repo are
never touched.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

REAL = Path(__file__).resolve().parents[3]
P = "demo-a"
OTHER = "demo-b"
SECRET = "test-secret-not-the-real-one"


def _sha_tree(base: Path, skip=(".pio", "__pycache__")) -> dict:
    out = {}
    for dirpath, dirnames, files in os.walk(base):
        dirnames[:] = [d for d in dirnames if d not in skip]
        for f in files:
            p = Path(dirpath) / f
            out[str(p.relative_to(base))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


@pytest.fixture
def sbx(tmp_path):
    ws, home = tmp_path / "ws", tmp_path / "home"
    (ws / "tools/scripts").mkdir(parents=True)
    for f in ("project_delete.py", "gate_web.py", "gate_approve.py", "profile_names.py", "change_tool.py",
              "netlist_diff.py", "bom_check.py"):
        if (REAL / "tools/scripts" / f).exists():
            shutil.copy2(REAL / "tools/scripts" / f, ws / "tools/scripts" / f)
    shutil.copy2(REAL / "host_overrides.json", ws / "host_overrides.json")
    for name in (P, OTHER, "PROJECT_TEMPLATE"):
        d = ws / "projects" / name
        (d / "02_schematic/drafts").mkdir(parents=True)
        (d / "README.md").write_text(f"# {name}\n", encoding="utf-8")
        (d / "02_schematic/drafts/sch_v0.1.md").write_text("schematic\n", encoding="utf-8")
    pa = ws / "projects" / P
    (pa / "05_firmware/repo/.pio/build").mkdir(parents=True)
    (pa / "05_firmware/repo/.pio/build/firmware.bin").write_bytes(b"\0" * 200_000)   # build artifact
    (pa / "05_firmware/repo/src").mkdir(parents=True)
    (pa / "05_firmware/repo/src/main.cpp").write_text("int main(){}\n", encoding="utf-8")
    (pa / "logs").mkdir()
    (pa / "logs/gate_approvals.jsonl").write_text('{"gate": "G0"}\n', encoding="utf-8")
    (pa / ".gitignore").write_text("05_firmware/repo/\n", encoding="utf-8")
    q = ws / "logs/queue"
    for d in ("requests", "answers", "questions", "pending", "archive"):
        (q / d).mkdir(parents=True)
    for proj, name in ((P, f"gate-{P}-g1"), (OTHER, f"gate-{OTHER}-g1")):
        (q / "requests" / f"{name}.json").write_text(json.dumps({"name": name, "project": proj}), encoding="utf-8")
        (q / f"{name}.state.json").write_text(json.dumps({"name": name, "project": proj, "status": "done",
                                                          "pid": 1}), encoding="utf-8")
        (q / name).mkdir()
        (q / name / "baton.log").write_text("log\n", encoding="utf-8")
        (q / f"{name}.runner.log").write_text("runner\n", encoding="utf-8")
        (q / "answers" / f"{name}__G1.json").write_text("{}", encoding="utf-8")
    (q / "archive" / f"gate-{P}-g0").mkdir()
    (q / "archive" / f"gate-{P}-g0" / "state.json").write_text("{}", encoding="utf-8")
    ez = home / "Documents/EasyEDA-Pro/projects"
    for e in (f"{P}-g2-draft", f"{P}-g2-draft_backup", "unrelated"):
        (ez / e).mkdir(parents=True)
        (ez / e / "project.json").write_text(e, encoding="utf-8")
    git_env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    (ws / ".gitignore").write_text("logs/\nbackups/\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(ws)], check=True, env=git_env)
    subprocess.run(["git", "-C", str(ws), "add", "-A"], check=True, env=git_env)
    subprocess.run(["git", "-C", str(ws), "commit", "-qm", "sandbox"], check=True, env=git_env)
    (pa / "02_schematic/drafts/agent_output_untracked.md").write_text("not in git\n", encoding="utf-8")
    pm = json.loads((ws / "host_overrides.json").read_text("utf-8"))["profile_names"]["orgarch"]
    (tmp_path / ".hermes/profiles" / pm).mkdir(parents=True)
    return {"ws": ws, "home": home, "ez": ez, "q": q, "pa": pa, "tmp": tmp_path, "pm": pm}


def run(sbx, *args, hermes_home=None, secret=SECRET):
    env = dict(os.environ, HOME=str(sbx["home"]), ORGARCH_WEB_GATE_SECRET=secret)
    env.pop("HERMES_HOME", None)
    if hermes_home:
        env["HERMES_HOME"] = str(hermes_home)
    r = subprocess.run([sys.executable, str(sbx["ws"] / "tools/scripts/project_delete.py"), *args],
                       capture_output=True, text=True, env=env, cwd=str(sbx["ws"]), timeout=120)
    return r.returncode, (r.stdout + r.stderr).strip()


def code(sbx, project=P):
    rc, out = run(sbx, "code", project)
    assert rc == 0, out
    return out.splitlines()[-1].strip()


def preview(sbx, *extra):
    rc, out = run(sbx, "preview", P, "--json", *extra)
    assert rc == 0, out
    return json.loads(out)


def git(sbx, *args):
    return subprocess.run(["git", "-C", str(sbx["ws"]), *args], capture_output=True, text=True).stdout


# ---------------------------------------------------------------- preview
def test_preview_lists_and_does_not_touch_anything(sbx):
    before = _sha_tree(sbx["ws"] / "projects")
    pv = preview(sbx)
    assert pv["blockers"] == []
    assert pv["excluded_build_bytes"] >= 200_000 and pv["bytes"] < 200_000
    assert sorted(pv["easyeda_candidates"]) == [f"{P}-g2-draft", f"{P}-g2-draft_backup"]
    assert pv["easyeda_selected"] == []
    assert any(f"gate-{P}-g1" in x for x in pv["queue_items"])
    assert not any(OTHER in x for x in pv["queue_items"])
    assert not any("archive" in x for x in pv["queue_items"])
    assert _sha_tree(sbx["ws"] / "projects") == before


# ---------------------------------------------------------------- refusals
def test_only_the_owner_cli_or_pm_can_make_a_delete_code(sbx):
    rc, out = run(sbx, "code", P, hermes_home=sbx["tmp"] / ".hermes/profiles/ms7a37-rd")
    assert rc != 0 and "其他角色" in out


def test_wrong_name_wrong_code_or_a_g6_code_delete_nothing(sbx):
    c = code(sbx)
    assert "不一樣" in run(sbx, "delete", P, "--confirm-name", OTHER, "--code", c)[1]
    assert "確認碼不對" in run(sbx, "delete", P, "--confirm-name", P, "--code", "00000000")[1]
    # a G6 code is a different kind and can never delete. A G6 code exists only
    # once G5 is approved (2026-12-29), so give the other project that state.
    head = "| 關卡 | 內容 | 未批准時 | 狀態 | 批准人 | 批准日期 | AI 草稿 / 證據 | 待確認事項 |\n|---|---|---|---|---|---|---|---|\n"
    rows = "".join(f"| G{i} | g | x | {'已批准' if i < 6 else '待批准'} | t | | x | |\n" for i in range(7))
    (sbx["ws"] / "projects" / OTHER / "GATES.md").write_text(head + rows, encoding="utf-8")
    env = dict(os.environ, HOME=str(sbx["home"]))
    env.pop("HERMES_HOME", None)
    g6 = subprocess.run([sys.executable, str(sbx["ws"] / "tools/scripts/gate_approve.py"), "web-code", OTHER, "G6"],
                        capture_output=True, text=True, env=env, cwd=str(sbx["ws"])).stdout.splitlines()[-1].strip()
    assert len(g6) == 8, g6
    rc, out = run(sbx, "delete", OTHER, "--confirm-name", OTHER, "--code", g6)
    assert rc != 0 and "確認碼" in out
    assert sbx["pa"].is_dir() and (sbx["ws"] / "projects" / OTHER).is_dir()


def test_the_template_cannot_be_deleted(sbx):
    rc, out = run(sbx, "preview", "PROJECT_TEMPLATE")
    assert "範本" in out


@pytest.mark.parametrize("case", ["running", "waiting", "pending", "change", "change_no_gates", "wired_in",
                                  "wired_out", "foreign_ez"])
def test_blockers(sbx, case):
    extra = []
    st = sbx["q"] / f"gate-{P}-g1.state.json"
    if case == "running":
        st.write_text(json.dumps({"name": f"gate-{P}-g1", "project": P, "status": "running", "pid": os.getpid()}))
    elif case == "waiting":
        st.write_text(json.dumps({"name": f"gate-{P}-g1", "project": P, "status": "waiting_owner"}))
    elif case == "pending":
        (sbx["q"] / "pending" / "x.json").write_text(json.dumps({"queue": f"gate-{P}-g1"}))
    elif case in ("change", "change_no_gates"):
        if case == "change":
            (sbx["pa"] / "GATES.md").write_text("# GATES\n", encoding="utf-8")
        (sbx["pa"] / "logs/changes").mkdir(parents=True)
        (sbx["pa"] / "logs/changes/CR-001_20261228.json").write_text(json.dumps({"id": "CR-001", "status": "in_progress"}))
    elif case == "wired_in":
        (sbx["ws"] / "tools/x.py").symlink_to(sbx["pa"] / "README.md")
    elif case == "wired_out":
        (sbx["pa"] / "engine.py").symlink_to(sbx["ws"] / "tools/scripts/gate_web.py")
    elif case == "foreign_ez":
        extra = ["--easyeda", "unrelated"]
    pv = preview(sbx, *extra)
    assert pv["blockers"], case
    c = code(sbx)
    rc, out = run(sbx, "delete", P, "--confirm-name", P, "--code", c, *extra)
    assert rc != 0 and "還不能刪" in out
    assert sbx["pa"].is_dir()


def test_an_agent_cannot_delete_restore_or_purge(sbx):
    c = code(sbx)
    other = sbx["tmp"] / ".hermes/profiles" / sbx["pm"]
    for args in (("delete", P, "--confirm-name", P, "--code", c), ("restore", "backups/x.tar.gz"),
                 ("purge", "backups/x.tar.gz")):
        rc, out = run(sbx, *args, hermes_home=other)
        assert rc != 0 and "老闆自己的終端機" in out
    assert sbx["pa"].is_dir()


def test_the_web_channel_needs_the_secret(sbx):
    c = code(sbx)
    rc, out = run(sbx, "web-delete", P, "--confirm-name", P, "--code", c, "--secret", "nope")
    assert rc != 0 and "共享密鑰" in out and sbx["pa"].is_dir()


# ---------------------------------------------------------------- stage 1, restore, stage 2
def test_delete_restore_purge(sbx):
    ez_keep = (sbx["ez"] / f"{P}-g2-draft_backup" / "project.json").read_text()
    before = _sha_tree(sbx["pa"])
    before_queue = (sbx["q"] / f"gate-{P}-g1" / "baton.log").read_text()
    c = code(sbx)
    rc, out = run(sbx, "web-delete", P, "--confirm-name", P, "--code", c, "--secret", SECRET,
                  "--easyeda", f"{P}-g2-draft")
    assert rc == 0, out
    # the originals are gone; the other project and the unticked folder stay
    assert not sbx["pa"].exists()
    assert not (sbx["q"] / f"gate-{P}-g1").exists() and not (sbx["q"] / "requests" / f"gate-{P}-g1.json").exists()
    assert (sbx["q"] / f"gate-{OTHER}-g1").is_dir() and (sbx["q"] / "requests" / f"gate-{OTHER}-g1.json").exists()
    assert (sbx["q"] / "archive" / f"gate-{P}-g0").is_dir(), "the archive is history and stays"
    assert not (sbx["ez"] / f"{P}-g2-draft").exists()
    assert (sbx["ez"] / f"{P}-g2-draft_backup" / "project.json").read_text() == ez_keep
    assert (sbx["ez"] / "unrelated").is_dir()
    # the backup: private, checked, no build artifacts
    tars = list((sbx["ws"] / "backups").glob("deleted_*/demo-a.tar.gz"))
    assert len(tars) == 1
    tar = tars[0]
    assert oct(tar.stat().st_mode)[-3:] == "600" and oct(tar.parent.stat().st_mode)[-3:] == "700"
    names = tarfile.open(tar).getnames()
    assert not any("/.pio/" in n for n in names)
    assert "projects/demo-a/02_schematic/drafts/agent_output_untracked.md" in names
    assert f"easyeda/{P}-g2-draft/project.json" in names
    man = json.loads(tar.with_name("demo-a.manifest.json").read_text())
    assert man["purge_after"] > man["deleted_at"][:10]
    # git: one commit, only this project's tracked files
    assert "project deleted" in git(sbx, "log", "-1", "--format=%s")
    changed = git(sbx, "show", "--name-only", "--format=", "HEAD").split()
    assert changed and all(x.startswith(f"projects/{P}/") for x in changed)
    log = [json.loads(l) for l in (sbx["ws"] / "logs/project_deletions.jsonl").read_text().splitlines()]
    assert log[-1]["action"] == "delete" and log[-1]["via"] == "web"
    # the code is burned
    assert "用過" in run(sbx, "web-delete", P, "--confirm-name", P, "--code", c, "--secret", SECRET)[1] \
        or "沒有這個專案" in run(sbx, "web-delete", P, "--confirm-name", P, "--code", c, "--secret", SECRET)[1]

    # restore: same bytes back, untracked stays untracked, tracked comes back committed
    rel = str(tar.relative_to(sbx["ws"]))
    rc, out = run(sbx, "restore", rel)
    assert rc == 0, out
    assert _sha_tree(sbx["pa"]) == before
    assert (sbx["q"] / f"gate-{P}-g1" / "baton.log").read_text() == before_queue
    assert (sbx["ez"] / f"{P}-g2-draft" / "project.json").exists()
    status = git(sbx, "status", "--short", "--", f"projects/{P}")
    assert status.strip() == f"?? projects/{P}/02_schematic/drafts/agent_output_untracked.md", status
    assert "project restored" in git(sbx, "log", "-1", "--format=%s")
    assert "已經存在" in run(sbx, "restore", rel)[1], "restore must never overwrite"

    # stage 2: not before the retention period unless --now
    rc, out = run(sbx, "purge", rel)
    assert rc != 0 and "保留期" in out and tar.exists()
    rc, out = run(sbx, "purge", rel, "--now")
    assert rc == 0, out
    assert not tar.exists() and not tar.with_name("demo-a.manifest.json").exists()
    log = [json.loads(l) for l in (sbx["ws"] / "logs/project_deletions.jsonl").read_text().splitlines()]
    assert [x["action"] for x in log] == ["delete", "restore", "purge"] and log[-1]["early"] is True


def test_a_tampered_backup_is_not_restored(sbx):
    c = code(sbx)
    assert run(sbx, "delete", P, "--confirm-name", P, "--code", c)[0] == 0
    tar = next((sbx["ws"] / "backups").glob("deleted_*/demo-a.tar.gz"))
    with open(tar, "ab") as f:
        f.write(b"x")
    rc, out = run(sbx, "restore", str(tar.relative_to(sbx["ws"])))
    assert rc != 0 and "sha256" in out and not sbx["pa"].exists()


def test_only_backups_under_backups_can_be_restored_or_purged(sbx, tmp_path):
    outside = tmp_path / "evil.tar.gz"
    outside.write_bytes(b"x")
    for cmd in ("restore", "purge"):
        rc, out = run(sbx, cmd, str(outside))
        assert rc != 0 and "不是 backups/" in out


# ---------------------------------------------------------------- through the engine (what the page calls)
def test_the_page_chain_previews_deletes_lists_and_restores(sbx, monkeypatch):
    import importlib.util
    (sbx["ws"] / "tools/workflow").mkdir()
    for f in (REAL / "tools/workflow").glob("*.py"):
        shutil.copy2(f, sbx["ws"] / "tools/workflow" / f.name)
    monkeypatch.setenv("HOME", str(sbx["home"]))
    monkeypatch.setenv("ORGARCH_WEB_GATE_SECRET", SECRET)
    monkeypatch.delenv("HERMES_HOME", raising=False)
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
    assert qc.ROOT == sbx["ws"]
    rc, body = qc.project_delete_preview(P, [])
    assert rc == 200 and body["preview"]["blockers"] == []
    assert qc.project_delete_preview("../x", [])[0] == 400
    assert qc.project_delete_web(P, P, "", [])[0] == 400                       # no code
    assert qc.project_delete_web(P, P, "00000000", [])[0] == 400               # wrong code
    assert sbx["pa"].is_dir()
    c = code(sbx)
    rc, msg = qc.project_delete_web(P, P, c, [f"{P}-g2-draft"])
    assert rc == 200, msg
    assert not sbx["pa"].exists() and not (sbx["ez"] / f"{P}-g2-draft").exists()
    rows = qc.project_deleted_list()
    assert len(rows) == 1 and rows[0]["project"] == P and rows[0]["restorable"]
    assert qc.project_restore_web("../../etc/x.tar.gz")[0] == 400
    rc, msg = qc.project_restore_web(rows[0]["backup"])
    assert rc == 200, msg
    assert sbx["pa"].is_dir() and (sbx["ez"] / f"{P}-g2-draft").is_dir()
    assert qc.project_deleted_list()[0]["restorable"] is False
    audit = [json.loads(l) for l in (sbx["ws"] / "logs/queue/approvals_audit.jsonl").read_text().splitlines()]
    assert {a["source"] for a in audit} >= {"web_gui_project_delete", "web_gui_project_restore"}
