#!/usr/bin/env python3
"""Advance the authorised queue chains.

2026-12-23 (owner): "派這個補檔棒，等補檔棒通過、1b 也通過後，就接棒 2".
The web page advances the chains on every status refresh, but the owner
does not necessarily keep the page open. The watchdog (every minute)
calls this script so a chain never waits for a browser.

This script starts a queue ONLY when:
  * the chain file says authorised, and
  * the previous step of the chain is really done (runner state "done"
    and every work baton's QA verdict "pass").

Nothing else is ever started. Exit code 0 always - a failure here must
not take the watchdog down.

2026-12-30 (owner, "G2~G4要可以自動完成"): it also runs gate_auto.tick(),
which starts G2/G3/G4 after the previous gate is approved and gives a gate
that ran out of returns one PM fix round. G5 and G6 are never started.
"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

try:
    import queue_core as qc
except Exception as e:  # pragma: no cover - the watchdog must not die
    print(f"chain advance: cannot import queue_core: {e}")
    raise SystemExit(0)

try:
    msgs = qc.auto_advance_chains()
except Exception as e:  # pragma: no cover
    print(f"chain advance failed: {type(e).__name__}: {e}")
    msgs = []

# 2026-12-30 (owner): G2-G4 run by themselves - start the next gate after
# an approval and give a gate that ran out of returns its PM fix round.
try:
    import gate_auto
    msgs += gate_auto.tick()
except Exception as e:  # pragma: no cover
    print(f"gate auto failed: {type(e).__name__}: {e}")

for m in msgs:
    print(time.strftime("%Y-%m-%d %H:%M:%S"), m)
if msgs:
    print(json.dumps({"advanced": len(msgs)}, ensure_ascii=False))
raise SystemExit(0)
