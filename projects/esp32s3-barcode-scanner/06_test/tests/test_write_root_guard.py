"""Tests for the write-root-guard plugin.

The plugin keeps Hermes' file-tool write sandbox in step with the projects
directory. Two things have to hold:

  1. the computed roots are exactly the ones gen_agents.py produces, so
     the plugin cannot widen the sandbox
  2. a project created after the gateway started shows up in the roots,
     without a restart

Both are pure functions of the project tree, so they are tested directly
rather than through a running gateway.
"""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

import pytest

PLUGIN = Path(__file__).resolve().parents[1].parent / ".." / ".." / "tools" / "plugins" / "write-root-guard" / "__init__.py"

# The real host profile names (host_overrides.json maps role key -> profile
# name; the plugin inverts it). Read once so the test does not depend on the
# plugin's own loader.
HOST_MAP = {
    "ms7a37-pm": "orgarch",
    "ms7a37-rd": "orgarch-rd",
    "ms7a37-product": "orgarch-product",
    "ms7a37-ceo": "orgarch-ceo",
    "ms7a37-qa": "orgarch-qa",
    "ms7a37-fw": "orgarch-fw",
}


def _load(tmp_path: Path, monkeypatch):
    """Load the plugin with a fake projects tree."""
    spec = importlib.util.spec_from_file_location("wrg_under_test", PLUGIN)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # The host profile names come from the real host_overrides.json; only
    # the projects tree is faked.
    monkeypatch.setattr(mod, "AI_ROOT", tmp_path)
    monkeypatch.setattr(mod, "PROJECTS_DIR", tmp_path / "projects")
    # 2026-12-26 (#164): the firmware workspace is found per project at
    # projects/<p>/05_firmware/repo; the tests build that tree under tmp_path.
    monkeypatch.setattr(mod, "HOST_NAME_ROLE", HOST_MAP)
    return mod


def _project(tmp_path: Path, name: str) -> Path:
    p = tmp_path / "projects" / name
    p.mkdir(parents=True, exist_ok=True)
    return p


def _fw_repo(tmp_path: Path, project: str) -> Path:
    repo = _project(tmp_path, project) / "05_firmware" / "repo"
    repo.mkdir(parents=True)
    return repo


def test_the_firmware_backup_path_is_never_granted(tmp_path, monkeypatch):
    """The old firmware workspace stays a backup - it must not be writable.

    2026-12-21 (owner): the workspace was copied into the project and the
    old path stays untouched. If both were granted, the same relative
    path (src/, lib/, ...) would exist twice and the agent could write
    into the backup by accident.
    """
    mod = _load(tmp_path, monkeypatch)
    backup = tmp_path / "home_projects" / "esp32s3-barcode-scanner"   # stands for ~/projects/...
    (backup / "src").mkdir(parents=True)
    (backup / "src" / "main.cpp").write_text("original", encoding="utf-8")
    inside = _fw_repo(tmp_path, "alpha")
    (inside / "src").mkdir(parents=True)
    (inside / "src" / "main.cpp").write_text("copy", encoding="utf-8")

    roots = mod.compute_roots("orgarch-fw")
    assert str(backup) not in " ".join(roots)
    assert str(backup / "src") not in roots
    assert str(inside / "src") in roots


def test_the_firmware_workspace_inside_the_project_is_granted(tmp_path, monkeypatch):
    mod = _load(tmp_path, monkeypatch)
    inside = _fw_repo(tmp_path, "alpha")
    (inside / "src").mkdir(parents=True)
    # These three must exist, otherwise the test cannot tell "filtered
    # out" from "not there".
    (inside / ".git").mkdir()
    (inside / ".env").write_text("SECRET=1\n", encoding="utf-8")
    (inside / ".pio").mkdir()
    roots = mod.compute_roots("orgarch-fw")
    assert str(inside / "src") in roots
    # .git, .env and the build cache are never writable.
    assert str(inside / ".git") not in roots
    assert str(inside / ".env") not in roots
    assert str(inside / ".pio") not in roots


def test_roots_match_the_generator_rules(tmp_path, monkeypatch):
    """The plugin computes the same roots as gen_agents.py:write_roots()."""
    mod = _load(tmp_path, monkeypatch)
    _project(tmp_path, "alpha")
    _project(tmp_path, "beta")
    roots = mod.compute_roots("orgarch")
    for proj in ("alpha", "beta"):
        assert str(tmp_path / "projects" / proj / "00_requirements") in roots
        assert str(tmp_path / "projects" / proj / "logs") in roots
        assert str(tmp_path / "projects" / proj / "GATES.md") in roots
        assert str(tmp_path / "projects" / proj / "DECISIONS.md") in roots
        assert str(tmp_path / "projects" / proj / "reviews") in roots


def test_template_and_hidden_projects_are_skipped(tmp_path, monkeypatch):
    """PROJECT_TEMPLATE and dot/underscore directories are not projects."""
    mod = _load(tmp_path, monkeypatch)
    _project(tmp_path, "PROJECT_TEMPLATE")
    _project(tmp_path, "_private")
    _project(tmp_path, ".hidden")
    _project(tmp_path, "real")
    roots = mod.compute_roots("orgarch")
    assert any("real" in r for r in roots)
    assert not any("PROJECT_TEMPLATE" in r for r in roots)
    assert not any("_private" in r for r in roots)
    assert not any(".hidden" in r for r in roots)


