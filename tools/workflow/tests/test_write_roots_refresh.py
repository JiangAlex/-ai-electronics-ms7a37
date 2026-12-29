"""Tests for the automatic write-sandbox refresh on project creation.

Hermes lets write_file / patch touch only the directories listed in
HERMES_WRITE_SAFE_ROOT. That variable comes from the profile's .env, and
a .env is loaded once, when the gateway process starts. A project created
after that start is therefore invisible to the agents.

Two things keep that from happening:

  * the write-root-guard plugin refreshes the variable inside the running
    gateway process before every write;
  * create_project() rewrites the .env files, so the next gateway
    restart does not lose the project again.

These tests check the second one, and that the roots it writes are the
ones the owner's generator produces.
"""
import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))

import queue_core as qc  # noqa: E402


@pytest.fixture
def fake_profiles(tmp_path, monkeypatch):
    """A fake ~/.hermes/profiles with one .env per profile."""
    profiles = tmp_path / "profiles"
    for name in qc.ROLE_NAMES.values():
        (profiles / name).mkdir(parents=True)
        (profiles / name / ".env").write_text(
            "OTHER=keep-me\nHERMES_WRITE_SAFE_ROOT=/old/root\nLAST=also-keep\n",
            encoding="utf-8")
    monkeypatch.setattr(qc, "PROFILES_DIR", profiles)
    return profiles


def test_the_roots_include_a_newly_created_project(tmp_path, monkeypatch):
    """A project that exists on disk must show up in the write roots."""
    projects = tmp_path / "projects"
    (projects / "brand-new").mkdir(parents=True)
    (projects / "PROJECT_TEMPLATE").mkdir()
    (projects / "_hidden").mkdir()
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    roots = qc.write_roots("orgarch")
    assert any("brand-new" in r for r in roots), "the new project is not in the roots"
    assert not any("PROJECT_TEMPLATE" in r for r in roots)
    assert not any("_hidden" in r for r in roots)


def test_each_role_only_gets_its_own_directories(tmp_path, monkeypatch):
    """The roles must not be widened beyond the generator's lists."""
    projects = tmp_path / "projects" / "p1"
    projects.mkdir(parents=True)
    monkeypatch.setattr(qc, "ROOT", tmp_path)

    # Every role's own directories are in its list ...
    for role, rels in qc.ROLE_WRITE.items():
        roots = qc.write_roots(role)
        for rel in rels:
            assert any(rel in r for r in roots), f"{role} is missing {rel}"

    # ... and no other role's directories are.
    for role, rels in qc.ROLE_WRITE.items():
        others = [r for o, o_rels in qc.ROLE_WRITE.items() if o != role for r in o_rels]
        roots = qc.write_roots(role)
        for rel in others:
            assert not any(rel in r for r in roots), (
                f"{role} must not write into {rel}")


def test_refresh_rewrites_every_profile_env(fake_profiles):
    """All six profiles must get the new sandbox."""
    result = qc.refresh_write_roots()
    assert len(result) == 6, f"only {len(result)} profiles refreshed"
    for name in qc.ROLE_NAMES.values():
        env = (fake_profiles / name / ".env").read_text(encoding="utf-8")
        roots = [ln for ln in env.splitlines() if ln.startswith("HERMES_WRITE_SAFE_ROOT=")]
        assert len(roots) == 1, f"{name}: the sandbox key is not there exactly once"
        value = roots[0].split("=", 1)[1]
        assert value, f"{name}: the sandbox is empty"


def test_refresh_keeps_the_other_env_values(fake_profiles):
    """Rewriting the sandbox must not drop the rest of the .env."""
    qc.refresh_write_roots()
    for name in qc.ROLE_NAMES.values():
        env = (fake_profiles / name / ".env").read_text(encoding="utf-8")
        assert "OTHER=keep-me" in env, f"{name}: another variable was lost"
        assert "LAST=also-keep" in env, f"{name}: another variable was lost"


def test_refresh_does_not_duplicate_the_sandbox_key(fake_profiles):
    """Running it twice must not leave two sandbox lines behind."""
    qc.refresh_write_roots()
    qc.refresh_write_roots()
    for name in qc.ROLE_NAMES.values():
        env = (fake_profiles / name / ".env").read_text(encoding="utf-8")
        n = sum(1 for ln in env.splitlines() if ln.startswith("HERMES_WRITE_SAFE_ROOT="))
        assert n == 1, f"{name}: {n} sandbox lines"


def test_creating_a_project_refreshes_the_sandbox(tmp_path, monkeypatch, fake_profiles):
    """The owner creates a project -> the sandbox knows about it.

    This is the wiring that makes the web page work: create_project()
    calls refresh_write_roots(), so the new project is writable.
    """
    template = tmp_path / "projects" / "PROJECT_TEMPLATE"
    (template / "00_requirements").mkdir(parents=True)
    (template / "reviews").mkdir()
    (template / "GATES.md").write_text("| G0 | x | y | z | | | | |\n", encoding="utf-8")
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    monkeypatch.setattr(qc, "AUDIT_FILE", tmp_path / "audit.jsonl")

    result = qc.create_project("brand-new")
    assert "✅" in result, result
    assert (tmp_path / "projects" / "brand-new").is_dir()

    env = (fake_profiles / "ms7a37-pm" / ".env").read_text(encoding="utf-8")
    value = [ln for ln in env.splitlines() if ln.startswith("HERMES_WRITE_SAFE_ROOT=")][0]
    assert "brand-new" in value, "the new project is not in the sandbox after creation"


def test_a_failed_creation_leaves_the_sandbox_alone(tmp_path, monkeypatch, fake_profiles):
    """A refused creation must not rewrite the sandbox."""
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    monkeypatch.setattr(qc, "AUDIT_FILE", tmp_path / "audit.jsonl")
    before = (fake_profiles / "ms7a37-pm" / ".env").read_text(encoding="utf-8")
    result = qc.create_project("../escape")
    assert "❌" in result, result
    after = (fake_profiles / "ms7a37-pm" / ".env").read_text(encoding="utf-8")
    assert before == after, "a refused creation rewrote the sandbox"
