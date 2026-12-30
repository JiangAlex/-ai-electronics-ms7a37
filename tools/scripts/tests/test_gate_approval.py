"""Tests for gate_approve.py and the gate-approval plugin (temp git repo, fake gateway)."""
import asyncio
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

TOOLS = Path(__file__).resolve().parents[2]
REAL_ROOT = TOOLS.parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def ga(tmp_path, monkeypatch):
    mod = load("gate_approve", TOOLS / "scripts" / "gate_approve.py")
    root = tmp_path / "ws"
    proj = root / "projects" / "p1"
    shutil.copytree(REAL_ROOT / "projects" / "PROJECT_TEMPLATE", proj)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    subprocess.run(["git", "-C", str(root), "add", "."], check=True)
    subprocess.run(["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@t",
                    "commit", "-qm", "init"], check=True)
    monkeypatch.setattr(mod, "ROOT", root)
    monkeypatch.setattr(mod, "PROJECTS", root / "projects")
    monkeypatch.setattr(mod, "PM_ENV", tmp_path / "no.env")
    return mod, root, proj


def gate_status(mod, proj, gate):
    rows = mod.parse_rows((proj / "GATES.md").read_text(encoding="utf-8"))
    return rows[gate][1]


def set_cells(mod, proj, gate, evidence="", open_items=""):
    f = proj / "GATES.md"
    text = f.read_text(encoding="utf-8")
    i, cells = mod.parse_rows(text)[gate]
    cells[mod.COL_EVIDENCE], cells[mod.COL_OPEN] = evidence, open_items
    lines = text.splitlines()
    lines[i] = "| " + " | ".join(cells) + " |"
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")


def ready(mod, proj, gate):
    """Make a gate approvable: review package + one evidence file + no open items."""
    (proj / "reviews" / f"gate_review_{gate}_v0.1_20261207.md").write_text("review", encoding="utf-8")
    ev = proj / "00_requirements" / f"req_{gate}_v0.1_20261207.md"
    ev.write_text("req", encoding="utf-8")
    set_cells(mod, proj, gate, evidence=f"00_requirements/{ev.name}（說明）")
    if gate == "G0":
        # 2026-12-30: G0 also needs the product requirements answered
        pdec = load("predecisions", TOOLS / "workflow" / "predecisions.py")
        ids = [it["id"] for it in pdec.checklist(mod.ROOT, proj.name)["items"] if it["ask_by"] == "G0"]
        assert pdec.save(mod.ROOT, proj.name, {i: "交給團隊決定（之後不再問我）" for i in ids}, via="test")[0] == 200
    if gate == "G1":
        # 2026-12-30: G1 also needs the pre-decision checklist answered
        pdec = load("predecisions", TOOLS / "workflow" / "predecisions.py")
        ids = [it["id"] for it in pdec.checklist(mod.ROOT, proj.name)["items"]]
        code, _ = pdec.save(mod.ROOT, proj.name, {i: "交給團隊決定（之後不再問我）" for i in ids}, via="test")
        assert code == 200


def test_approve_g0_updates_row_log_and_commit(ga):
    mod, root, proj = ga
    ready(mod, proj, "G0")
    msg = mod.approve("p1", "g0", via="cli-tty")
    assert msg.startswith("✅") and "req_G0_v0.1_20261207.md" in msg
    cells = gate_status(mod, proj, "G0")
    assert cells[3] == "已批准" and cells[4] == "Alex Chiang" and cells[5]
    assert gate_status(mod, proj, "G1")[3] == "待批准"
    log = [json.loads(l) for l in (proj / "logs" / "gate_approvals.jsonl").read_text().splitlines()]
    assert log[0]["gate"] == "G0" and log[0]["via"] == "cli-tty" and log[0]["forced"] is False
    assert log[0]["review"] == "reviews/gate_review_G0_v0.1_20261207.md" and log[0]["review_sha256"]
    assert log[0]["evidence"] == [{"path": "00_requirements/req_G0_v0.1_20261207.md",
                                   "sha256": mod.sha256(proj / "00_requirements/req_G0_v0.1_20261207.md")}]
    out = subprocess.run(["git", "-C", str(root), "log", "-1", "--format=%an|%s"],
                         capture_output=True, text=True).stdout.strip()
    assert out == "Alex Chiang|p1: G0 approved by owner (cli-tty)"
    lines = (proj / "GATES.md").read_text(encoding="utf-8").splitlines()
    header = next(l for l in lines if l.startswith("| 關卡"))
    g0 = next(l for l in lines if l.startswith("| G0"))
    assert header.count("|") == g0.count("|")


