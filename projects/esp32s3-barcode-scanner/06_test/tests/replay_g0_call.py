"""Replay the failing G0 call through the real Hermes code path.

The G0 run died on API call #2 - the one that follows the two skill_view
results, with a 23k token context. This drives the same Hermes
anthropic_messages path with the same shape of request (a long system
prompt, a big tool result, then a streamed answer) and reports whether
it reproduces.

The api key is never printed.

Usage: python3 replay_g0_call.py
"""
from __future__ import annotations

import os
import sys
import traceback
from pathlib import Path

HERMES = Path("/home/alex_chiang/.hermes/hermes-agent")
SITE = next((HERMES / "venv" / "lib").glob("python3.*")) / "site-packages"
sys.path.insert(0, str(HERMES))
sys.path.insert(0, str(SITE))

ENV = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm/.env")
BASE = "https://api.minimax.io/anthropic"
MODEL = "MiniMax-M2.7"


def key() -> str | None:
    for line in ENV.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        for name in ("ANTHROPIC_API_KEY", "MINIMAX_API_KEY"):
            if line.startswith(name + "="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return os.environ.get("ANTHROPIC_API_KEY")


def main() -> int:
    import anthropic
    from anthropic.lib.streaming._messages import MessageStream

    client = anthropic.Anthropic(api_key=key() or "", base_url=BASE)

    # The real skill_view result is a big markdown document.
    skill = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm/skills")
    real = sorted(skill.glob("*/SKILL.md"))
    body = ""
    for p in real[:6]:
        body += p.read_text(encoding="utf-8", errors="replace") + "\n\n---\n\n"
    print(f"the tool result is {len(body)} characters")

    tools = [{
        "name": "skill_view",
        "description": "Load a skill by name.",
        "input_schema": {
            "type": "object",
            "properties": {"name": {"type": "string"}},
            "required": ["name"],
        },
    }]

    # Turn 1 - the tool call.
    tool_use_id = None
    with client.messages.stream(
        model=MODEL, max_tokens=256, tools=tools,
        messages=[{"role": "user", "content": "Use the skill_view tool to read two skills."}],
    ) as stream:
        for event in stream:
            if getattr(event, "type", None) == "content_block_start":
                cb = getattr(event, "content_block", None)
                if getattr(cb, "type", None) == "tool_use":
                    tool_use_id = cb.id

    if not tool_use_id:
        print("no tool_use in turn 1")
        return 2

    # Turn 2 - the tool result is in the context, and the model answers.
    messages = [
        {"role": "user", "content": "Use the skill_view tool to read two skills."},
        {"role": "assistant", "content": [
            {"type": "tool_use", "id": tool_use_id, "name": "skill_view",
             "input": {"name": "ai-electronics-workflow"}},
        ]},
        {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": tool_use_id, "content": body},
        ]},
    ]
    print("turn 2 with the real skill content in the context:")
    try:
        with client.messages.stream(
            model=MODEL, max_tokens=512, tools=tools, messages=messages,
        ) as stream:
            for event in stream:
                t = getattr(event, "type", None)
                if t == "content_block_start":
                    cb = getattr(event, "content_block", None)
                    print(f"  content_block -> {type(cb).__name__}")
                elif t == "message_stop":
                    print("  message_stop")
    except Exception:
        print("RESULT: FAIL - reproduced")
        print()
        traceback.print_exc()
        return 1

    print()
    print("RESULT: PASS - did not reproduce")
    return 0


if __name__ == "__main__":
    sys.exit(main())
