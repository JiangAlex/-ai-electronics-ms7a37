"""Change requests for gates that are already approved (2026-12-26, owner).

Design: docs/change_flow_design_v0.1_20261226.md. The owner decided:
  1. the PM drafts the change request;
  2. the owner approves it on the 8766 page, and a DECISIONS.md row is written;
  3. returns stay at 2 per gate;  4. later gates are NOT merged;
  5. one backup per change request.

The rule: go back to the gate where the problem is, approve every later
gate again in order, and let the later gates verify only what the change
can affect. These tests run the real tools/scripts/change_tool.py and
gate_approve.py in a temporary tree (its own git repo), so the real
projects are never touched.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
SECRET = "test-change-secret-0123456789"
PROJ = "probe-proj"
SCRIPTS = ("change_tool.py", "gate_approve.py", "profile_names.py", "bom_check.py", "gate_web.py", "netlist_diff.py")
HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))


def _row(gate, status):
    return f"| {gate} | 內容 {gate} | 未批准時 | {status} | PM | 2026-12-20 | spec_v0.1_20260101.md |  | |"


@pytest.fixture()
def tree(tmp_path):
    t = tmp_path / "root"
    sdir = t / "tools" / "scripts"
    sdir.mkdir(parents=True)
    for s in SCRIPTS:
        if (ROOT / "tools" / "scripts" / s).exists():
            shutil.copy(ROOT / "tools" / "scripts" / s, sdir / s)
    shutil.copy(ROOT / "host_overrides.json", t / "host_overrides.json")
    p = t / "projects" / PROJ
    for d in ("00_requirements", "01_research/drafts", "02_schematic/drafts", "03_pcb/drafts",
              "04_mechanical/drafts", "07_manufacturing/drafts", "reviews", "logs"):
        (p / d).mkdir(parents=True, exist_ok=True)
    status = {"G0": "已批准", "G1": "已批准", "G2": "已批准", "G3": "已批准", "G4": "已批准",
              "G5": "待批准", "G6": "待批准"}
    (p / "GATES.md").write_text("\n".join(
        ["| 關卡 | 內容 | 未批准時 | 狀態 | 批准人 | 批准日期 | AI 草稿 / 證據 | 待確認事項 |",
         "|---|---|---|---|---|---|---|---|"] + [_row(g, s) for g, s in status.items()]) + "\n", encoding="utf-8")
    (p / "spec_v0.1_20260101.md").write_text("# spec\n", encoding="utf-8")
    (p / "DECISIONS.md").write_text(
        "# 設計決策紀錄\n\n| 編號 | 日期 | 決策 | 理由 / 替代方案 | 提出者 | 老闆確認 |\n|---|---|---|---|---|---|\n"
        "| D-001 | 2026-12-20 | 測試 | — | 老闆／已確認 |\n", encoding="utf-8")
    with open(p / "logs" / "gate_approvals.jsonl", "w", encoding="utf-8") as f:
        for g in ("G0", "G1", "G2", "G3", "G4"):
            f.write(json.dumps({"time": "2026-12-20T10:00:00", "action": "approve", "project": PROJ, "gate": g,
                                "by": "PM", "review": f"reviews/gate_review_{g}_v0.1_20260101.md",
                                "review_sha256": "ab" * 32}) + "\n")
    # an EasyEDA project folder to back up (G2/G3 are in the chain)
    eda = tmp_path / "eda" / f"{PROJ}-draft"
    eda.mkdir(parents=True)
    (eda / f"{PROJ}-draft.eprj3").write_text("x", encoding="utf-8")
    # baseline versions of the files the gates produce
    for rel in ("02_schematic/drafts/schematic_v0.1_20260101.md", "03_pcb/drafts/pcb_v0.1_20260101.md",
                "03_pcb/drafts/pcb_parity_v0.1_20260101.json", "04_mechanical/drafts/mechanical_v0.1_20260101.md",
                "02_schematic/drafts/design_netlist_g2_v0.1_20260101.json"):
        (p / rel).write_text("{}" if rel.endswith(".json") else "# v0.1\n", encoding="utf-8")
    old = time.time() - 3600
    for f in p.rglob("*_v0.1_20260101.*"):
        os.utime(f, (old, old))
    (t.parent / ".hermes" / "profiles" / "ms7a37-pm").mkdir(parents=True, exist_ok=True)
    for cmd in (["git", "init", "-q"], ["git", "config", "user.email", "t@t"], ["git", "config", "user.name", "t"],
                ["git", "add", "-A"], ["git", "commit", "-qm", "init"]):
        subprocess.run(cmd, cwd=str(t), check=True, capture_output=True, timeout=60)
    return {"root": t, "proj": p, "eda": eda}


def ct(tree, *args, secret=SECRET):
    env = dict(os.environ, ORGARCH_WEB_GATE_SECRET=secret)
    r = subprocess.run([sys.executable, str(tree["root"] / "tools" / "scripts" / "change_tool.py"), *args],
                       capture_output=True, text=True, cwd=str(tree["root"]), env=env, timeout=120)
    return r.returncode, (r.stdout + r.stderr)


def new_t1(tree):
    return ct(tree, "new", PROJ, "--found-at", "G5", "--impact", "T1", "--reason", "R16 停產",
              "--change", "R16 換同規格料號", "--easyeda", str(tree["eda"]))


def load(tree, cid="CR-001"):
    return json.loads(next((tree["proj"] / "logs" / "changes").glob(f"{cid}_*.json")).read_text(encoding="utf-8"))


def gate_status(tree):
    txt = (tree["proj"] / "GATES.md").read_text(encoding="utf-8")
    return dict(re.findall(r"^\| (G\d) \|[^|]*\|[^|]*\| (\S+) \|", txt, re.M))


def test_new_draft_has_default_verification_and_baseline(tree):
    rc, out = new_t1(tree)
    assert rc == 0, out
    cr = load(tree)
    assert cr["status"] == "draft" and cr["start_gate"] == "G2"
    assert cr["verify"] == {"G3": ["parity", "drc", "bom"], "G4": ["bom"], "G5": ["full"]}
    assert set(cr["baseline"]) == {"G2", "G3", "G4"}  # G5 was never approved
    assert gate_status(tree)["G2"] == "已批准", "a draft must not revoke anything"


def test_only_the_owner_web_channel_can_approve(tree):
    new_t1(tree)
    rc, out = ct(tree, "web-approve", PROJ, "CR-001", "--secret", "wrong", secret=SECRET)
    assert rc != 0 and "密鑰" in out
    assert load(tree)["status"] == "draft"


def test_approval_writes_decision_backs_up_and_revokes_from_the_start_gate(tree):
    new_t1(tree)
    rc, out = ct(tree, "web-approve", PROJ, "CR-001", "--secret", SECRET)
    assert rc == 0, out
    cr = load(tree)
    assert cr["status"] == "in_progress" and cr["decision"] == "D-002"
    dec = (tree["proj"] / "DECISIONS.md").read_text(encoding="utf-8")
    assert "| D-002 |" in dec and "核准變更單 CR-001" in dec and "8766 網頁核准" in dec
    st = gate_status(tree)
    assert [st[g] for g in ("G1", "G2", "G3", "G4")] == ["已批准", "待批准", "待批准", "待批准"]
    log = [json.loads(x) for x in (tree["proj"] / "logs" / "gate_approvals.jsonl").read_text().splitlines()]
    assert log[-1]["action"] == "revoke" and log[-1]["change"] == "CR-001" and log[-1]["via"] == "web"
    snap = tree["root"] / cr["snapshot"]["file"]
    assert snap.exists() and (snap.parent / (snap.name + ".sha256")).exists()
    assert any(m.startswith("easyeda:") for m in cr["snapshot"]["members"])


def test_one_change_in_progress_at_a_time_and_only_drafts_are_decided(tree):
    new_t1(tree)
    ct(tree, "web-approve", PROJ, "CR-001", "--secret", SECRET)
    rc, out = ct(tree, "web-approve", PROJ, "CR-001", "--secret", SECRET)
    assert rc != 0 and "只有草稿" in out
    ct(tree, "new", PROJ, "--found-at", "G4", "--impact", "T5", "--reason", "r", "--change", "c")
    rc, out = ct(tree, "web-approve", PROJ, "CR-002", "--secret", SECRET)
    assert rc != 0 and "進行中" in out


def test_reject_revokes_nothing(tree):
    new_t1(tree)
    rc, out = ct(tree, "web-reject", PROJ, "CR-001", "--secret", SECRET, "--reason", "不用改")
    assert rc == 0, out
    assert load(tree)["status"] == "rejected"
    assert gate_status(tree)["G2"] == "已批准"


def test_a_gate_in_the_change_needs_its_change_report_before_approval(tree):
    new_t1(tree)
    ct(tree, "web-approve", PROJ, "CR-001", "--secret", SECRET)
    sys.path.insert(0, str(tree["root"] / "tools" / "scripts"))
    for m in ("change_tool", "gate_approve", "profile_names"):
        sys.modules.pop(m, None)
    import gate_approve as ga
    blockers = ga.gate_info(PROJ, "G3")["blockers"]
    assert any("CR-001" in b and "change_CR-001_G3" in b for b in blockers), blockers
    (tree["proj"] / "03_pcb/drafts/change_CR-001_G3_v0.1_20260102.md").write_text("# r\n", encoding="utf-8")
    assert not any("CR-001" in b for b in ga.gate_info(PROJ, "G3")["blockers"])
    # G5 runs its normal request ("full"): no change report demanded
    assert not any("CR-001" in b for b in ga.gate_info(PROJ, "G5")["blockers"])
    for m in ("change_tool", "gate_approve", "profile_names"):
        sys.modules.pop(m, None)
    sys.path.remove(str(tree["root"] / "tools" / "scripts"))


def test_close_needs_every_gate_of_the_chain_approved_again(tree):
    new_t1(tree)
    ct(tree, "web-approve", PROJ, "CR-001", "--secret", SECRET)
    rc, out = ct(tree, "close", PROJ, "CR-001")
    assert rc != 0 and "G2" in out
    g = tree["proj"] / "GATES.md"
    g.write_text(re.sub(r"^(\| G[2-5] \|[^|]*\|[^|]*\|) 待批准 \|", r"\1 已批准 |", g.read_text(), flags=re.M))
    rc, out = ct(tree, "close", PROJ, "CR-001")
    assert rc == 0, out
    assert load(tree)["status"] == "closed"


@pytest.fixture()
def qc_in_tree(tree, monkeypatch):
    import queue_core as qc
    monkeypatch.setattr(qc, "ROOT", tree["root"])
    monkeypatch.setattr(qc, "STATE_DIR", tree["root"] / "logs" / "queue")
    monkeypatch.setattr(qc, "REQUESTS_DIR", tree["root"] / "logs" / "queue" / "requests")
    monkeypatch.setattr(qc, "BOM_CHECK", tree["root"] / "tools" / "scripts" / "bom_check.py")
    monkeypatch.setattr(qc, "_CT", None)
    (tree["root"] / "logs" / "queue" / "requests").mkdir(parents=True, exist_ok=True)
    new_t1(tree)
    rc, out = ct(tree, "web-approve", PROJ, "CR-001", "--secret", SECRET)
    assert rc == 0, out
    real = qc.read_gate_rows

    def rows_for(gate):
        r = real(PROJ)
        for k in r:
            if qc.GATE_TABLE_ORDER.index(k) < qc.GATE_TABLE_ORDER.index(gate):
                r[k] = dict(r[k], status="已批准")
        return r
    yield qc, rows_for
    monkeypatch.setattr(qc, "_CT", None)


def _build(qc, rows_for, monkeypatch, gate):
    monkeypatch.setattr(qc, "read_gate_rows", lambda p: rows_for(gate))
    return qc.build_gate_request(PROJ, gate)["stages"][0]


def test_start_gate_writes_new_versions_and_a_change_report(qc_in_tree, monkeypatch):
    qc, rows_for = qc_in_tree
    s = _build(qc, rows_for, monkeypatch, "G2")
    names = [Path(p).name for p in s["produces"]]
    assert any(n.startswith("schematic_v0.2_") for n in names), names
    assert any(n.startswith("change_CR-001_G2_v0.1_") for n in names), names
    assert not any("_v0.1_20260101" in n for n in names), "the approved version must not be overwritten"
    assert "【變更單 CR-001｜G2 修改模式" in s["work_prompt"]
    assert "netlist_diff.py" in s["work_prompt"]


def test_later_gate_only_verifies_the_approved_items(qc_in_tree, monkeypatch):
    qc, rows_for = qc_in_tree
    s = _build(qc, rows_for, monkeypatch, "G3")
    assert [sp["label"] for sp in s["work_steps"]] == ["變更驗證（CR-001）"]
    names = [Path(p).name for p in s["produces"]]
    assert any(n.startswith("pcb_parity_v0.2_") for n in names)
    assert any(n.startswith("pcb_drc_v0.1_") for n in names)
    assert any(n.startswith("bom_g3_") for n in names)
    assert names[-1].startswith("change_CR-001_G3_")
    assert not any(n.startswith(("pcb_place_check", "pcb_rf_power", "pcb_outline")) for n in names), \
        "T1 does not ask for placement or RF/Power"
    kinds = {Path(c["file"]).name.split("_v")[0]: set(c) - {"file"} for c in s["work_steps"][0]["checks"]}
    assert "json_eq" in kinds["pcb_parity"] and "bom_gate" in kinds["bom_g3"] and "absent" in kinds["change_CR-001_G3"]
    assert "老闆的退回修改指示檔" not in s["work_steps"][0]["prompt"], "old G3 redo notes must not leak in"


def test_full_gate_keeps_its_normal_request_with_the_change_note(qc_in_tree, monkeypatch):
    qc, rows_for = qc_in_tree
    s = _build(qc, rows_for, monkeypatch, "G5")
    assert "【變更單 CR-001｜G5 這一關依變更單走完整流程" in s["work_prompt"]


def test_the_new_version_is_stable_across_rebuilds(qc_in_tree, monkeypatch):
    qc, rows_for = qc_in_tree
    first = _build(qc, rows_for, monkeypatch, "G3")["produces"]
    time.sleep(1.1)
    for p in first:  # the step writes its files
        f = qc.ROOT / p
        f.write_text("{}" if p.endswith(".json") else "x", encoding="utf-8")
    again = _build(qc, rows_for, monkeypatch, "G3")["produces"]
    assert first == again, "pressing start again must not bump the version a second time"


def test_netlist_diff_reports_the_touched_parts(tmp_path):
    a, b = tmp_path / "a.json", tmp_path / "b.json"
    a.write_text(json.dumps({"pins": {"U1-1": "GND", "R1-1": "VCC", "R1-2": "EN"}, "nc": ["U1-8"]}))
    b.write_text(json.dumps({"pins": {"U1-1": "GND", "R1-1": "VCC", "R1-2": "EN2", "C9-1": "GND", "U1-8": "X"},
                             "nc": []}))
    r = subprocess.run([sys.executable, str(ROOT / "tools/scripts/netlist_diff.py"), str(a), str(b)],
                       capture_output=True, text=True, timeout=60)
    d = json.loads(r.stdout)
    assert d["same"] is False and d["refs_added"] == ["C9"]
    assert d["pins_changed"] == {"R1-2": ["EN", "EN2"]} and d["nc_removed"] == ["U1-8"]
    assert set(d["refs_touched"]) == {"C9", "R1", "U1"}


def test_bom_diff_lists_changed_rows(tmp_path):
    sys.path.insert(0, str(ROOT / "tools" / "scripts"))
    import bom_check as bc
    import csv

    def w(p, rows):
        with open(p, "w", newline="", encoding="utf-8") as f:
            x = csv.DictWriter(f, bc.BOM_COLUMNS)
            x.writeheader()
            x.writerows([{**{c: "" for c in bc.BOM_COLUMNS}, **r} for r in rows])
    w(tmp_path / "a.csv", [{"item_id": "E1", "ref": "R16", "lcsc": "C1"}, {"item_id": "E2", "ref": "C1"}])
    w(tmp_path / "b.csv", [{"item_id": "E1", "ref": "R16", "lcsc": "C2"}, {"item_id": "E2", "ref": "C1", "status": "刪除"},
                           {"item_id": "E3", "ref": "C9"}])
    d = bc.bom_diff(str(tmp_path / "a.csv"), str(tmp_path / "b.csv"))
    assert d["added"] == ["E3"] and d["removed"] == [] and d["marked_deleted"] == ["E2"]
    assert d["changed"]["E1"]["lcsc"] == ["C1", "C2"]
    assert set(d["refs_touched"]) == {"R16", "C1", "C9"}