def test_blockers_refuse_then_force(ga):
    mod, _, proj = ga
    set_cells(mod, proj, "G0", evidence="00_requirements/missing_v0.1.md", open_items="Q1 供電")
    with pytest.raises(mod.GateError) as e:
        mod.approve("p1", "G0", via="telegram")
    msg = str(e.value)
    assert "沒有審核包" in msg and "找不到" in msg and "待確認事項" in msg and "--force" in msg
    assert gate_status(mod, proj, "G0")[3] == "待批准"
    out = mod.approve("p1", "G0", via="telegram", force=True)
    assert "強制批准" in out
    entry = json.loads((proj / "logs" / "gate_approvals.jsonl").read_text().splitlines()[0])
    # 2026-12-30: the 4th blocker is the unanswered G0 product requirements
    assert entry["forced"] is True and entry["open_items"] == "Q1 供電" and len(entry["blockers"]) == 4
    assert any("產品需求還有" in b for b in entry["blockers"])


def test_show_lists_files_globs_and_meaning(ga):
    mod, _, proj = ga
    d = proj / "01_research" / "drafts"
    for n in ("part_lookup_search_A_1.md", "part_lookup_search_B_2.md"):
        (d / n).write_text(n, encoding="utf-8")
    abs_path = f"{proj}/01_research/drafts/part_lookup_search_A_1.md"
    set_cells(mod, proj, "G0", evidence=f"`{abs_path}`；01_research/drafts/part_lookup_search_*.md（庫）")
    out = mod.show("p1", "G0")
    assert "產品要做成什麼樣子" in out
    assert out.count("part_lookup_search_A_1.md") == 1 and "part_lookup_search_B_2.md" in out
    assert "沒有審核包" in out and "可以批准" not in out
    ready(mod, proj, "G0")
    assert "✓ 可以批准" in mod.show("p1", "G0")


def test_markdown_bold_in_evidence_cell(ga):
    """Regression 2026-12-08: '**' (Markdown bold) crashed glob on Python 3.11 in the gateway."""
    mod, _, proj = ga
    d = proj / "02_schematic" / "drafts"
    (d / "block_v0.1.md").write_text("b", encoding="utf-8")
    (proj / "01_research" / "drafts" / "ws28_arch.html").write_text("h", encoding="utf-8")
    set_cells(mod, proj, "G0", evidence="審核包**；02_schematic/drafts/block_v0.1.md（**須升版**）；"
                                       "**01_research/drafts/part_*.md**；`01_research/drafts/ws28_arch.html`")
    files = dict(mod.evidence_files(proj, mod.gate_status_cells(proj, "G0")[mod.COL_EVIDENCE])
                 if hasattr(mod, "gate_status_cells") else
                 mod.evidence_files(proj, gate_status(mod, proj, "G0")[mod.COL_EVIDENCE]))
    assert files["02_schematic/drafts/block_v0.1.md"] is not None
    assert files["01_research/drafts/ws28_arch.html"] is not None
    assert "01_research/drafts/part_*.md" in files  # glob with no match → listed as missing
    assert "找不到" in mod.show("p1", "G0")


