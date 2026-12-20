"""Per-host Hermes profile names (2026-12-17, owner: unify names on MS-7A37, option A).

The code refers to each role by its original profile id (the "key"): orgarch, orgarch-rd,
orgarch-product, orgarch-ceo, orgarch-qa, orgarch-fw. A host may rename its profiles with
host_overrides.json "profile_names" ({key: actual name}); MS-7A37 uses orgarch-pm / -hw / -pcb /
-me / -qa / -sw. Hosts without the entry (the workstation) keep the original names.
Hermes profile ids are lowercase; names given in upper case (orgarch-PM) are accepted.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KEYS = ("orgarch", "orgarch-rd", "orgarch-product", "orgarch-ceo", "orgarch-qa", "orgarch-fw")


def _load() -> dict[str, str]:
    try:
        m = json.loads((ROOT / "host_overrides.json").read_text(encoding="utf-8")).get("profile_names") or {}
    except Exception:
        m = {}
    names = {k: str(m.get(k, k)).strip().lower() for k in KEYS}
    if len(set(names.values())) != len(names):
        raise SystemExit(f"host_overrides.json profile_names 有重複的名稱：{names}")
    return names


NAMES = _load()                               # key -> actual profile name on this host
BY_NAME = {v: k for k, v in NAMES.items()}    # actual profile name -> key


def name(key: str) -> str:
    """Actual profile name of a role key."""
    return NAMES[key]


def resolve(profile: str | None) -> str | None:
    """Actual profile name for an actual name or an original key (any case); None if unknown."""
    p = str(profile or "").strip().lower()
    if p in BY_NAME:
        return p
    return NAMES.get(p)


def key(profile: str | None) -> str | None:
    """Role key for an actual name or an original key (any case); None if unknown."""
    p = resolve(profile)
    return BY_NAME.get(p) if p else None
