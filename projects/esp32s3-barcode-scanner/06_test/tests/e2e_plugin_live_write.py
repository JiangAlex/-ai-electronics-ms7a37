"""End-to-end: does a gateway write into a project it never saw at boot?

The plugin is supposed to refresh HERMES_WRITE_SAFE_ROOT in the running
gateway when a new project appears, so the agent can write into it
without restarting anything.

This creates a project through the web API, then asks a running gateway
(a profile that was NOT restarted afterwards) to write a file into it.
Success proves the plugin hook works in the live process.

Usage: python3 e2e_plugin_live_write.py
"""
from __future__ import annotations

import json
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

WEB = "http://127.0.0.1:8766"
API = Path("/home/alex_chiang/.config/ms7a37-queue/api.json")
PROBE = "plugin-live-write-probe"


def post(url: str, payload: dict, key: str = "") -> tuple[int, str]:
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    if key:
        req.add_header("Authorization", f"Bearer {key}")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        return 0, f"{type(e).__name__}: {e}"


def api_credentials(profile: str) -> tuple[str, str]:
    """The API base url and key of one profile."""
    cfg = json.loads(API.read_text())
    entry = cfg.get(profile) or {}
    return entry.get("url", ""), entry.get("key", "")


def create_run(profile: str, prompt: str) -> tuple[int, str, str]:
    base, key = api_credentials(profile)
    status, body = post(
        f"{base}/v1/runs",
        {"profile": profile, "prompt": prompt},
        key=key,
    )
    run_id = ""
    try:
        run_id = json.loads(body).get("run_id", "") or ""
    except ValueError:
        pass
    return status, run_id, body


def wait_for_run(base: str, key: str, run_id: str, timeout: float = 240.0) -> dict:
    deadline = time.time() + timeout
    last: dict = {}
    while time.time() < deadline:
        req = urllib.request.Request(f"{base}/v1/runs/{run_id}")
        if key:
            req.add_header("Authorization", f"Bearer {key}")
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                last = json.loads(r.read().decode("utf-8", "replace"))
        except Exception as e:  # noqa: BLE001
            last = {"error": f"{type(e).__name__}: {e}"}
        status = last.get("status") or last.get("state")
        if status in ("done", "completed", "failed", "error", "cancelled"):
            return last
        time.sleep(5)
    return last


def main() -> int:
    print("1. create the project through the web API")
    status, body = post(f"{WEB}/api/project/create", {"name": PROBE})
    print(f"   POST /api/project/create -> {status}")
    print(f"   {body[:300]}")
    if status != 200:
        print("RESULT: the web API refused the project")
        return 1

    print()
    print("2. ask a running gateway to write into it (no restart)")
    target = f"projects/{PROBE}/06_test/_live_write_probe.md"
    prompt = (
        f"Write a file at {target} with the single line: live write probe. "
        "Use the write_file tool. Do nothing else."
    )
    status, run_id, body = create_run("ms7a37-pm", prompt)
    print(f"   POST /v1/runs -> {status} run_id={run_id}")
    if status not in (200, 201, 202) or not run_id:
        print(f"   {body[:400]}")
        print("RESULT: could not start the run")
        return 1

    base, key = api_credentials("ms7a37-pm")
    result = wait_for_run(base, key, run_id)
    print(f"   run finished: {result.get('status') or result.get('state')}")

    print()
    print("3. check the file on disk")
    path = Path("/home/alex_chiang/ai-electronics-ms7a37") / target
    ok = path.exists()
    print(f"   {path}")
    print(f"   exists: {ok}")
    if ok:
        print(f"   content: {path.read_text(encoding='utf-8', errors='replace').strip()[:80]}")
    print()
    print("RESULT: PASS" if ok else "RESULT: THE FILE WAS NOT WRITTEN")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