def test_order_enforced_even_with_force_and_idempotent(ga):
    mod, _, proj = ga
    ready(mod, proj, "G1")
    with pytest.raises(mod.GateError, match="前一關 G0 還沒批准"):
        mod.approve("p1", "G1", via="cli-tty", force=True)
    ready(mod, proj, "G0")
    mod.approve("p1", "G0", via="telegram", evidence={"telegram_message_id": "42", "other": "x"})
    assert "沒有變更" in mod.approve("p1", "G0", via="telegram")
    assert mod.approve("p1", "G1", via="telegram").startswith("✅")


def test_telegram_evidence_kept_only_telegram_keys(ga):
    mod, _, proj = ga
    ready(mod, proj, "G0")
    mod.approve("p1", "G0", via="telegram", evidence={"telegram_message_id": "42", "evil": "x"})
    e = json.loads((proj / "logs" / "gate_approvals.jsonl").read_text().splitlines()[0])
    assert e["telegram_message_id"] == "42" and "evil" not in e


def test_bad_inputs(ga):
    mod, _, _ = ga
    for proj, gate in [("../etc", "G0"), ("PROJECT_TEMPLATE", "G0"), ("_x", "G0"), ("nope", "G0"),
                       ("p1", "G7"), ("p1", "X")]:
        with pytest.raises(mod.GateError):
            mod.approve(proj, gate, via="cli-tty")
    with pytest.raises(mod.GateError):
        mod.approve("p1", "G0", via="agent")


def test_status_flags_manual_approval(ga):
    mod, _, proj = ga
    f = proj / "GATES.md"
    f.write_text(f.read_text(encoding="utf-8").replace(
        "| G0 | 產品需求與規格 | 不可開始正式電路設計 | 待批准 |",
        "| G0 | 產品需求與規格 | 不可開始正式電路設計 | 已批准 |"), encoding="utf-8")
    assert "沒有批准紀錄" in mod.status("p1")


def test_cli_without_tty_is_refused(ga, monkeypatch, capsys):
    mod, _, proj = ga
    monkeypatch.setattr(mod.os, "open", lambda *a, **k: (_ for _ in ()).throw(OSError("no tty")))
    assert mod.main(["approve", "p1", "G0"]) == 2
    assert "沒有終端機" in capsys.readouterr().err
    assert gate_status(mod, proj, "G0")[3] == "待批准"


# ---- plugin ---------------------------------------------------------------

class FakeEvent:
    def __init__(self, text, user_id="1092944593", is_bot=False, chat_id="-100"):
        self.text = text
        self.message_id = "7"
        self.source = SimpleNamespace(platform=SimpleNamespace(value="telegram"), user_id=user_id,
                                      is_bot=is_bot, chat_id=chat_id, thread_id="1", chat_type="group")

    def is_command(self):
        return self.text.startswith("/")

    def get_command(self):
        return self.text.split()[0][1:].split("@")[0].lower()

    def get_command_args(self):
        return self.text.split(None, 1)[1] if " " in self.text else ""


class FakeAdapter:
    def __init__(self):
        self.sent = []

    async def send(self, chat_id, text, reply_to=None, metadata=None):
        self.sent.append((chat_id, text, reply_to))


class FakeGateway:
    def __init__(self):
        self.adapter = FakeAdapter()

    def _adapter_for_source(self, source):
        return self.adapter

    def _thread_metadata_for_source(self, source):
        return {"thread_id": source.thread_id}


@pytest.fixture
def plugin(ga, monkeypatch):
    mod, root, proj = ga
    pl = load("gate_approval_plugin", TOOLS / "plugins" / "gate-approval" / "__init__.py")
    monkeypatch.setattr(pl, "_load_gate_module", lambda: mod)
    monkeypatch.setenv("TELEGRAM_HOME_CHANNEL", "-100")
    return pl, mod, proj


def run_hook(pl, event):
    gw = FakeGateway()

    async def go():
        r = pl.gate_hook(event, gateway=gw)
        await asyncio.sleep(0.3)
        return r
    return asyncio.run(go()), gw.adapter.sent


