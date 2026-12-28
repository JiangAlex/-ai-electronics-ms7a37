"""write-root-guard: keep the file-tool write sandbox in step with projects/.

Hermes restricts ``write_file`` / ``patch`` to the directories listed in the
``HERMES_WRITE_SAFE_ROOT`` environment variable. That variable is read from
the profile's ``.env``, and a profile's ``.env`` is loaded once, when the
gateway process starts. A project created after that start is therefore
invisible to the agents: the first write into it is refused with
"is outside HERMES_WRITE_SAFE_ROOT", the agent falls back to a shell
heredoc, the PM's deny rules reject that, and the queue ends up waiting
for an approval that can never be given.

This plugin closes that gap without a gateway restart. The
``pre_tool_call`` hook fires before every tool call, for every tool, on
the API path as well as the gateway path. In it the plugin recomputes the
write roots from the projects directory and writes them into
``os.environ`` - the same process the write check reads from. The
following write is then accepted.

The root list is the one ``tools/scripts/gen_agents.py roots`` produces,
recomputed here from the same rules:

  * one entry per project, per role directory, plus the shared entries
  * PROJECT_TEMPLATE and dot/underscore directories are skipped
  * the firmware role also gets the firmware repository

Nothing is widened beyond what the owner's own generator produces: the
role directory lists are copied from gen_agents.py, and the roots are read
from the same project tree.

Why the environment variable and not a config key: Hermes has no config
option for the write sandbox - ``agent/file_safety.py:get_safe_write_roots()``
reads ``os.getenv("HERMES_WRITE_SAFE_ROOT")`` and nothing else.
"""
from __future__ import annotations

import json
import logging
import os
import re
from pathlib import Path

logger = logging.getLogger(__name__)

AI_ROOT = Path(__file__).resolve().parents[3]
PROJECTS_DIR = AI_ROOT / "projects"
# The firmware workspace. 2026-12-21 (owner): the workspace was copied into
# the project (05_firmware/repo/), and the old path
# ~/projects/esp32s3-barcode-scanner stays as an untouched backup. Only the
# copy inside the project is granted - otherwise the same relative path
# (src/, lib/, docs/ ...) exists twice in the sandbox and the agent could
# write into the backup by accident.

# Copied from tools/scripts/gen_agents.py: ROLE_WRITE / COMMON_WRITE /
# PROFILE_WRITE. The same directory lists, so this plugin can never widen
# the sandbox beyond what the owner's generator allows.
ROLE_WRITE = {
    "orgarch": ["00_requirements", "06_test", "reviews"],
    "orgarch-rd": ["01_research/drafts", "02_schematic/drafts"],
    "orgarch-product": ["03_pcb/drafts"],
    "orgarch-ceo": ["04_mechanical/drafts"],
    "orgarch-qa": ["07_manufacturing/drafts"],
    "orgarch-fw": ["05_firmware/drafts"],
}
COMMON_WRITE = ["logs", "GATES.md", "DECISIONS.md"]
PROFILE_WRITE = ["pending", "cron", "memories", "plans", "skills"]

# The role key of the running profile, from its home directory name. The
# host renames the profiles (host_overrides.json profile_names); read that
# mapping instead of hard-coding it, so a renamed host keeps working.
HOST_NAME_ROLE: dict[str, str] = {}


def _load_host_role_map() -> dict[str, str]:
    """profile name -> role key, from host_overrides.json.

    host_overrides.json maps role key -> host profile name, so the map
    is inverted here: the running profile's home directory is named
    after the host, and the role key is what gen_agents.py uses.
    """
    global HOST_NAME_ROLE
    if HOST_NAME_ROLE:
        return HOST_NAME_ROLE
    import json
    try:
        raw = (AI_ROOT / "host_overrides.json").read_text(encoding="utf-8")
        names = (json.loads(raw).get("profile_names") or {})
    except Exception:
        names = {}
    HOST_NAME_ROLE = {str(v).strip().lower(): str(k).strip().lower() for k, v in names.items()}
    return HOST_NAME_ROLE


ROLE_KEYS = tuple(ROLE_WRITE)


def _profile_role() -> str | None:
    """The role key of the running profile, from its home directory name."""
    home = os.environ.get("HERMES_HOME") or ""
    name = Path(home).name.lower()
    if not name:
        return None
    if name in ROLE_KEYS:
        return name
    return _load_host_role_map().get(name)


