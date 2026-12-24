"""Add a fallback provider to the six ms7a37 profiles.

Why this exists
---------------
On 2026-12-21 the queue run gate-barcode-scanner-ms7a37-g0 failed
twice with the same error:

    run.failed 'dict' object has no attribute 'model_dump'

The anthropic SDK's stream accumulator does

    construct_type(type_=ParsedContentBlock, value=event.content_block.model_dump())

and construct_type() documents "If the given value does not match the
expected type then it is returned as-is" - so a content_block the SDK
cannot model stays a plain dict and the next line explodes. The fault
is provider-side and intermittent: 26 hits inside an 18 minute window
on 2026-12-21, hitting two independent sessions at once.

The primary had no fallback at all (fallback_providers: []), so a
provider fault killed the run outright.

The fallback points at the SAME MiniMax account but through its
OpenAI-compatible endpoint (https://api.minimax.io/v1) with
api_mode: chat_completions. That transport never runs the anthropic
SDK's stream accumulator, so it survives the fault that kills the
primary. The base_url differs, so the backend-identity check
(backend_identity.same_deployment) treats it as a distinct deployment
rather than a duplicate of the primary.

The edit is a textual replacement of the "fallback_providers: []" line,
not a YAML round-trip: the config holds hand-written formatting and a
round-trip would reorder and requote it.

Usage: python3 add_fallback_providers.py [--dry-run]
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

PROFILES_DIR = Path("/home/alex_chiang/.hermes/profiles")
PROFILE_NAMES = ["ms7a37-pm", "ms7a37-rd", "ms7a37-product",
                 "ms7a37-ceo", "ms7a37-qa", "ms7a37-fw"]

OLD_LINE = "fallback_providers: []"
NEW_BLOCK = """fallback_providers:
  # 2026-12-21: the anthropic-compatible endpoint intermittently returned a
  # content_block the anthropic SDK cannot model, which crashed the stream
  # accumulator ('dict' object has no attribute 'model_dump'). The fallback
  # uses the same MiniMax account over its OpenAI-compatible endpoint, a
  # different transport that never runs that accumulator.
  - provider: minimax
    model: MiniMax-M2.7
    base_url: https://api.minimax.io/v1
    api_mode: chat_completions
    key_env: MINIMAX_API_KEY"""


def main() -> int:
    dry = "--dry-run" in sys.argv
    changed = []
    for name in PROFILE_NAMES:
        cfg_path = PROFILES_DIR / name / "config.yaml"
        if not cfg_path.exists():
            print(f"  {name}: no config.yaml, skipped")
            continue
        original = cfg_path.read_text(encoding="utf-8")
        if OLD_LINE not in original:
            print(f"  {name}: '{OLD_LINE}' not found, skipped")
            continue
        if "fallback_providers:\n  #" in original:
            print(f"  {name}: already set")
            continue

        updated = original.replace(OLD_LINE, NEW_BLOCK, 1)

        # Verify: the file must still parse and must carry the fallback.
        parsed = yaml.safe_load(updated) or {}
        chain = parsed.get("fallback_providers")
        if not isinstance(chain, list) or len(chain) != 1:
            print(f"  {name}: FAILED - fallback did not parse, not writing")
            return 1
        entry = chain[0]
        if (entry.get("provider"), entry.get("api_mode")) != ("minimax", "chat_completions"):
            print(f"  {name}: FAILED - unexpected entry {entry}, not writing")
            return 1

        if dry:
            print(f"  {name}: would write")
        else:
            bak = cfg_path.with_suffix(".yaml.bak-fallback")
            bak.write_text(original, encoding="utf-8")
            cfg_path.write_text(updated, encoding="utf-8")
            # Read back and re-verify from disk.
            disk = yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {}
            if disk.get("fallback_providers") != chain:
                bak.replace(cfg_path)
                print(f"  {name}: FAILED disk verification, restored")
                return 1
            print(f"  {name}: updated (backup {bak.name})")
        changed.append(name)

    print()
    print(f"profiles changed: {len(changed)}")
    print()
    print("get_fallback_chain() re-reads the config on every call, so the")
    print("fallback is live for new agent runs without a gateway restart.")
    print("A gateway restart is only needed if a running session has already")
    print("cached the chain.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
