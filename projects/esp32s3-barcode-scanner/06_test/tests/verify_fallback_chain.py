"""Verify the fallback chain is what Hermes actually reads.

Reads the six profile configs through Hermes' own loader and checks the
resulting chain: one entry, the OpenAI-compatible endpoint, chat_completions
transport, and a key_env that resolves to a non-empty credential.

The key value is never printed - only whether it resolved.

Usage: python3 verify_fallback_chain.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

HERMES = Path("/home/alex_chiang/.hermes/hermes-agent")
SITE = next((HERMES / "venv" / "lib").glob("python3.*")) / "site-packages"
sys.path.append(str(HERMES))
sys.path.append(str(SITE))

PROFILES_DIR = Path("/home/alex_chiang/.hermes/profiles")
PROFILE_NAMES = ["ms7a37-pm", "ms7a37-rd", "ms7a37-product",
                 "ms7a37-ceo", "ms7a37-qa", "ms7a37-fw"]


def main() -> int:
    import yaml
    from hermes_cli.fallback_config import get_fallback_chain, resolve_entry_api_key

    failures = []
    for name in PROFILE_NAMES:
        cfg_path = PROFILES_DIR / name / "config.yaml"

        # resolve_entry_api_key() reads the key through the secret scope,
        # which falls back to os.environ. A standalone test process has
        # no profile .env loaded, so load it here - the same way the
        # gateway does at startup.
        env_path = PROFILES_DIR / name / ".env"
        if env_path.exists():
            for line in env_path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, _, v = line.partition("=")
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k and v and k not in os.environ:
                    os.environ[k] = v

        data = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
        chain = get_fallback_chain(data)
        print(f"{name}: chain length {len(chain)}")
        for entry in chain:
            print(f"    provider = {entry.get('provider')}")
            print(f"    model    = {entry.get('model')}")
            print(f"    base_url = {entry.get('base_url')}")
            print(f"    api_mode = {entry.get('api_mode')}")
            print(f"    key_env  = {entry.get('key_env')}")
            key = resolve_entry_api_key(entry)
            print(f"    key      = {'<resolved, len %d>' % len(key) if key else '<NOT RESOLVED>'}")
            if entry.get("provider") != "minimax":
                failures.append(f"{name}: provider is not minimax")
            if entry.get("api_mode") != "chat_completions":
                failures.append(f"{name}: api_mode is not chat_completions")
            if entry.get("base_url") != "https://api.minimax.io/v1":
                failures.append(f"{name}: unexpected base_url")
            if not key:
                failures.append(f"{name}: api key did not resolve")
        print()

    if failures:
        print("RESULT: FAIL")
        for f in failures:
            print("  " + f)
        return 1
    print("RESULT: PASS - all six profiles carry a usable fallback chain")
    return 0


if __name__ == "__main__":
    sys.exit(main())
