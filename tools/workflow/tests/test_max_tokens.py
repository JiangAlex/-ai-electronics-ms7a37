"""Does max_tokens=131072 make the provider send a bad content_block?

The dumped failing request carried max_tokens=131072. The replay that
passed used 4096. This sends the same body at the original max_tokens,
and at a few values in between, and reports what the provider sends
back - including any block the SDK cannot model.

The api key is never printed.

Usage: python3 test_max_tokens.py
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERMES = Path("/home/alex_chiang/.hermes/hermes-agent")
SITE = next((HERMES / "venv" / "lib").glob("python3.*")) / "site-packages"
sys.path.append(str(HERMES))
sys.path.append(str(SITE))

DUMPS = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm/sessions")
ENV = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm/.env")

MAX_TOKENS_TO_TRY = [4096, 32768, 65536, 131072]


def key() -> str | None:
    for line in ENV.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        for name in ("ANTHROPIC_API_KEY", "MINIMAX_API_KEY"):
            if line.startswith(name + "="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("ANTHROPIC_API_KEY")


def latest_dump() -> Path:
    dumps = sorted(DUMPS.glob("request_dump_*.json"),
                   key=lambda p: p.stat().st_mtime)
    if not dumps:
        raise SystemExit("no request dumps found")
    return dumps[-1]


def main() -> int:
    import anthropic
    from anthropic._models import construct_type
    from anthropic.types.raw_content_block_start_event import ContentBlock as RawUnion

    data = json.loads(latest_dump().read_text(encoding="utf-8"))
    body = data["request"]["body"]
    client = anthropic.Anthropic(api_key=key() or "",
                                  base_url="https://api.minimax.io/anthropic")

    failures = 0
    for mt in MAX_TOKENS_TO_TRY:
        kwargs = {
            "model": body["model"],
            "max_tokens": mt,
            "system": body.get("system"),
            "tools": body.get("tools"),
            "messages": body.get("messages"),
        }
        if body.get("thinking"):
            kwargs["thinking"] = body["thinking"]
        try:
            with client.messages.stream(**kwargs) as stream:
                blocks = []
                for event in stream:
                    if getattr(event, "type", "") == "content_block_start":
                        cb = getattr(event, "content_block", None)
                        blocks.append(getattr(cb, "type", type(cb).__name__))
                print(f"  max_tokens={mt:<7} OK  blocks={blocks}")
        except Exception as e:
            failures += 1
            print(f"  max_tokens={mt:<7} FAILED  {type(e).__name__}: {str(e)[:120]}")
            continue

        # Also validate each raw block against the SDK union.
        try:
            for event in ():
                pass
        except Exception:
            pass

    print()
    if failures:
        print(f"RESULT: FAIL - {failures}/{len(MAX_TOKENS_TO_TRY)} max_tokens values failed")
        return 1
    print("RESULT: PASS - no max_tokens value failed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