def test_role_directories_are_not_widened(tmp_path, monkeypatch):
    """The PM may not write into the other roles' directories."""
    mod = _load(tmp_path, monkeypatch)
    _project(tmp_path, "alpha")
    roots = mod.compute_roots("orgarch")
    assert not any("02_schematic" in r for r in roots)
    assert not any("03_pcb" in r for r in roots)
    # The electronics role gets the schematic drafts, the PM does not.
    rd_roots = mod.compute_roots("orgarch-rd")
    assert any("02_schematic" in r for r in rd_roots)


def test_a_new_project_appears_without_a_restart(tmp_path, monkeypatch):
    """The point of the plugin: a new project becomes writable at once."""
    mod = _load(tmp_path, monkeypatch)
    _project(tmp_path, "first")
    monkeypatch.setenv("HERMES_WRITE_SAFE_ROOT", os.pathsep.join(mod.compute_roots("orgarch")))
    # The new project appears after the environment was set.
    _project(tmp_path, "second")
    changed, roots = mod.refresh_env("orgarch")
    assert changed
    assert str(tmp_path / "projects" / "second" / "00_requirements") in os.environ["HERMES_WRITE_SAFE_ROOT"]
    assert str(tmp_path / "projects" / "second" / "00_requirements") in roots


def test_refresh_is_idempotent(tmp_path, monkeypatch):
    """A stable project list must not rewrite the environment every time."""
    mod = _load(tmp_path, monkeypatch)
    _project(tmp_path, "alpha")
    monkeypatch.setenv("HERMES_WRITE_SAFE_ROOT", "")
    changed1, _ = mod.refresh_env("orgarch")
    changed2, _ = mod.refresh_env("orgarch")
    assert changed1
    assert not changed2


def test_role_is_read_from_the_profile_home(tmp_path, monkeypatch):
    """MS-7A37 host names map back onto the generator's role keys."""
    mod = _load(tmp_path, monkeypatch)
    monkeypatch.setenv("HERMES_HOME", "/home/alex_chiang/.hermes/profiles/ms7a37-pm")
    assert mod._profile_role() == "orgarch"
    monkeypatch.setenv("HERMES_HOME", "/home/alex_chiang/.hermes/profiles/ms7a37-rd")
    assert mod._profile_role() == "orgarch-rd"
    monkeypatch.setenv("HERMES_HOME", "/home/alex_chiang/.hermes/profiles/ms7a37-fw")
    assert mod._profile_role() == "orgarch-fw"
    monkeypatch.setenv("HERMES_HOME", "/home/alex_chiang/.hermes/profiles/orgarch")
    assert mod._profile_role() == "orgarch"
    monkeypatch.setenv("HERMES_HOME", "/home/alex_chiang/.hermes/profiles/somebody-else")
    assert mod._profile_role() is None


def test_the_hook_only_fires_for_write_tools(tmp_path, monkeypatch):
    """A read must not change the sandbox."""
    mod = _load(tmp_path, monkeypatch)
    _project(tmp_path, "alpha")
    monkeypatch.setenv("HERMES_HOME", "/home/alex_chiang/.hermes/profiles/ms7a37-pm")
    monkeypatch.setenv("HERMES_WRITE_SAFE_ROOT", "sentinel")
    assert mod.guard("read_file", {"path": "x"}) is None
    assert os.environ["HERMES_WRITE_SAFE_ROOT"] == "sentinel"
    assert mod.guard("terminal", {"command": "ls"}) is None
    assert os.environ["HERMES_WRITE_SAFE_ROOT"] == "sentinel"
    # A write does refresh it.
    assert mod.guard("write_file", {"path": "x"}) is None
    assert os.environ["HERMES_WRITE_SAFE_ROOT"] != "sentinel"


def test_the_hook_never_blocks_a_write(tmp_path, monkeypatch):
    """The plugin must never deny a call - it only widens the sandbox."""
    mod = _load(tmp_path, monkeypatch)
    _project(tmp_path, "alpha")
    monkeypatch.setenv("HERMES_HOME", "/home/alex_chiang/.hermes/profiles/ms7a37-pm")
    for tool in ("write_file", "patch", "edit_file"):
        assert mod.guard(tool, {"path": "x"}) is None


def test_every_project_with_a_firmware_workspace_is_granted(tmp_path, monkeypatch):
    """2026-12-26 (#164): the firmware belongs to the project that uses it,
    and any project may have one."""
    mod = _load(tmp_path, monkeypatch)
    for p in ("alpha", "beta"):
        (_fw_repo(tmp_path, p) / "src").mkdir()
    _project(tmp_path, "gamma")                      # no firmware: nothing extra
    roots = mod.compute_roots("orgarch-fw")
    assert str(tmp_path / "projects/alpha/05_firmware/repo/src") in roots
    assert str(tmp_path / "projects/beta/05_firmware/repo/src") in roots
    assert not any("gamma/05_firmware/repo" in r for r in roots)


def test_a_symlinked_firmware_workspace_is_not_granted_twice(tmp_path, monkeypatch):
    mod = _load(tmp_path, monkeypatch)
    real = _fw_repo(tmp_path, "alpha")
    (real / "src").mkdir()
    link_parent = _project(tmp_path, "beta") / "05_firmware"
    link_parent.mkdir(parents=True)
    (link_parent / "repo").symlink_to(real)
    roots = mod.compute_roots("orgarch-fw")
    assert str(real / "src") in roots
    assert not any("beta/05_firmware/repo" in r for r in roots)


def test_template_and_test_projects_get_no_firmware_roots(tmp_path, monkeypatch):
    mod = _load(tmp_path, monkeypatch)
    for p in ("PROJECT_TEMPLATE", "_sandbox_x"):
        (_fw_repo(tmp_path, p) / "src").mkdir()
    roots = mod.compute_roots("orgarch-fw")
    assert not any("05_firmware/repo" in r for r in roots)
