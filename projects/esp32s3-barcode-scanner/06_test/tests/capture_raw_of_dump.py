"""Capture the raw SSE of the exact failing request.

The anthropic SDK replay of the dumped body passed. The one thing the
replay does NOT exercise is Hermes's relay layer, which intercepts the
provider's SSE and re-emits it. This sends the dumped body straight at
the provider over plain HTTP and prints the raw content_block_start
frames - the frames the SDK would have had to model.

If a frame carries a block type outside the SDK's union of 12, that is
the crash: construct_type() returns the value as-is, so it stays a
dict, and the accumulator's .model_dump() explodes.

The api key is never printed.

Usage: python3 capture_raw_of_dump.py
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.request
from collections import Counter
from pathlib import Path

HERMES = Path("/home/alex_chiang/.hermes/hermes-agent")
SITE = next((HERMES / "venv" / "lib").glob("python3.*")) / "site-packages"
sys.path.append(str(HERMES))
sys.path.append(str(SITE))

DUMPS = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm/sessions")
ENV = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm/.env")
URL = "https://api.minimax.io/anthropic/v1/messages"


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
    from anthropic.types.raw_content_block_start_event import ContentBlock as RawUnion

    # The union is Annotated[Union[...]]; unwrap to the member classes so
    # the type names can be compared with the provider's block types.
    members = []
    for m in getattr(RawUnion, "__args__", ()):
        for sub in getattr(m, "__args__", ()):
            members.append(sub)
    # The provider's wire types use snake_case ("tool_use"); the SDK class
    # names are CamelCase ("ToolUseBlock"). Compare on the wire spelling.
    union = set()
    for m in members:
        wire = m.__name__.replace("Block", "")
        union.add(wire.lower())
        union.add(re.sub(r"(?<!^)(?=[A-Z])", "_", wire).lower())
    print("SDK union types:", sorted(union))
    print()

    data = json.loads(latest_dump().read_text(encoding="utf-8"))
    body = dict(data["request"]["body"])
    body["stream"] = True
    body["max_tokens"] = min(int(body.get("max_tokens", 4096)), 32768)

    req = urllib.request.Request(
        URL,
        data=json.dumps(body).encode(),
        headers={"content-type": "application/json",
                 "anthropic-version": "2023-06-01",
                 "authorization": "Bearer " + (key() or "")},
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        raw = r.read().decode("utf-8", "replace")

    seen: Counter[str] = Counter()
    unknown: dict[str, dict] = {}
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
        if ctype not in union:
            unknown[ctype] = cb

    print("content_block_start types in the raw stream:")
    for t, n in seen.most_common():
        mark = "OK   " if t in union else "CRASH"
        print(f"  {mark} {t}: {n}")
    print()
    if unknown:
        print("BLOCKS OUTSIDE THE SDK UNION (these crash the accumulator):")
        for t, cb in unknown.items():
            print(f"  type={t}")
            print(f"  keys={sorted(cb.keys())}")
            print(f"  raw={json.dumps(cb, ensure_ascii=False)[:400]}")
        return 1
    print("RESULT: every raw block type is in the SDK union")
    return 0


if __name__ == "__main__":
    sys.exit(main())
