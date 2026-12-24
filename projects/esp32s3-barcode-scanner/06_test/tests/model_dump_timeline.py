"""When did the model_dump failures happen, and were they all the same?

Usage: python3 model_dump_timeline.py
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

LOG = Path("/home/alex_chiang/.hermes/profiles/ms7a37-pm/logs/errors.log")
TEXT = LOG.read_text(encoding="utf-8", errors="replace")

STAMP = re.compile(r"^(\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}:\d{2})")
PROVIDER = re.compile(r"provider=(\S+)")
BASE = re.compile(r"base_url=(\S+)")

rows = []
current = None
for line in TEXT.splitlines():
    m = STAMP.match(line)
    if m:
        current = m.group(1)
    if "model_dump" in line:
        rows.append((current, line))

print(f"lines mentioning model_dump: {len(rows)}")
print()

# The timestamp sits on the same line or the one before.
stamps = [r[0] for r in rows if r[0]]
if stamps:
    print(f"first seen: {stamps[0]}")
    print(f"last seen:  {stamps[-1]}")
    print()
    per_day = Counter(s[:10] for s in stamps)
    print("per day:")
    for d in sorted(per_day):
        print(f"  {d}  {per_day[d]}")
    print()

print("per hour:")
per_hour = Counter(s[:13] for s in stamps)
for h in sorted(per_hour):
    print(f"  {h}  {per_hour[h]}")
print()

print("the provider / base_url in those entries:")
prov = Counter()
for _, line in rows:
    p = PROVIDER.search(line)
    b = BASE.search(line)
    prov[(p.group(1) if p else "?", b.group(1) if b else "?")] += 1
for (p, b), n in prov.most_common():
    print(f"  {n:>3}x  provider={p}  base_url={b}")
