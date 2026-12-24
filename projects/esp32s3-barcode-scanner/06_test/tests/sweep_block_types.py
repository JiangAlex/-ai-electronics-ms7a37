"""What content_block types does the provider actually send?

The SDK's accumulator does

    construct_type(type_=ParsedContentBlock, value=event.content_block.model_dump())

and that only works when content_block is one of the block types the
SDK knows. When the provider sends a block type the SDK does not know,
pydantic cannot match it and the field stays a plain dict - which is
exactly the 'dict' object has no attribute 'model_dump' failure.

So this sweeps the raw SSE stream with the real G0 prompt and the real
tool set, records every content_block type the provider emits, and
marks which of them the SDK does not know.

The api key is never printed.

Usage: python3 sweep_block_types.py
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
sys.path.insert(0, str(HERMES))
sys.path.insert(0, str(SITE))

ENV = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm/.env")
BASE = "https://api.minimax.io/anthropic"
MODEL = "MiniMax-M2.7"
ROUNDS = 8

REQUEST = Path("/home/alex_chiang/ai-electronics-ms7a37/logs/queue/requests/"
               "gate-barcode-scanner-ms7a37-g0.json")

TOOLS = [
    {"name": "skill_view",
     "description": "Load a skill by name.",
     "input_schema": {"type": "object",
                      "properties": {"name": {"type": "string"}},
                      "required": ["name"]}},
    {"name": "write_file",
     "description": "Write a file.",
     "input_schema": {"type": "object",
                      "properties": {"path": {"type": "string"},
                                     "content": {"type": "string"}},
                      "required": ["path", "content"]}},
    {"name": "terminal",
     "description": "Run a shell command.",
     "input_schema": {"type": "object",
                      "properties": {"command": {"type": "string"}},
                      "required": ["command"]}},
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
    stage = req["stages"][0]
    return (stage["assign_prompt"] + "\n\n" + stage["work_prompt"])


def raw_stream(prompt: str) -> list[dict]:
    body = {
        "model": MODEL,
        "max_tokens": 2000,
        "stream": True,
        "tools": TOOLS,
        "messages": [{"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(
        BASE + "/v1/messages",
        data=json.dumps(body).encode(),
        headers={"content-type": "application/json",
                 "x-api-key": key() or "",
                 "anthropic-version": "2023-06-01"},
    )
    events = []
    with urllib.request.urlopen(req, timeout=180) as r:
        for line in r.read().decode("utf-8", "replace").splitlines():
            if not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if not payload or payload == "[DONE]":
                continue
            try:
                events.append(json.loads(payload))
            except json.JSONDecodeError:
                pass
    return events


def main() -> int:
    from anthropic.types import RawContentBlockStartEvent

    known = set()
    for name in ("TextBlock", "ThinkingBlock", "RedactedThinkingBlock",
                 "ToolUseBlock", "ServerToolUseBlock",
                 "WebSearchToolResultBlock", "WebFetchToolResultBlock",
                 "CodeExecutionToolResultBlock", "BashCodeExecutionToolResultBlock",
                 "TextEditorCodeExecutionToolResultBlock",
                 "ToolSearchToolResultBlock", "ContainerUploadBlock"):
        cls = getattr(__import__("anthropic.types", fromlist=[name]), name, None)
        if cls is not None:
            known.add(name)
    # The SDK matches on the "type" literal of each block, not the class
    # name, so collect the literals from the union members.
    from anthropic.types import RawContentBlockStartEvent as R
    import typing
    ann = R.model_fields["content_block"].annotation
    members = typing.get_args(ann)
    literals = set()
    for m in members:
        f = getattr(m, "model_fields", {})
        lit = f.get("type")
        if lit is not None and hasattr(lit, "annotation"):
            for v in typing.get_args(lit.annotation):
                if isinstance(v, str):
                    literals.add(v)
    print("the SDK knows these block types:")
    print("  " + ", ".join(sorted(literals)))
    print()

    prompt = g0_prompt()
    print(f"the G0 prompt is {len(prompt)} characters")
    print()

    seen = Counter()
    unknown = []
    for r in range(ROUNDS):
        try:
            events = raw_stream(prompt)
        except Exception as e:
            print(f"round {r+1}: the request failed - {type(e).__name__}")
            continue
        for e in events:
            if e.get("type") != "content_block_start":
                continue
            cb = e.get("content_block")
            if not isinstance(cb, dict):
                continue
            t = cb.get("type")
            seen[t] += 1
            if t not in literals:
                unknown.append(cb)

    print(f"block types the provider sent: {dict(seen)}")
    print()
    if unknown:
        print(f"RESULT: FAIL - {len(unknown)} block(s) the SDK does not know")
        for cb in unknown[:5]:
            print(f"   {json.dumps(cb, ensure_ascii=False)[:300]}")
        return 1
    print("RESULT: PASS - every block type the provider sent is one the SDK knows")
    print("        (the fault is intermittent; this sweep did not catch it)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
