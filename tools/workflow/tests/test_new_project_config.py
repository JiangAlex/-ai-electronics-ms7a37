"""A new project's workflow.json names its own folder (2026-12-29).

Owner: "barcode-csanner-02/workflow.json 有問題：project 欄位
'PROJECT_TEMPLATE' 與資料夾名稱 'barcode-csanner-02' 不一致". Both
creators (the web page's create_project and tools/scripts/new_project.sh)
copied the template's workflow.json unchanged. Sandbox only.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import project_config as pc  # noqa: E402
import queue_core as qc  # noqa: E402


def _sandbox(tmp_path):
    root = tmp_path / "ws"
    shutil.copytree(ROOT / "projects" / "PROJECT_TEMPLATE", root / "projects" / "PROJECT_TEMPLATE")
    return root


def test_the_web_creator_writes_the_project_name(tmp_path, monkeypatch):
    root = _sandbox(tmp_path)
    monkeypatch.setattr(qc, "ROOT", root)
    monkeypatch.setattr(qc, "refresh_write_roots", lambda: {})
    out = qc.create_project("p-new")
    assert out.startswith("✅"), out
    cfg = json.loads((root / "projects" / "p-new" / "workflow.json").read_text(encoding="utf-8"))
    assert cfg["project"] == "p-new" and cfg["title"] == "p-new"
    assert pc.validate(cfg, "p-new") == []
    # the template itself is left as it was
    tcfg = json.loads((root / "projects" / "PROJECT_TEMPLATE" / "workflow.json").read_text(encoding="utf-8"))
    assert tcfg["project"] == "PROJECT_TEMPLATE"


def test_the_cli_creator_writes_the_project_name(tmp_path):
    root = _sandbox(tmp_path)
    (root / "tools" / "scripts").mkdir(parents=True)
    script = root / "tools" / "scripts" / "new_project.sh"
    shutil.copy2(ROOT / "tools" / "scripts" / "new_project.sh", script)
    r = subprocess.run(["bash", str(script), "p-cli"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    cfg = json.loads((root / "projects" / "p-cli" / "workflow.json").read_text(encoding="utf-8"))
    assert cfg["project"] == "p-cli" and cfg["title"] == "p-cli"
    assert pc.validate(cfg, "p-cli") == []
