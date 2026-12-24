"""Verify Hermes will actually pick the configured fallback.

Two things have to hold for the fallback to be useful:

1. the fallback must not be skipped as "the same backend that just
   failed" (backend_identity.same_deployment), and
2. the fallback's api_mode must be the OpenAI-compatible transport, not
   the anthropic transport that is failing.

Both are decided by Hermes' own code, so this asks Hermes' own code.

Usage: python3 verify_fallback_selected.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERMES = Path("/home/alex_chiang/.hermes/hermes-agent")
SITE = next((HERMES / "venv" / "lib").glob("python3.*")) / "site-packages"
sys.path.append(str(HERMES))
sys.path.append(str(SITE))

PROFILE = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm")


def main() -> int:
    import yaml
    from agent.backend_identity import BackendIdentity, should_skip_candidate
    from hermes_cli.fallback_config import get_fallback_chain

    cfg = yaml.safe_load((PROFILE / "config.yaml").read_text(encoding="utf-8")) or {}
    chain = get_fallback_chain(cfg)
    if not chain:
        print("FAIL: the profile has no fallback chain")
        return 1
    fb = chain[0]

    model_cfg = cfg.get("model") or {}
    primary = BackendIdentity.build(
        provider=str(model_cfg.get("provider") or ""),
        model=str(model_cfg.get("default") or ""),
        base_url=str(model_cfg.get("base_url") or ""),
    )
    candidate = BackendIdentity.build(
        provider=str(fb.get("provider") or ""),
        model=str(fb.get("model") or ""),
        base_url=str(fb.get("base_url") or ""),
    )

    print("primary  :", f"provider={primary.provider} model={primary.model} base_url={primary.base_url}")
    print("fallback :", f"provider={candidate.provider} model={candidate.model} base_url={candidate.base_url}")
    print()

    skip = should_skip_candidate(candidate, primary)
    print(f"should_skip_candidate = {skip}")
    if skip:
        print("FAIL: Hermes would skip the fallback as the same backend")
        return 1

    api_mode = str(fb.get("api_mode") or "").strip()
    print(f"api_mode  = {api_mode}")
    if api_mode != "chat_completions":
        print("FAIL: the fallback would use the anthropic transport again")
        return 1

    # The api_mode must not be re-detected into anthropic_messages.
    base = str(fb.get("base_url") or "").rstrip("/").lower()
    if base.endswith("/anthropic"):
        print("FAIL: the fallback base_url looks like an anthropic endpoint")
        return 1

    print()
    print("RESULT: PASS - Hermes will switch to the OpenAI-compatible fallback")
    return 0


if __name__ == "__main__":
    sys.exit(main())