def test_plugin_owner_approves(plugin):
    pl, mod, proj = plugin
    ready(mod, proj, "G0")
    r, sent = run_hook(pl, FakeEvent("/gate@TwPaPa02_bot approve p1 G0"))
    assert r["action"] == "skip"
    assert sent and sent[0][1].startswith("✅") and sent[0][2] == "7"
    e = json.loads((proj / "logs" / "gate_approvals.jsonl").read_text().splitlines()[0])
    assert e["via"] == "telegram" and e["telegram_user_id"] == "1092944593"


def test_plugin_show_and_force(plugin):
    pl, mod, proj = plugin
    r, sent = run_hook(pl, FakeEvent("/gate show p1 G0"))
    assert "沒有審核包" in sent[0][1]
    r, sent = run_hook(pl, FakeEvent("/gate approve p1 G0"))
    assert sent[0][1].startswith("❌ 還不能批准")
    r, sent = run_hook(pl, FakeEvent("/gate approve p1 G0 --force"))
    assert sent[0][1].startswith("✅") and "強制批准" in sent[0][1]
    r, sent = run_hook(pl, FakeEvent("/gate approve p1 G1 --yes"))
    assert "用法" in sent[0][1]


def test_plugin_rejects_non_owner_bot_and_other_chat(plugin):
    pl, mod, proj = plugin
    for ev in (FakeEvent("/gate approve p1 G0", user_id="999"),
               FakeEvent("/gate approve p1 G0", is_bot=True),
               FakeEvent("/gate approve p1 G0", chat_id="-555")):
        r, sent = run_hook(pl, ev)
        assert r["action"] == "skip" and sent == []
    assert gate_status(mod, proj, "G0")[3] == "待批准"


def test_plugin_ignores_other_messages_and_shows_usage(plugin):
    pl, _, _ = plugin
    assert pl.gate_hook(FakeEvent("hello"), gateway=FakeGateway()) is None
    assert pl.gate_hook(FakeEvent("/approve"), gateway=FakeGateway()) is None
    r, sent = run_hook(pl, FakeEvent("/gate"))
    assert "用法" in sent[0][1]
    r, sent = run_hook(pl, FakeEvent("/gate status p1"))
    assert "G0: 待批准" in sent[0][1]


# ---- PM approval (G0-G5) and owner revoke, 2026-12-10 ----------------------

def git_last(root):
    return subprocess.run(["git", "-C", str(root), "log", "-1", "--format=%an|%s"],
                          capture_output=True, text=True).stdout.strip()


def test_pm_approves_with_report_and_bot_commit(ga):
    mod, root, proj = ga
    ready(mod, proj, "G0")
    msg = mod.approve("p1", "G0", via="pm")
    assert msg.startswith("✅") and mod.PM_NAME in msg and "/gate revoke p1 G0" in msg
    cells = gate_status(mod, proj, "G0")
    assert cells[3] == "已批准" and cells[4] == mod.PM_NAME
    e = json.loads((proj / "logs" / "gate_approvals.jsonl").read_text().splitlines()[-1])
    assert e["by"] == mod.PM_NAME and e["via"] == "pm" and e["forced"] is False
    report = proj / e["report"]
    assert report.is_file() and e["report_sha256"] == mod.sha256(report)
    assert "req_G0_v0.1_20261207.md" in report.read_text(encoding="utf-8")
    assert git_last(root) == "ai-electronics gate-bot|p1: G0 approved by PM (pm)"
    # the report is not mistaken for a review package
    assert mod.latest_review(proj, "G0").name.startswith("gate_review_G0")
    assert mod.approve("p1", "G0", via="pm").startswith("p1 G0 已經是")


def test_pm_blocked_without_force_g6_and_order(ga):
    mod, _, proj = ga
    with pytest.raises(mod.GateError, match="PM 不能強制批准"):
        mod.approve("p1", "G0", via="pm")          # no review package / evidence
    with pytest.raises(mod.GateError, match="PM 不能強制"):
        mod.approve("p1", "G0", via="pm", force=True)
    ready(mod, proj, "G1")
    with pytest.raises(mod.GateError, match="前一關 G0"):
        mod.approve("p1", "G1", via="pm")
    with pytest.raises(mod.GateError, match="G6"):
        mod.approve("p1", "G6", via="pm")
    assert gate_status(mod, proj, "G0")[3] == "待批准"
    assert not (proj / "logs" / "gate_approvals.jsonl").exists()


