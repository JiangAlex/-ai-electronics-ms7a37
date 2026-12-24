"""Replay the exact request that failed, through the anthropic SDK.

Hermes dumped the failing request. This sends that body back to the
provider through the same anthropic SDK code path the agent uses, so the
failure either reproduces - and then the raw frames can be captured -
or it does not, which tells us the fault is on the provider side and
intermittent.

The api key is never printed.

Usage: python3 replay_failed_request.py [--raw]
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
    raw_mode = "--raw" in sys.argv
    data = json.loads(latest_dump().read_text(encoding="utf-8"))
    body = data["request"]["body"]
    print(f"replaying {latest_dump().name}")
    print(f"  messages={len(body.get('messages', []))} tools={len(body.get('tools', []))}")
    print()

    import anthropic

    client = anthropic.Anthropic(api_key=key() or "",
                                  base_url="https://api.minimax.io/anthropic")
    kwargs = {
        "model": body["model"],
        "max_tokens": 4096,
        "system": body.get("system"),
        "tools": body.get("tools"),
        "messages": body.get("messages"),
    }
    if body.get("thinking"):
        kwargs["thinking"] = body["thinking"]

    try:
        with client.messages.stream(**kwargs) as stream:
            n = 0
            for event in stream:
                n += 1
                if raw_mode and getattr(event, "type", "") == "content_block_start":
                    cb = getattr(event, "content_block", None)
                    print(f"  content_block_start type={getattr(cb, 'type', type(cb).__name__)}")
            print(f"stream finished, {n} events")
    except Exception as e:
        print(f"REPRODUCED: {type(e).__name__}: {e}")
        return 1
    print()
    print("RESULT: PASS - the request did not fail this time")
    return 0


if __name__ == "__main__":
    sys.exit(main())
