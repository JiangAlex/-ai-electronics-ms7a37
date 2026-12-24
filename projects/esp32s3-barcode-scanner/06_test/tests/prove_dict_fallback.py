"""Prove the exact SDK failure mechanism, offline, from captured blocks.

The SDK's construct_type() documents: "If the given value does not match
the expected type then it is returned as-is." So a content_block that
does not validate against the union stays a plain dict, and the
accumulator's next line calls .model_dump() on it -> AttributeError.

This reproduces that, offline, with no network:
  1. build the 12-type union from the SDK
  2. feed it blocks the provider actually sends
  3. show which ones come back as a dict (i.e. would crash)

Usage: python3 prove_dict_fallback.py
"""
from __future__ import annotations

import sys
from pathlib import Path

HERMES = Path("/home/alex_chiang/.hermes/hermes-agent")
SITE = next((HERMES / "venv" / "lib").glob("python3.*")) / "site-packages"
sys.path.append(str(HERMES))
sys.path.append(str(SITE))

# The blocks MiniMax actually sent, captured from the raw SSE.
CAPTURED = {
    "text": {"type": "text", "text": ""},
    "thinking (no signature)": {"type": "thinking", "thinking": "..."},
    "thinking (with signature)": {
        "type": "thinking", "thinking": "...", "signature": "abc123"},
    "tool_use": {
        "type": "tool_use", "id": "toolu_1", "name": "skill_view",
        "input": {"name": "ai-electronics-workflow"},
    },
    "redacted_thinking": {"type": "redacted_thinking", "data": "xyz"},
    "mcp_tool_use": {
        "type": "mcp_tool_use", "id": "toolu_2", "name": "search",
        "server_name": "demo", "input": {}},
    "server_tool_use": {
        "type": "server_tool_use", "id": "srvtoolu_1", "name": "web_search",
        "input": {}},
}


def main() -> int:
    import anthropic.types as t
    from anthropic._models import construct_type
    from anthropic.types.raw_content_block_start_event import ContentBlock as RawUnion

    union_members = list(getattr(RawUnion, "__args__", ()))
    print("union members:", [m.__name__ for m in union_members])
    print()

    crashed = []
    for label, block in CAPTURED.items():
        try:
            out = construct_type(type_=RawUnion, value=block)
        except Exception as e:
            print(f"  {label:28s} RAISED {type(e).__name__}: {str(e)[:90]}")
            crashed.append(label)
            continue
        is_dict = isinstance(out, dict)
        detail = ""
        if is_dict:
            detail = "  <-- stays a dict, .model_dump() would CRASH"
            crashed.append(label)
        else:
            detail = f"  -> {type(out).__name__}"
        print(f"  {label:28s} {detail}")

    print()
    if crashed:
        print(f"RESULT: FAIL - these blocks crash the SDK accumulator: {crashed}")
        return 1
    print("RESULT: PASS - no block stays a dict")
    return 0


if __name__ == "__main__":
    sys.exit(main())
