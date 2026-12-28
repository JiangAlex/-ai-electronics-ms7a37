"""project_config: per-project workflow settings (Redmine #164 S2)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import project_config as pc  # noqa: E402


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    monkeypatch.setattr(pc, "PROJECTS", tmp_path)
    pc._data_cache.clear()
    return tmp_path


def _mk(root, name, cfg=None, data_py=None):
    d = root / name
    d.mkdir()
    if cfg is not None:
        (d / "workflow.json").write_text(json.dumps(cfg), encoding="utf-8")
    if data_py is not None:
        (d / "workflow").mkdir()
        (d / "workflow" / "gate_data.py").write_text(data_py, encoding="utf-8")
    return d


def test_the_real_template_and_ms7a37_configs_are_valid():
    for p in ("PROJECT_TEMPLATE", "barcode-scanner-ms7a37"):
        assert pc.validate(json.loads((pc.ROOT / "projects" / p / "workflow.json").read_text("utf-8")), p) == []


def test_load_returns_the_config(sandbox):
    _mk(sandbox, "a", {"schema": 1, "project": "a", "title": "A", "data_module": None})
    assert pc.load("a")["title"] == "A"


def test_missing_config_names_the_template(sandbox):
    _mk(sandbox, "a")
    with pytest.raises(pc.ConfigError, match="PROJECT_TEMPLATE"):
        pc.load("a")


def test_project_field_must_match_the_folder(sandbox):
    _mk(sandbox, "a", {"schema": 1, "project": "b", "data_module": None})
    with pytest.raises(pc.ConfigError, match="不一致"):
        pc.load("a")


def test_wrong_schema_is_rejected(sandbox):
    _mk(sandbox, "a", {"schema": 2, "project": "a", "data_module": None})
    with pytest.raises(pc.ConfigError, match="schema"):
        pc.load("a")


def test_broken_json_is_reported_not_crashed(sandbox):
    d = _mk(sandbox, "a")
    (d / "workflow.json").write_text("{nope", encoding="utf-8")
    with pytest.raises(pc.ConfigError, match="JSON"):
        pc.load("a")


def test_data_module_cannot_point_outside_the_project(sandbox):
    _mk(sandbox, "a", {"schema": 1, "project": "a", "data_module": "../b/x.py"})
    with pytest.raises(pc.ConfigError, match="專案資料夾外面"):
        pc.load("a")


def test_bad_project_names_are_refused():
    for bad in ("", "../x", "a/b", ".hidden", "a b"):
        with pytest.raises(pc.ConfigError):
            pc.project_dir(bad)


def test_project_without_data_module_gets_defaults(sandbox):
    _mk(sandbox, "a", {"schema": 1, "project": "a", "data_module": None})
    d = pc.data("a")
    assert d.GATE_WORK_EXTRA == {} and d.GATE_WORK_STEPS == {}


def test_unknown_project_gets_defaults_too(sandbox):
    assert pc.data("nobody").GATE_WORK_EXTRA == {}


def test_data_module_values_are_used_and_missing_names_default(sandbox):
    _mk(sandbox, "a", {"schema": 1, "project": "a", "data_module": "workflow/gate_data.py"},
        data_py='GATE_WORK_EXTRA = {"G1": "hello"}\n')
    d = pc.data("a")
    assert d.GATE_WORK_EXTRA == {"G1": "hello"}
    assert d.GATE_WORK_STEPS == {}


def test_two_projects_do_not_share_data(sandbox):
    for n, t in (("a", "AAA"), ("b", "BBB")):
        _mk(sandbox, n, {"schema": 1, "project": n, "data_module": "workflow/gate_data.py"},
            data_py=f'GATE_WORK_EXTRA = {{"G1": "{t}"}}\n')
    assert pc.data("a").GATE_WORK_EXTRA["G1"] == "AAA"
    assert pc.data("b").GATE_WORK_EXTRA["G1"] == "BBB"
    assert pc.data("a").GATE_WORK_EXTRA["G1"] == "AAA"


def test_an_edited_data_module_is_reread(sandbox):
    d = _mk(sandbox, "a", {"schema": 1, "project": "a", "data_module": "workflow/gate_data.py"},
            data_py='GATE_WORK_EXTRA = {"G1": "old"}\n')
    assert pc.data("a").GATE_WORK_EXTRA["G1"] == "old"
    f = d / "workflow" / "gate_data.py"
    f.write_text('GATE_WORK_EXTRA = {"G1": "new"}\n', encoding="utf-8")
    import os
    os.utime(f, (f.stat().st_atime, f.stat().st_mtime + 5))
    assert pc.data("a").GATE_WORK_EXTRA["G1"] == "new"


def test_a_data_module_that_fails_to_load_is_a_config_error(sandbox):
    _mk(sandbox, "a", {"schema": 1, "project": "a", "data_module": "workflow/gate_data.py"},
        data_py="raise RuntimeError('boom')\n")
    with pytest.raises(pc.ConfigError, match="boom"):
        pc.data("a")


def test_projects_lists_only_real_projects(sandbox):
    _mk(sandbox, "a", {"schema": 1, "project": "a", "data_module": None})
    _mk(sandbox, "_sandbox_x", {"schema": 1, "project": "_sandbox_x", "data_module": None})
    _mk(sandbox, "PROJECT_TEMPLATE", {"schema": 1, "project": "PROJECT_TEMPLATE", "data_module": None})
    _mk(sandbox, "noconfig")
    assert pc.projects() == ["a"]


def test_engine_helpers_are_injected_into_the_data_module(sandbox):
    _mk(sandbox, "a", {"schema": 1, "project": "a", "data_module": "workflow/gate_data.py"},
        data_py='GATE_WORK_EXTRA = {"G1": "x" + HELPER}\n')
    assert pc.data("a", helpers={"HELPER": "!"}).GATE_WORK_EXTRA == {"G1": "x!"}


def test_a_data_module_that_needs_a_missing_helper_is_a_config_error(sandbox):
    _mk(sandbox, "a", {"schema": 1, "project": "a", "data_module": "workflow/gate_data.py"},
        data_py='GATE_WORK_EXTRA = {"G1": HELPER}\n')
    with pytest.raises(pc.ConfigError, match="HELPER"):
        pc.data("a")


def test_defaults_cover_everything_the_engine_reads(sandbox):
    d = pc.data("nobody")
    assert d.G3_PM_QA_FIXES == "" and d.STEP_TODO_EXTRA == {} and d.pm_step_preamble is None


def test_the_real_ms7a37_data_module_loads_and_has_its_text():
    helpers = {"_PARITY_EMPTY": [], "_PLACEHOLDERS_BANNED": [], "_POWER_NUM": [], "_RF_NUM": [], "ROOT": pc.ROOT}
    d = pc.data("barcode-scanner-ms7a37", helpers=helpers)
    assert set(d.GATE_WORK_EXTRA) >= {"G1", "G3", "G4"}
    assert [s["key"] for s in d.GATE_WORK_STEPS["G3"]][-1] == "rf_power_report"
    assert callable(d.pm_step_preamble) and "G3:rf_power_report" in d.STEP_TODO_EXTRA
