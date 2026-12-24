"""The full record of the 15:53 failure burst.

Usage: python3 burst_detail.py
"""
from __future__ import annotations

import re
from pathlib import Path

LOG = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm/logs/errors.log")
LINES = LOG.read_text(encoding="utf-8", errors="replace").splitlines()

# The burst: the first model_dump entry and everything up to the next
# entry that is not part of the same traceback.
START = None
for i, line in enumerate(LINES):
    if "model_dump" in line and "2026-12-21 15:53" in "\n".join(LINES[max(0, i - 6):i]):
        START = i
        break

if START is None:
    print("could not find the burst")
    raise SystemExit(1)

print("=" * 70)
print("the first failure of the 15:53 burst")
print("=" * 70)
lo = max(0, START - 20)
for line in LINES[lo:START + 30]:
    print(line[:200])
print()
print("=" * 70)
print("the tail of the burst")
print("=" * 70)
END = None
for i in range(START, len(LINES)):
    if "model_dump" not in LINES[i] and re.search(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", LINES[i]):
        if i > START + 5:
            END = i
            break
if END:
    for line in LINES[max(START, END - 30):END]:
        print(line[:200])
