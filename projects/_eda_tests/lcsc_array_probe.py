#!/usr/bin/env python3
"""Standalone probe: does eda.lib_Device.getByLcscIds work when given an ARRAY of C numbers?

Does not import or modify tools/scripts/part_lookup.py. Read-only: opens a headless
session on the running EasyEDA, queries the system library, closes the session.

Usage:
  lcsc_array_probe.py [C编号 ...]            # default: C2848306
  lcsc_array_probe.py --string C2848306      # the old string form, for comparison

Only well-formed codes (^C\\d{1,9}$) are sent: a malformed/unknown code made invoke
return nothing at all (2026-12-19), so it is rejected here before reaching EasyEDA.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

CODE_RE = re.compile(r"^C\d{1,9}$")
TIMEOUT = 60
ENV = {**os.environ, "TMPDIR": "/tmp"}  # CLI finds the owner's socket in /tmp

JS_ARRAY = r"""
const r = await eda.lib_Device.getByLcscIds(__CLI__.args.codes);
return {
  isArray: Array.isArray(r),
  length: Array.isArray(r) ? r.length : null,
  items: (Array.isArray(r) ? r : [r]).map(x => x ? {
    name: x.name,
    supplier_part: (x.otherProperty || {})["Supplier Part"] || null,
    manufacturer_part: (x.otherProperty || {})["Manufacturer Part"] || null,
    keys: Object.keys(x).slice(0, 12),
  } : null),
};
"""

JS_STRING = r"""
const r = await eda.lib_Device.getByLcscIds(__CLI__.args.codes[0]);
return r ? { name: r.name } : null;
"""


def cli(args):
    """Run easyeda-pro; stdout to a file (not a pipe), stderr kept for diagnosis."""
    with tempfile.TemporaryDirectory() as d:
        out, err = Path(d, "out"), Path(d, "err")
        with open(out, "w") as fo, open(err, "w") as fe:
            try:
                rc = subprocess.run(["easyeda-pro", *args], stdout=fo, stderr=fe,
                                    timeout=TIMEOUT, start_new_session=True, env=ENV).returncode
            except subprocess.TimeoutExpired:
                return None, "TIMEOUT", None
        text, etext = out.read_text(errors="replace"), err.read_text(errors="replace")
    for line in reversed(text.splitlines()):
        if line.strip().startswith("{"):
            try:
                return json.loads(line), etext, rc
            except json.JSONDecodeError:
                pass
    return None, etext, rc


def main():
    argv = sys.argv[1:]
    use_string = "--string" in argv
    codes = [c.upper() for c in argv if c != "--string"] or ["C2848306"]
    bad = [c for c in codes if not CODE_RE.match(c)]
    if bad:
        sys.exit(f"bad code(s): {bad}")

    doc, etext, rc = cli(["doctor"])
    if not doc or not doc.get("value", {}).get("connected"):
        sys.exit(f"EasyEDA editor not connected: {doc} {etext[:200]}")

    opened, etext, rc = cli(["open", "--headless", "true"])
    if not opened or not opened.get("ok"):
        sys.exit(f"open failed: {opened} {etext[:300]}")
    sid = opened["value"]["sessionId"]
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as fh:
            fh.write(JS_STRING if use_string else JS_ARRAY)
            js = fh.name
        res, etext, rc = cli(["invoke", "--session", sid, "--timeout", str((TIMEOUT - 5) * 1000),
                              "--code-file", js, "--args", json.dumps({"codes": codes})])
        os.unlink(js)
    finally:
        cli(["session", "close", "--session", sid, "--destroy", "true"])

    mode = "string" if use_string else "array"
    if res is None:
        print(json.dumps({"mode": mode, "codes": codes, "got_json": False, "rc": rc,
                          "stderr_head": etext[:300]}, ensure_ascii=False, indent=2))
        sys.exit(1)
    print(json.dumps({"mode": mode, "codes": codes, "got_json": True, "rc": rc, "result": res},
                     ensure_ascii=False, indent=2))
    sys.exit(0 if res.get("ok") else 1)


if __name__ == "__main__":
    main()
