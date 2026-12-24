"""Which content_block type does the provider send that the SDK rejects?

The SDK's stream accumulator does

    construct_type(type_=ParsedContentBlock, value=event.content_block.model_dump())

and it only works when content_block matches one of the 12 known block
types. Anything else stays a plain dict and the next line explodes.

This captures the RAW SSE frames - before the SDK touches them - and
reports the content_block type of every content_block_start event, then
marks which of them the SDK would reject.

The api key is never printed.

Usage: python3 capture_raw_block_types.py
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from collections import Counter
from pathlib import Path

ENV = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm/.env")
BASE = "https://api.minimax.io/anthropic/v1/messages"
MODEL = "MiniMax-M2.7"

REQUEST = Path("/home/alex_chiang/ai-electronics-ms7a37/logs/queue/requests/"
               "gate-barcode-scanner-ms7a37-g0.json")

# The 12 block types the anthropic SDK 0.87.0 knows about.
KNOWN = {
    "text", "thinking", "redacted_thinking", "tool_use", "server_tool_use",
    "web_search_tool_result", "web_fetch_tool_result",
    "code_execution_tool_result", "bash_code_execution_tool_result",
    "text_editor_code_execution_tool_result", "tool_search_tool_result",
    "container_upload",
}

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

    seen: Counter[str] = Counter()
    unknown: Counter[str] = Counter()
    examples: dict[str, dict] = {}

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
        ctype = str(cb.get("type"))
        seen[ctype] += 1
        if ctype not in KNOWN:
            unknown[ctype] += 1
            examples.setdefault(ctype, cb)

    print("content_block_start types seen:")
    for t, n in seen.most_common():
        mark = "OK   " if t in KNOWN else "REJECT"
        print(f"  {mark} {t}: {n}")
    print()
    if unknown:
        print("THE SDK WOULD REJECT THESE:")
        for t, cb in examples.items():
            print(f"  type={t}")
            print(f"  keys={sorted(cb.keys())}")
        return 1
    print("RESULT: every block type is known to the SDK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