def test_pm_approve_cli_requires_pm_profile(ga, monkeypatch, capsys, tmp_path):
    mod, _, proj = ga
    ready(mod, proj, "G0")
    pm_home = tmp_path / "profiles" / "orgarch"
    pm_home.mkdir(parents=True)
    monkeypatch.setattr(mod, "PM_HERMES_HOME", pm_home)
    monkeypatch.setenv("HERMES_HOME", str(tmp_path / "profiles" / "orgarch-rd"))
    assert mod.main(["pm-approve", "p1", "G0"]) == 2
    assert "只能由 PM" in capsys.readouterr().err
    monkeypatch.delenv("HERMES_HOME")
    assert mod.main(["pm-approve", "p1", "G0"]) == 2
    assert gate_status(mod, proj, "G0")[3] == "待批准"
    monkeypatch.setenv("HERMES_HOME", str(pm_home))
    assert mod.main(["pm-approve", "p1", "G0"]) == 0   # no tty needed
    assert gate_status(mod, proj, "G0")[4] == mod.PM_NAME


def test_owner_revoke_cascades_and_status(ga):
    mod, root, proj = ga
    for g in ("G0", "G1", "G2"):
        ready(mod, proj, g)
        mod.approve("p1", g, via="pm")
    msg = mod.revoke("p1", "G1", via="cli-tty")
    assert msg.startswith("↩️") and "G1、G2" in msg
    assert gate_status(mod, proj, "G0")[3] == "已批准"
    for g in ("G1", "G2"):
        c = gate_status(mod, proj, g)
        assert c[3] == "待批准" and c[4] == "" and c[5] == ""
    e = json.loads((proj / "logs" / "gate_approvals.jsonl").read_text().splitlines()[-1])
    assert e["action"] == "revoke" and e["gates"] == ["G1", "G2"] and e["by"] == "Alex Chiang"
    assert git_last(root) == "Alex Chiang|p1: G1 approval revoked by owner (cli-tty)"
    assert "沒有批准紀錄" not in mod.status("p1")
    assert mod.revoke("p1", "G1", via="cli-tty").startswith("p1 G1 不是")
    with pytest.raises(mod.GateError, match="只有老闆"):
        mod.revoke("p1", "G0", via="pm")
    # re-approval after revoke is logged again
    mod.approve("p1", "G1", via="pm")
    assert "G1: 已批准" in mod.status("p1") and "沒有批准紀錄" not in mod.status("p1")


def test_revoke_cli_requires_tty(ga, monkeypatch, capsys):
    mod, _, proj = ga
    ready(mod, proj, "G0")
    mod.approve("p1", "G0", via="pm")
    monkeypatch.setattr(mod.os, "open", lambda *a, **k: (_ for _ in ()).throw(OSError("no tty")))
    assert mod.main(["revoke", "p1", "G0"]) == 2
    assert gate_status(mod, proj, "G0")[3] == "已批准"


def test_plugin_owner_revokes_and_non_owner_cannot(plugin):
    pl, mod, proj = plugin
    ready(mod, proj, "G0")
    mod.approve("p1", "G0", via="pm")
    r, sent = run_hook(pl, FakeEvent("/gate revoke p1 G0", user_id="999"))
    assert sent == [] and gate_status(mod, proj, "G0")[3] == "已批准"
    r, sent = run_hook(pl, FakeEvent("/gate revoke p1 G0"))
    assert sent[0][1].startswith("↩️") and gate_status(mod, proj, "G0")[3] == "待批准"
    e = json.loads((proj / "logs" / "gate_approvals.jsonl").read_text().splitlines()[-1])
    assert e["via"] == "telegram" and e["telegram_user_id"] == "1092944593"
