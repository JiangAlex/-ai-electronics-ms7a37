"""Did the provider recover after the 15:53-16:11 window?

The model_dump failures all fall inside one 18 minute window. This
walks the pm agent log and counts, per minute, the successful API
calls and the failed ones, so the recovery point is visible.

Usage: python3 provider_recovery.py
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

LOG = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm/logs/agent.log")
TEXT = LOG.read_text(encoding="utf-8", errors="replace")

STAMP = re.compile(r"^(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2}):\d{2}")
API = re.compile(r"API call #\d+")
FAIL = re.compile(r"model_dump|API error|run\.failed")

ok = Counter()
bad = Counter()
minute_of = None

for line in TEXT.splitlines():
    m = STAMP.match(line)
    if m:
        minute_of = f"{m.group(1)} {m.group(2)}"
    if minute_of is None:
        continue
    if FAIL.search(line):
        bad[minute_of] += 1
    elif API.search(line):
        ok[minute_of] += 1

print("minute        ok  fail")
for minute in sorted(set(ok) | set(bad)):
    if bad[minute] or ok[minute] > 2:
        print(f"{minute}  {ok[minute]:>3}  {bad[minute]:>4}")

print()
print(f"total successful API lines: {sum(ok.values())}")
print(f"total failure lines:        {sum(bad.values())}")
print()
last_bad = max((m for m in bad if bad[m]), default=None)
first_ok_after = None
if last_bad:
    later = sorted(m for m in ok if m > last_bad)
    first_ok_after = later[0] if later else None
print(f"last failure minute:  {last_bad}")
print(f"first success after:  {first_ok_after}")
