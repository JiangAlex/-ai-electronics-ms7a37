"""Validate the provider's raw content_block dicts against the SDK models.

The block TYPE is not the problem - the provider sends text, thinking and
tool_use, all of which the SDK knows. The SDK's construct_type() falls
back to a plain dict when the block does not VALIDATE, and the next
line (event.content_block.model_dump()) then explodes.

So this captures the raw content_block dicts and tries each one against
the SDK model for its type, reporting which field is wrong.

The api key is never printed.

Usage: python3 validate_block_fields.py
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from pathlib import Path

HERMES = Path("/home/alex_chiang/.hermes/hermes-agent")
SITE = next((HERMES / "venv" / "lib").glob("python3.*")) / "site-packages"
# Append, do not prepend: prepending a second site-packages shadowed the
# venv's own pydantic_core and broke the import.
sys.path.append(str(HERMES))
sys.path.append(str(SITE))

ENV = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm/.env")
BASE = "https://api.minimax.io/anthropic/v1/messages"
MODEL = "MiniMax-M2.7"

REQUEST = Path("/home/alex_chiang/ai-electronics-ms7a37/logs/queue/requests/"
               "gate-barcode-scanner-ms7a37-g0.json")

TOOLS = [{
    "name": "skill_view",
    "description": "Load a skill by name.",
    "input_schema": {
        "type": "object",
        "properties": {"name": {"type": "string"}},
        "required": ["name"],
    },
}]


def key() -> str | None:
    for line in ENV.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        for name in ("ANTHROPIC_API_KEY", "MINIMAX_API_KEY"):
            if line.startswith(name + "="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("ANTHROPIC_API_KEY")


def g0_prompt() -> str:
    req = json.loads(REQUEST.read_text(encoding="utf-8"))
    return req["stages"][0]["work_prompt"]


def main() -> int:
    import anthropic.types as t
    from anthropic._models import construct_type

    models = {
        "text": t.TextBlock,
        "thinking": t.ThinkingBlock,
        "redacted_thinking": t.RedactedThinkingBlock,
        "tool_use": t.ToolUseBlock,
        "server_tool_use": t.ServerToolUseBlock,
    }

    body = {
        "model": MODEL,
        "max_tokens": 2048,
        "stream": True,
        "tools": TOOLS,
        "messages": [{"role": "user", "content": g0_prompt()}],
    }
    req = urllib.request.Request(
        BASE,
        data=json.dumps(body).encode(),
        headers={"content-type": "application/json",
                 "anthropic-version": "2023-06-01",
                 "authorization": "Bearer " + (key() or "")},
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        raw = r.read().decode("utf-8", "replace")

    bad = 0
    total = 0
    for line in raw.splitlines():
        if not line.startswith("data:"):
            continue
        payload = line[5:].strip()
        if not payload or payload == "[DONE]":
            continue
        try:
            ev = json.loads(payload)
        except ValueError:
            continue
        if ev.get("type") != "content_block_start":
            continue
        cb = ev.get("content_block")
        if not isinstance(cb, dict):
            continue
        total += 1
        ctype = str(cb.get("type"))
        model = models.get(ctype)
        if model is None:
            print(f"  {ctype}: no local model")
            continue
        try:
            construct_type(type_=model, value=cb)
            print(f"  OK       {ctype}")
        except Exception as e:
            bad += 1
            print(f"  INVALID  {ctype}: {type(e).__name__}")
            print(f"    raw keys : {sorted(cb.keys())}")
            print(f"    required : {sorted(model.model_fields.keys())}")
            print(f"    detail   : {str(e)[:300]}")

    print()
    print(f"blocks checked: {total}, invalid: {bad}")
    if bad:
        print("RESULT: FAIL - the provider sends blocks the SDK cannot validate")
        return 1
    print("RESULT: PASS - every block validates against the SDK model")
    return 0


if __name__ == "__main__":
    sys.exit(main())
