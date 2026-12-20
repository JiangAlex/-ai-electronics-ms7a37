#!/usr/bin/env python3
"""fw_flash: request a firmware flash; the OWNER's approval runs it (Kiro 2026-12-14, Redmine #156).

2026-12-17 (owner): host_overrides.json "fw_flash_approval": false (MS-7A37) flashes right away through
the same code the approval path uses (relay_queue.resolve_pending: argv check, log in logs/queue/flash/,
notice). Default (no entry) keeps the owner approval.

The firmware agent (orgarch-fw) may not run `pio ... -t upload` / esptool itself (approvals.deny).
This script only builds the request:
  1. checks the env exists in the firmware repo's platformio.ini;
  2. writes logs/queue/pending/flash__<time>.json (kind "flash");
  3. notifies the owner (same target as the queues, if configured).
Nothing is flashed here. The owner approves with `relay_queue.py approve` (terminal) or `/q approve`
(PM private chat); the approver's process then runs the upload and records the result.

Usage: fw_flash.py --env lcd28 [--port /dev/ttyACM0] [--note "why"]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import profile_names as pn  # noqa: E402  per-host profile names (host_overrides.json)

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
FW_REPO = ROOT / "projects" / "esp32s3-barcode-scanner" / "05_firmware" / "repo"  # Redmine #157
PENDING_DIR = ROOT / "logs" / "queue" / "pending"
NOTIFY_FILE = Path.home() / ".config" / "ms7a37-queue" / "notify.json"


def main() -> int:
    ap = argparse.ArgumentParser(description="request a firmware flash (owner approval required)")
    ap.add_argument("--env", required=True)
    ap.add_argument("--port")
    ap.add_argument("--note", default="")
    a = ap.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", a.env):
        print("env 名稱不合法")
        return 2
    if a.port and not re.fullmatch(r"/dev/tty[A-Za-z0-9]{1,20}", a.port):
        print("port 只能是 /dev/ttyXXX")
        return 2
    ini = (FW_REPO / "platformio.ini").read_text(encoding="utf-8")
    if f"[env:{a.env}]" not in ini:
        envs = re.findall(r"^\[env:([^\]]+)\]", ini, re.M)
        print(f"platformio.ini 沒有 env {a.env}；可用：{envs}")
        return 2
    PENDING_DIR.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%d_%H%M%S")
    cmd = ["pio", "run", "-d", str(FW_REPO), "-e", a.env, "-t", "upload"] + (["--upload-port", a.port] if a.port else [])
    req = {"kind": "flash", "queue": "firmware", "baton": f"flash-{a.env}", "profile": os.environ.get("HERMES_PROFILE", pn.name("orgarch-fw")),
           "run_id": "", "env": a.env, "port": a.port, "repo": str(FW_REPO), "argv": cmd,
           "command": " ".join(cmd), "description": "燒錄韌體到實體板" + (f"：{a.note[:200]}" if a.note else ""),
           "choices": ["once", "deny"], "requested": time.time(), "host": os.uname().nodename}
    f = PENDING_DIR / f"flash__{ts}.json"
    f.write_text(json.dumps(req, ensure_ascii=False, indent=1), encoding="utf-8")
    try:
        host = json.loads((ROOT / "host_overrides.json").read_text(encoding="utf-8"))
    except Exception:
        host = {}
    if host.get("fw_flash_approval") is False:
        import relay_queue  # same directory; reuse the owner-approval flash code
        print(f"本機設定不需老闆批准，直接燒錄（{f.name}）")
        return relay_queue.resolve_pending(f, req, "once", via="自動（本機不需批准）", echo=True)
    print(f"已送出燒錄申請（{f.name}），等老闆批准；本程式不會燒錄。")
    try:  # optional push, never fatal
        import subprocess
        tgt = json.loads(NOTIFY_FILE.read_text()).get("target") if NOTIFY_FILE.exists() else None
        if tgt:
            subprocess.run([str(Path.home() / ".local" / "bin" / "hermes"), "--profile", pn.name("orgarch"), "send", "-q", "-t", tgt,
                            f"【韌體】申請燒錄 {a.env}{'（' + a.port + '）' if a.port else ''}：{a.note[:100]}　批准：relay_queue.py approve 或 /q approve"],
                           capture_output=True, timeout=60)
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
