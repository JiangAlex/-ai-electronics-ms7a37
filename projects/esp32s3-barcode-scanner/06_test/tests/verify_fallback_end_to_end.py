"""End-to-end proof that the fallback produces a real answer.

The chain is:

    primary (anthropic transport)  ->  fails
      -> Hermes retries
      -> Hermes activates the fallback
      -> fallback (OpenAI-compatible transport) -> answers

The failure has to be the same kind as the one that killed
gate-barcode-scanner-ms7a37-g0, so this drives Hermes' own agent code
with a primary whose base_url points at a dead endpoint. The model
call then fails for real, Hermes exhausts its retries, activates the
configured fallback, and the fallback's answer must come back.

If the fallback is wrong (wrong transport, skipped as a duplicate, no
key), the run fails and this reports FAIL.

Usage: python3 verify_fallback_end_to_end.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

HERMES = Path("/home/alex_chiang/.hermes/hermes-agent")
SITE = next((HERMES / "venv" / "lib").glob("python3.*")) / "site-packages"
sys.path.append(str(HERMES))
sys.path.append(str(SITE))

PROFILE = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm")
# A port nothing listens on: the primary call fails at the transport.
DEAD_PRIMARY = "http://127.0.0.1:9/anthropic"


def load_env() -> None:
    env_file = PROFILE / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and v and k not in os.environ:
            os.environ[k] = v


def main() -> int:
    load_env()

    # Point the primary at a dead endpoint so the model call fails for
    # real, while leaving the profile's fallback chain untouched.
    import yaml
    cfg_path = PROFILE / "config.yaml"
    original = cfg_path.read_text(encoding="utf-8")
    patched = original.replace(
        "base_url: https://api.minimax.io/anthropic",
        f"base_url: {DEAD_PRIMARY}",
        1,
    )
    if patched == original:
        print("FAIL: could not redirect the primary base_url")
        return 1
    cfg_path.write_text(patched, encoding="utf-8")
    try:
        rc = run_agent()
    finally:
        cfg_path.write_text(original, encoding="utf-8")
        print()
        print("the profile config was restored")
    return rc


def run_agent() -> int:
    import yaml
    from run_agent import AIAgent

    cfg = yaml.safe_load((PROFILE / "config.yaml").read_text(encoding="utf-8")) or {}
    chain_cfg = cfg.get("fallback_providers") or []

    agent = AIAgent(
        provider="minimax",
        model="minimax-m2.7",
        base_url=DEAD_PRIMARY,
        api_mode="anthropic_messages",
        api_key=os.environ.get("MINIMAX_API_KEY"),
        fallback_model=chain_cfg,
        ephemeral_system_prompt="You are a test agent. Answer with one short sentence.",
        max_iterations=1,
        quiet_mode=True,
        skip_context_files=True,
        skip_memory=True,
        skip_background_review=True,
    )
    chain = getattr(agent, "_fallback_chain", None) or []
    print(f"fallback chain length: {len(chain)}")
    for e in chain:
        print(f"    {e.get('provider')}/{e.get('model')} {e.get('base_url')} "
              f"api_mode={e.get('api_mode')}")
    if not chain:
        print("FAIL: the agent was built without a fallback chain")
        return 1

    try:
        reply = agent.chat("Reply with exactly: FALLBACK_WORKS")
    except Exception as e:
        print(f"FAIL: the agent raised {type(e).__name__}: {e}")
        print(f"      fallback_activated={getattr(agent, '_fallback_activated', None)}")
        return 1

    text = str(reply or "")
    print(f"fallback_activated = {getattr(agent, '_fallback_activated', None)}")
    print(f"final provider      = {getattr(agent, 'provider', None)}")
    print(f"final base_url      = {getattr(agent, 'base_url', None)}")
    print(f"reply               = {text[:300]!r}")

    if "FALLBACK_WORKS" not in text:
        print("FAIL: the answer did not come back")
        return 1
    if not getattr(agent, "_fallback_activated", False):
        print("FAIL: the answer did not come through the fallback")
        return 1

    print()
    print("RESULT: PASS - the primary failed and the fallback answered")
    return 0


if __name__ == "__main__":
    sys.exit(main())