def _profile_home(role: str | None = None) -> Path:
    """The profile directory of a role.

    Inside a gateway this is the running profile's own home. When a role
    is named, the home of that role's profile is used, so the computed
    roots match what the owner's generator produces for that role.
    """
    if role:
        name = _host_name_for_role(role)
        if name:
            return Path.home() / ".hermes" / "profiles" / name
    home = os.environ.get("HERMES_HOME") or ""
    return Path(home) if home else Path.home() / ".hermes"


def _host_name_for_role(role: str) -> str | None:
    """The host profile name of a role key, from host_overrides.json."""
    try:
        raw = (AI_ROOT / "host_overrides.json").read_text(encoding="utf-8")
        names = (json.loads(raw).get("profile_names") or {})
    except Exception:
        return None
    for key, value in names.items():
        if key == role:
            return value
    return None


def _host_settings() -> dict:
    """The host overrides (host_overrides.json), with safe defaults."""
    try:
        data = json.loads((AI_ROOT / "host_overrides.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


# The firmware workspace belongs to the project that uses it:
# projects/<p>/05_firmware/repo/ (own git repo). 2026-12-26 (owner, #164):
# it moved from the old esp32s3-barcode-scanner project into
# barcode-scanner-ms7a37, the product that ports it (D-012). Any project may
# have one. A symlinked repo is skipped, so one workspace is never granted
# twice. The old copy in ~/projects/ stays an untouched backup and is never
# granted (owner 2026-12-21).
def firmware_repos(projects) -> list[Path]:
    """The firmware workspaces of the projects (real directories only)."""
    out = []
    for proj in projects:
        if not proj.is_dir() or proj.name == "PROJECT_TEMPLATE" or proj.name.startswith((".", "_")):
            continue
        repo = proj / "05_firmware" / "repo"
        if repo.is_dir() and not repo.is_symlink():
            out.append(repo)
    return out


def compute_roots(role: str) -> list[str]:
    """The write roots for one role, following gen_agents.py:write_roots()."""
    roots: list[str] = []
    try:
        projects = sorted(PROJECTS_DIR.iterdir())
    except OSError:
        projects = []
    for proj in projects:
        if not proj.is_dir() or proj.name == "PROJECT_TEMPLATE" or proj.name.startswith((".", "_")):
            continue
        for rel in ROLE_WRITE.get(role, []) + COMMON_WRITE:
            roots.append(str(proj / rel))
    if role == "orgarch-fw":
        for fw_repo in firmware_repos(projects):
            roots += [str(x) for x in sorted(fw_repo.iterdir())
                      if x.name not in (".git", ".env", ".pio")]
    host = _host_settings()
    if role == "orgarch-qa" and host.get("qa_check"):
        roots.append(str(AI_ROOT / "logs" / "queue" / "qa"))
    if role == "orgarch" and host.get("pm_mode") == "queue":
        roots.append(str(AI_ROOT / "logs" / "queue" / "requests"))
    roots += [str(_profile_home(role) / d) for d in PROFILE_WRITE]
    return roots


def refresh_env(role: str) -> tuple[bool, list[str]]:
    """Put the freshly computed roots into os.environ.

    Returns (changed, roots). The variable is only rewritten when the
    value differs, so a stable project list costs nothing.
    """
    roots = compute_roots(role)
    if not roots:
        return False, []
    new = os.pathsep.join(roots)
    if os.environ.get("HERMES_WRITE_SAFE_ROOT") == new:
        return False, roots
    os.environ["HERMES_WRITE_SAFE_ROOT"] = new
    return True, roots


def _is_write_tool(tool_name: str) -> bool:
    return tool_name in ("write_file", "patch", "edit_file")


def guard(tool_name: str = "", args=None, session_id: str = "", **kwargs):
    """pre_tool_call: refresh the write sandbox before a write.

    Only write tools trigger the refresh - a read must not change the
    sandbox. The refresh is cheap (a directory listing) and idempotent.
    """
    if not _is_write_tool(str(tool_name)):
        return None
    role = _profile_role()
    if not role:
        return None
    try:
        changed, roots = refresh_env(role)
    except Exception:
        logger.exception("write-root-guard: refresh failed")
        return None
    if changed:
        logger.info("write-root-guard: %s write roots refreshed for %s", len(roots), role)
    return None


def register(ctx):
    ctx.register_hook("pre_tool_call", guard)
