#!/usr/bin/env python3
"""PM probe: diagnose why the EasyEDA CLI invoke returns no JSON.

Read-only. Talks to the CLI the same way tools/scripts/part_lookup.py does,
but keeps every intermediate file so the failure can be inspected.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
WORK = ROOT / "projects" / "esp32s3-barcode-scanner" / "logs" / "verify" / "pm_probe"
WORK.mkdir(parents=True, exist_ok=True)
EDA_ENV = {**os.environ, "TMPDIR": "/tmp"}


def run_cli(args: list[str], tag: str, timeout: int = 90) -> tuple[int, str]:
    binp = shutil.which("easyeda-pro")
    if not binp:
        print("NO_BINARY")
        return 1, ""
    out_path = WORK / f"{tag}.out"
    err_path = WORK / f"{tag}.err"
    try:
        with open(out_path, "w") as fh, open(err_path, "w") as eh:
            r = subprocess.run([binp, *args], stdout=fh, stderr=eh,
                               timeout=timeout, start_new_session=True, env=EDA_ENV)
        return r.returncode, out_path.read_text(errors="replace")
    except subprocess.TimeoutExpired:
        return 124, out_path.read_text(errors="replace") if out_path.exists() else ""


def main() -> int:
    print("== doctor ==")
    rc, text = run_cli(["doctor"], "doctor")
    print(f"rc={rc}")
    print(text[-1500:])

    print("== open headless ==")
    rc, text = run_cli(["open", "--headless", "true"], "open")
    print(f"rc={rc}")
    print(text[-1500:])
    sid = None
    for line in reversed(text.splitlines()):
        line = line.strip()
        if line.startswith("{"):
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict) and obj.get("ok"):
                sid = (obj.get("value") or {}).get("sessionId")
            break
    if not sid:
        print("NO_SESSION_ID")
        return 2

    print(f"sessionId={sid}")

    code = """
let out = {cliSpace: typeof _EXTAPI_CLI_COMMAND_SPACE_, api: typeof eda, keys: []};
try { out.keys = Object.keys(eda).slice(0, 40); } catch (e) { out.keysErr = String(e); }
try {
  const r = await eda.lib_Device.search("CL10A106MQ8NNNC", undefined, undefined, undefined, 3, 1);
  out.searched = (r || []).length;
  out.sample = (r || []).slice(0, 2).map(d => ({ name: d.name, sp: (d.otherProperty||{})["Supplier Part"] }));
} catch (e) { out.searchErr = String(e); }
return out;
"""
    code_file = WORK / "probe.js"
    code_file.write_text(code, encoding="utf-8")
    print("== invoke ==")
    rc, text = run_cli(["invoke", "--session", sid, "--timeout", "60000",
                         "--code-file", str(code_file), "--args", "{}"], "invoke", timeout=120)
    print(f"rc={rc}")
    print(text[-2500:])
    err = (WORK / "invoke.err")
    if err.exists():
        e = err.read_text(errors="replace")
        if e.strip():
            print("-- stderr --")
            print(e[-1200:])
    return 0


if __name__ == "__main__":
    sys.exit(main())
