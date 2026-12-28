"""Run a queue with automatic retry on API-layer transient failures.

Why this exists
---------------
On 2026-12-21 the queue run gate-barcode-scanner-ms7a37-g0 died twice
with the same error:

    run.failed 'dict' object has no attribute 'model_dump'

The anthropic SDK's stream accumulator calls .model_dump() on a
content_block it could not model, so the whole run died. The fault is
provider-side and intermittent - 26 hits inside an 18 minute window,
hitting two independent sessions at once. The queue runner itself has
no retry: one failed baton stops the whole queue.

This wrapper runs relay_queue.py and, when the failure is an API-layer
transient fault, runs it again. The retry is honest:

  * only API-layer faults are retried (never a missing output, never a
    rejected command, never a QA failure)
  * every attempt is recorded in the runner log
  * the request, the state file and the baton logs are left exactly as
    relay_queue.py wrote them, so the evidence trail is untouched

What counts as an API-layer transient fault
-------------------------------------------
The provider/SDK layer failing to deliver a response at all:
  * the anthropic SDK's content_block mismatch (the observed failure)
  * a provider stream that dies before delivering anything
  * connection resets and read timeouts to the provider
A failure that mentions a missing output, a placeholder output, a
denied command or a QA verdict is NOT transient - that is a real
result and is reported as-is.

Usage: python3 queue_runner_with_retry.py <queue_file> [--max-attempts N]
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]   # tools/workflow/ -> workstation root
QUEUE_SCRIPT = ROOT / "tools" / "scripts" / "relay_queue.py"
STATE_DIR = ROOT / "logs" / "queue"

DEFAULT_MAX_ATTEMPTS = 3
BACKOFF_SEC = [20, 60, 150]

# Faults that live in the provider / SDK transport layer. The runner
# reports them in the baton note, which starts with "run.failed ...".
TRANSIENT_PATTERNS = [
    re.compile(r"run\.failed .*model_dump"),
    re.compile(r"run\.failed .*'dict' object has no attribute"),
    re.compile(r"run\.failed .*RawContentBlockStartEvent"),
    re.compile(r"run\.failed .*expected ident at line"),
    re.compile(r"run\.failed .*connection reset"),
    re.compile(r"run\.failed .*connection closed"),
    re.compile(r"run\.failed .*RemoteProtocolError"),
    re.compile(r"run\.failed .*read timeout"),
    re.compile(r"run\.failed .*incomplete chunked read"),
    re.compile(r"run\.failed .*EmptyStreamError"),
    re.compile(r"run\.failed .*empty stream"),
]

# Faults that are a real result, never a transient one.
NOT_TRANSIENT_PATTERNS = [
    re.compile(r"沒有產出"),
    re.compile(r"產出是佔位內容"),
    re.compile(r"前置檔案不存在"),
    re.compile(r"佇列腳本錯誤"),
    re.compile(r"等批准"),
    re.compile(r"等你處理"),
]

# 2026-12-26 (PM): an API-layer rate limit is a transport fault, and
# the "沒有產出" clause the runner appends to it is a CONSEQUENCE of the
# fault, not an independent real result. The baton never got to work.
# So the rate limit is checked FIRST and wins over the not-transient
# list - otherwise a 429 kills the queue with no retry.
RATE_LIMIT_PATTERNS = [
    re.compile(r"run\.failed .*\b429\b"),
    re.compile(r"run\.failed .*rate limit"),
    re.compile(r"run\.failed .*too many requests"),
]


def is_transient(note: str) -> bool:
    """True when the failure is an API-layer transient fault."""
    if not note:
        return False
    if any(pat.search(note) for pat in RATE_LIMIT_PATTERNS):
        return True
    for pat in NOT_TRANSIENT_PATTERNS:
        if pat.search(note):
            return False
    return any(pat.search(note) for pat in TRANSIENT_PATTERNS)


def read_state(queue_name: str) -> dict:
    spath = STATE_DIR / f"{queue_name}.state.json"
    try:
        return json.loads(spath.read_text(encoding="utf-8"))
    except Exception:
        return {}


def failed_notes(state: dict) -> list[str]:
    """The notes of the batons that failed."""
    out = []
    for b in state.get("batons") or []:
        if b.get("status") == "failed":
            out.append(str(b.get("note") or ""))
    return out


def main(argv=None) -> int:
    """Run the queue, retrying API-layer transient faults.

    argv defaults to sys.argv[1:]. Exposed as main_for(list) so the
    attempt loop can be tested without touching the real argv.
    """
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) < 1:
        print("usage: queue_runner_with_retry.py <queue_file> "
              "[--max-attempts N]", file=sys.stderr)
        return 2
    queue_file = argv[0]
    max_attempts = DEFAULT_MAX_ATTEMPTS
    if "--max-attempts" in argv:
        i = argv.index("--max-attempts")
        max_attempts = int(argv[i + 1])

    qpath = Path(queue_file)
    try:
        queue_name = json.loads(qpath.read_text(encoding="utf-8"))["name"]
    except Exception as e:
        print(f"cannot read the queue file: {e}", file=sys.stderr)
        return 2

    log_path = STATE_DIR / f"{queue_name}.runner.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)

    attempt = 0
    while True:
        attempt += 1
        started = time.strftime("%H:%M:%S")
        with open(log_path, "a", encoding="utf-8") as fh:
            fh.write(f"\n===== attempt {attempt}/{max_attempts} started {started} =====\n")
            fh.flush()
            rc = subprocess.call([sys.executable, str(QUEUE_SCRIPT), "run", str(qpath)],
                                 stdout=fh, stderr=subprocess.STDOUT,
                                 stdin=subprocess.DEVNULL, cwd=str(ROOT))

        state = read_state(queue_name)
        notes = failed_notes(state)
        joined = " | ".join(notes)

        if rc == 0:
            with open(log_path, "a", encoding="utf-8") as fh:
                fh.write(f"===== attempt {attempt} finished rc=0 =====\n")
            print(f"queue {queue_name} finished (attempt {attempt})")
            return 0

        transient = is_transient(joined)
        with open(log_path, "a", encoding="utf-8") as fh:
            fh.write(f"===== attempt {attempt} finished rc={rc} "
                     f"transient={transient} =====\n")
            if transient:
                fh.write(f"note: {joined[:500]}\n")

        if not transient:
            print(f"queue {queue_name} failed (attempt {attempt}), "
                  f"not an API-layer transient fault - not retrying")
            print(f"note: {joined[:300]}")
            return rc

        if attempt >= max_attempts:
            print(f"queue {queue_name} failed {attempt} times on an API-layer "
                  f"transient fault - giving up")
            print(f"note: {joined[:300]}")
            return rc

        wait = BACKOFF_SEC[min(attempt - 1, len(BACKOFF_SEC) - 1)]
        print(f"queue {queue_name} hit an API-layer transient fault "
              f"(attempt {attempt}/{max_attempts}), retrying in {wait}s")
        print(f"note: {joined[:200]}")
        time.sleep(wait)


if __name__ == "__main__":
    sys.exit(main())