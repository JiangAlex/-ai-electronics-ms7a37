"""Find the content_block the SDK cannot model.

The anthropic SDK's RawContentBlockStartEvent.content_block is a
discriminated union of 12 block types. It has no McpToolUseBlock. The
M2.7 model can emit an MCP tool use block, which the SDK then leaves as
a plain dict - and the accumulator's next line calls .model_dump() on
it.

This captures the raw SSE frames and, for every content_block_start,
reports the block type and whether the SDK's own union can validate it.
It also checks the SDK for block classes the union does not mention.

The api key is never printed.

Usage: python3 find_unknown_block.py
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from collections import Counter
from pathlib import Path

HERMES = Path("/home/alex_chiang/.hermes/hermes-agent")
SITE = next((HERMES / "venv" / "lib").glob("python3.*")) / "site-packages"
sys.path.append(str(HERMES))
sys.path.append(str(SITE))

ENV = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm/.env")
BASE = "https://api.minimax.io/anthropic/v1/messages"
MODEL = "MiniMax-M2.7"

REQUEST = Path("/home/alex_chiang/ai-electronics-ms7a37/logs/queue/requests/"
               "gate-barcode-scanner-ms7a37-g0.json")

# An MCP tool - MiniMax can answer with an mcp_tool_use block.
MCP_TOOL = {
    "type": "mcp",
    "server_label": "demo",
    "name": "search",
    "input": {"query": "barcode scanner"},
}

TOOLS = [
    {
        "name": "skill_view",
        "description": "Load a skill by name.",
        "input_schema": {
            "type": "object",
            "properties": {"name": {"type": "string"}},
            "required": ["name"],
        },
    },
    {
        "name": "mcp__demo__search",
        "description": "Search the demo MCP server.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        },
    },
]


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
    from anthropic.types.raw_content_block_start_event import ContentBlock as RawUnion

    known = {m.__name__ for m in getattr(RawUnion, "__args__", ())}
    print("SDK union block types:", sorted(known))
    # Block classes the SDK ships but the union does not list.
    shipped = {n for n in dir(t) if n.endswith("Block")}
    print("SDK block classes not in the union:", sorted(shipped - known))
    print()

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
    unknown: list[dict] = []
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
        if ctype not in {k.lower() for k in known}:
            unknown.append(cb)

    print("content_block_start types seen:", dict(seen))
    if unknown:
        print()
        print("BLOCKS THE SDK CANNOT MODEL:")
        for cb in unknown:
            print(f"  type={cb.get('type')} keys={sorted(cb.keys())}")
        return 1
    print()
    print("RESULT: every block type is in the SDK union")
    return 0


if __name__ == "__main__":
    sys.exit(main())
