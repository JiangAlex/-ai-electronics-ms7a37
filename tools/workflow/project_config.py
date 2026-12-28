"""Per-project workflow settings (Redmine #164, S2).

The workstation serves many projects. The shared engine must not carry one
project's names, files or prompt text, so everything that belongs to a
single project is read from that project's own folder:

  projects/<p>/workflow.json            settings (this module reads it)
  projects/<p>/workflow/gate_data.py    the project's own dispatch text and
                                        per-gate step definitions (optional)

A project without a gate_data module still works: the engine falls back to
the generic text and an empty step list (see DATA_DEFAULTS).

workflow.json (schema 1):
  {"schema": 1,
   "project": "<folder name>",
   "title": "<short human name>",
   "data_module": "workflow/gate_data.py" | null}

Roles are NOT per project. All projects share one set of roles; the host
maps a role key to a Hermes profile in host_overrides.json (see
tools/scripts/profile_names.py).
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJECTS = ROOT / "projects"
SCHEMA = 1
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")

# What the engine expects a project data module to provide. A project that
# has no data module (or leaves a name out) gets these values.
DATA_DEFAULTS = {
    "GATE_WORK_EXTRA": {},      # gate -> extra dispatch text appended to the generic prompt
    "G3_PM_QA_FIXES": "",       # the PM's corrections to a QA rejection (G3 report step)
    "GATE_WORK_STEPS": {},      # gate -> list of baton step definitions
    "STEP_TODO_EXTRA": {},      # "<gate>:<step key>" -> text appended to that step's todo
    "pm_step_preamble": None,   # function(project, gate, step_key, reasons) -> str, or None
}


class ConfigError(ValueError):
    """The project's workflow.json (or data module) is not usable."""


def project_dir(project: str) -> Path:
    if not NAME_RE.match(project or ""):
        raise ConfigError(f"專案名稱不合法：{project!r}")
    return PROJECTS / project


def config_path(project: str) -> Path:
    return project_dir(project) / "workflow.json"


def validate(cfg: dict, project: str) -> list[str]:
    """Problems found in a loaded config; an empty list means it is fine."""
    bad = []
    if not isinstance(cfg, dict):
        return ["workflow.json 不是 JSON 物件"]
    if cfg.get("schema") != SCHEMA:
        bad.append(f"schema 必須是 {SCHEMA}，目前是 {cfg.get('schema')!r}")
    if cfg.get("project") != project:
        bad.append(f"project 欄位 {cfg.get('project')!r} 與資料夾名稱 {project!r} 不一致")
    if not isinstance(cfg.get("title", ""), str):
        bad.append("title 必須是字串")
    dm = cfg.get("data_module")
    if dm is not None:
        if not isinstance(dm, str) or not dm.endswith(".py"):
            bad.append("data_module 必須是 null 或 .py 檔的相對路徑")
        else:
            p = (project_dir(project) / dm).resolve()
            if project_dir(project).resolve() not in p.parents:
                bad.append(f"data_module 不可指到專案資料夾外面：{dm}")
            elif not p.is_file():
                bad.append(f"data_module 指定的檔案不存在：{dm}")
    return bad


def exists(project: str) -> bool:
    try:
        return config_path(project).is_file()
    except ConfigError:
        return False


def load(project: str) -> dict:
    """The validated workflow.json of a project. Raises ConfigError."""
    p = config_path(project)
    try:
        cfg = json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ConfigError(f"專案 {project} 沒有 workflow.json（{p}）；從 projects/PROJECT_TEMPLATE 複製一份") from None
    except json.JSONDecodeError as e:
        raise ConfigError(f"{p} 不是合法的 JSON：{e}") from None
    bad = validate(cfg, project)
    if bad:
        raise ConfigError(f"{p} 有問題：" + "；".join(bad))
    return cfg


def projects() -> list[str]:
    """Projects that carry a workflow.json (templates and test projects excluded)."""
    if not PROJECTS.is_dir():
        return []
    return sorted(d.name for d in PROJECTS.iterdir()
                  if d.is_dir() and not d.name.startswith(("_", "PROJECT_TEMPLATE"))
                  and (d / "workflow.json").is_file())


_data_cache: dict[str, tuple[float, types.ModuleType]] = {}   # project -> (file mtime, module)


def data(project: str, helpers: dict | None = None) -> types.SimpleNamespace:
    """The project's own data (dispatch text, step definitions).

    Every name in DATA_DEFAULTS is always present. A project with no data
    module gets the defaults. The module is re-read when its file changes,
    so a long-lived process (the web page) never serves stale text.

    `helpers` are names the engine hands to the data module before it runs
    (generic constants it may use). They are injected, not imported, so a
    project file never imports the engine.
    """
    out = types.SimpleNamespace(**{k: (type(v)() if v is not None and not isinstance(v, bool) else v)
                                   for k, v in DATA_DEFAULTS.items()})
    if not exists(project):
        return out
    cfg = load(project)
    dm = cfg.get("data_module")
    if not dm:
        return out
    path = project_dir(project) / dm
    mtime = path.stat().st_mtime
    hit = _data_cache.get(project)
    if hit is None or hit[0] != mtime:
        modname = "project_data_" + re.sub(r"\W", "_", project)
        spec = importlib.util.spec_from_file_location(modname, path)
        mod = importlib.util.module_from_spec(spec)
        mod.__dict__.update(helpers or {})
        sys.modules[modname] = mod
        try:
            spec.loader.exec_module(mod)
        except Exception as e:
            sys.modules.pop(modname, None)
            raise ConfigError(f"載入 {path} 失敗：{type(e).__name__}: {e}") from None
        _data_cache[project] = (mtime, mod)
    mod = _data_cache[project][1]
    for k in DATA_DEFAULTS:
        if hasattr(mod, k):
            setattr(out, k, getattr(mod, k))
    return out
