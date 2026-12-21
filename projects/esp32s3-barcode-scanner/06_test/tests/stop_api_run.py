"""Stop a running Hermes API run by its run id.

Killing the relay_queue process does not stop the agent session it
started: the session keeps running inside the profile's API server and
keeps writing files. The API has POST /v1/runs/{id}/stop for that.

Usage:
    python3 stop_api_run.py <profile> <run_id> [<run_id> ...]

The profile is a directory name under ~/.hermes/profiles/. Credentials are
read from the profile's own api.json and are never printed.
"""
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

PROFILES = Path.home() / ".hermes" / "profiles"
# The relay queue keeps the API credentials here, not in the profile
# directory: this is the same file queue_core.py talks to.
QUEUE_API = Path.home() / ".config" / "ms7a37-queue" / "api.json"


def stop(profile: str, run_id: str) -> tuple[int, str]:
    api = QUEUE_API if QUEUE_API.exists() else PROFILES / profile / "api.json"
    if not api.exists():
        return 0, f"no api.json for profile {profile}"
    cfg = json.loads(api.read_text(encoding="utf-8"))
    # The file holds one entry per profile: {"<profile>": {"url":..., "key":...}}
    entry = cfg.get(profile) if isinstance(cfg, dict) else None
    if not isinstance(entry, dict):
        entry = cfg if isinstance(cfg, dict) else {}
    base = (entry.get("url") or entry.get("api_base_url") or entry.get("base_url")
            or entry.get("server_url") or "").rstrip("/")
    key = (entry.get("key") or entry.get("api_key") or entry.get("apiKey") or "")
    if not base:
        return 0, f"no base url for profile {profile} in {api}"
    url = f"{base}/v1/runs/{run_id}/stop"
    req = urllib.request.Request(url, method="POST")
    if key:
        req.add_header("Authorization", f"Bearer {key}")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, str(e)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    prof = sys.argv[1]
    for rid in sys.argv[2:]:
        code, body = stop(prof, rid)
        print(f"{rid}: HTTP {code} {body[:300]}")
