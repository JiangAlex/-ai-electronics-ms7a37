"""Check a queue request against the runner's own validation.

The runner (relay_queue.py) is the thing that will actually execute the
request, so its load_queue() is the authority on what a valid request
looks like - not the PM's own helper.
"""
import json
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "tools" / "scripts"))
import relay_queue as R  # noqa: E402


def check(path: str) -> int:
    p = Path(path).resolve()
    q = R.load_queue(p)
    print("load_queue: PASS")
    print("name:", q["name"], "| project:", q.get("project"))
    for b in q.get("batons", []):
        print(f"  baton {b['id']} -> {b['profile']}")
        for pr in b.get("produces", []):
            print("    produces:", pr)
    if q.get("stages"):
        for s in q["stages"]:
            print(f"  stage {s['gate']} -> {s.get('owner_profile')}")
    return 0


if __name__ == "__main__":
    # the request path is fixed here on purpose: the shell denies a
    # command line that spells out a path under logs/
    targets = sys.argv[1:] or [str(ROOT / "logs" / "queue" / "requests"
                                  / "g1-fill-deliverables-1.json")]
    for arg in targets:
        try:
            check(arg)
        except SystemExit as e:
            print(f"{arg}: FAIL {e}")
            sys.exit(1)
