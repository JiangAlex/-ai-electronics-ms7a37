#!/usr/bin/env python3
"""LCSC / JLCPCB part lookup for electronics-design and manufacturing-qa (phase 2, item 5).

Step 1 (this version): official EasyEDA Pro library via the local EasyEDA CLI.
  lcsc <C-code> [C-code ...]          look up parts by LCSC C-number (max 20)
  search "<keyword>" [limit]          fuzzy keyword search in the EasyEDA system library (limit 1-10)
  Add  --save <project>/<research|manufacturing>  to also write a draft report into
       projects/<project>/01_research/drafts/  or  projects/<project>/07_manufacturing/drafts/

Step 2 (not enabled yet): JLCPCB official Components API for live stock / price.
  stock <C-code> ...                  returns "not configured" until the owner adds
                                      JLCPCB_APP_ID / JLCPCB_API_KEY / JLCPCB_API_SECRET

Guard rails:
  * The JavaScript sent to EasyEDA is fixed in this file; only the codes / keyword
    are passed as data (__CLI__.args). No arbitrary invoke.
  * Read-only library queries. No project is opened; the headless session is closed
    afterwards, and the EasyEDA server is stopped again if this script started it.
  * Results carry NO stock or price (EasyEDA library does not provide them).

Prints one JSON object. Exit 0 on success.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROJECTS_ROOT = ROOT / "projects"
SAVE_DIRS = {"research": ("01_research", "drafts"), "manufacturing": ("07_manufacturing", "drafts")}
CODE_RE = re.compile(r"^C\d{1,9}$")
MAX_CODES = 20
STEP_TIMEOUT = 90

JS_LCSC = r"""
const keep = ["Supplier Part","Manufacturer","Manufacturer Part","Supplier Footprint","JLCPCB Part Class",
              "Datasheet","LCSC Part Name","Value","Package"];
const skip = new Set(["Symbol","Footprint","3D Model","3D Model Transform","Name","Designator",
                      "Add into BOM","Convert to PCB","Supplier"]);
const out = {};
for (const code of __CLI__.args.codes) {
  try {
    const r = await eda.lib_Device.getByLcscIds(code);
    if (!r) { out[code] = null; continue; }
    const p = r.otherProperty || {};
    const params = {};
    for (const [k, v] of Object.entries(p)) if (!keep.includes(k) && !skip.has(k)) params[k] = v;
    const main = {};
    for (const k of keep) if (p[k] !== undefined) main[k] = p[k];
    out[code] = { name: r.name, model3D: r.model3DName || null, ...main, parameters: params };
  } catch (e) { out[code] = { error: String(e) }; }
}
return out;
"""

JS_SEARCH = r"""
// LIB_Device.search is fuzzy; right after a cold start it may throw DOCUMENT_NOT_READY.
let rows = null, lastErr = null;
for (let i = 0; i < 8 && rows === null; i++) {
  try { rows = await eda.lib_Device.search(__CLI__.args.wd, undefined, undefined, undefined, __CLI__.args.limit, 1); }
  catch (e) { lastErr = String(e); await new Promise(r => setTimeout(r, 1000)); }
}
if (rows === null) throw new Error("search failed: " + lastErr);
return { keyword: __CLI__.args.wd, returned: rows.length, devices: rows.slice(0, __CLI__.args.limit).map(d => {
  const p = d.otherProperty || {};
  const sp = p["Supplier Part"];
  return {
    name: d.name, description: (d.description || "").slice(0, 200),
    supplier_part: sp, manufacturer: p["Manufacturer"], manufacturer_part: p["Manufacturer Part"],
    package: p["Supplier Footprint"] || d.footprintName || null, jlcpcb_class: p["JLCPCB Part Class"],
    datasheet: p["Datasheet"],
    // LCSC community pseudo-numbers look like C99xxxxxxx: flag them.
    pseudo_code: typeof sp === "string" && /^C99\d{6,}$/.test(sp),
  };
}) };
"""


def fail(msg: str, **extra) -> None:
    print(json.dumps({"ok": False, "error": msg, **extra}, ensure_ascii=False))
    sys.exit(1)


# The EasyEDA CLI finds the running editor through a socket in $TMPDIR. Agent profiles set their own
# TMPDIR (cache/scratch), so without this the CLI missed the owner's EasyEDA (socket in /tmp) and
# started a second one on the same userData (2026-12-14). Always talk to the /tmp instance.
EDA_ENV = {**os.environ, "TMPDIR": "/tmp"}


def eda_bin() -> str:
    b = shutil.which("easyeda-pro")
    if not b:
        fail("找不到 easyeda-pro")
    return b


def run_cli(args: list[str], workdir: Path) -> dict:
    """Run an EasyEDA CLI command. Output goes to a file, not a pipe: when the CLI
    starts the server, the server inherits stdout and a pipe would never reach EOF."""
    with tempfile.NamedTemporaryFile("w+", dir=workdir, suffix=".out", delete=False) as fh:
        out_path = fh.name
    try:
        with open(out_path, "w") as fh:
            subprocess.run([eda_bin(), *args], stdout=fh, stderr=subprocess.DEVNULL,
                           timeout=STEP_TIMEOUT, start_new_session=True, env=EDA_ENV)
        text = Path(out_path).read_text(errors="replace")
    except subprocess.TimeoutExpired:
        fail(f"EasyEDA CLI 逾時：{args[0]}")
    finally:
        Path(out_path).unlink(missing_ok=True)
    for line in reversed(text.splitlines()):
        line = line.strip()
        if line.startswith("{"):
            try:
                return json.loads(line)
            except json.JSONDecodeError:
                continue
    fail(f"EasyEDA CLI 沒有回傳 JSON：{args[0]}")


def run_cli_quiet_connected(work: Path) -> bool:
    """True while an EasyEDA editor process is still alive (checked without starting one)."""
    # 4.1.123 starts the owner as "easyeda-pro --no-sandbox --owner ..." (2026-12-12)
    r = subprocess.run(["pgrep", "-f", "^" + str(Path(eda_bin()).resolve()) + " (.* )?--owner( |$)"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return r.returncode == 0


def query(js: str, payload: dict) -> tuple[dict, float]:
    work = ROOT / "logs"
    work.mkdir(exist_ok=True)
    start = time.time()
    try:  # 2026-12-15 (Redmine #155): a locked screen stops EasyEDA; keep it awake while agents use it
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import eda_awake
        err = eda_awake.hold()
    except Exception:
        err = None
    if err:
        fail(err)
    was_running = bool(run_cli(["doctor"], work).get("value", {}).get("connected"))
    sid = None
    code_file = None
    res: dict = {}
    # Cleanup must also run when the agent session is interrupted (SIGTERM / SIGHUP):
    # the EasyEDA server runs in its own session and would otherwise be left orphaned
    # (2026-12-07: PID 3470414 ran for 14 h after the owner stopped a hermes chat).
    with _signals_raise_exit():
        try:
            opened = run_cli(["open", "--headless", "true"], work)
            if not opened.get("ok"):
                fail("無法開啟 EasyEDA headless session", detail=opened.get("error"))
            sid = opened["value"]["sessionId"]
            code_file = Path(tempfile.mkstemp(dir=work, suffix=".js")[1])
            code_file.write_text(js, encoding="utf-8")
            res = run_cli(["invoke", "--session", sid, "--timeout", str(STEP_TIMEOUT * 1000 - 5000),
                           "--code-file", str(code_file), "--args", json.dumps(payload, ensure_ascii=False)],
                          work)
        finally:
            _ignore_signals()  # do not let a second signal interrupt the cleanup
            if code_file is not None:
                code_file.unlink(missing_ok=True)
            if sid is not None:
                _try(lambda: run_cli(["session", "close", "--session", sid, "--destroy", "true"], work))
            if not was_running:
                _try(lambda: run_cli(["stop"], work))
                for _ in range(20):  # "stop" only signals; wait until the editor process exits
                    if not run_cli_quiet_connected(work):
                        break
                    time.sleep(1)
    if not res.get("ok"):
        fail("EasyEDA 查詢失敗", detail=res.get("error"))
    return res.get("value"), round(time.time() - start, 1)


class _signals_raise_exit:
    """Turn SIGTERM / SIGHUP into SystemExit so `finally` blocks run (restores on exit)."""
    SIGS = (signal.SIGTERM, signal.SIGHUP)

    def __enter__(self):
        self.prev = {s: signal.getsignal(s) for s in self.SIGS}
        for s in self.SIGS:
            signal.signal(s, lambda signum, frame: sys.exit(128 + signum))
        return self

    def __exit__(self, *exc):
        for s, h in self.prev.items():
            signal.signal(s, h)
        return False


def _ignore_signals() -> None:
    for s in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
        signal.signal(s, signal.SIG_IGN)


def _try(fn) -> None:
    """Best-effort cleanup step: never let a cleanup failure hide the original error."""
    try:
        fn()
    except BaseException:
        pass


def save(target: str, kind: str, label: str, result: dict) -> str:
    m = re.fullmatch(r"([A-Za-z0-9][A-Za-z0-9_-]{0,63})/(research|manufacturing)", target)
    if not m:
        fail("--save 格式：<專案>/research 或 <專案>/manufacturing")
    project = PROJECTS_ROOT / m.group(1)
    if not project.is_dir():
        fail("找不到專案", project=m.group(1))
    out_dir = project.joinpath(*SAVE_DIRS[m.group(2)])
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%d_%H%M%S")
    safe = re.sub(r"[^A-Za-z0-9_-]+", "_", label)[:40].strip("_") or "query"
    out = out_dir / f"part_lookup_{kind}_{safe}_{ts}.md"
    if out.exists():
        fail("報告已存在，不覆蓋", output=str(out))
    lines = [f"# 料號查詢（{kind}）：{label}", "", f"- 查詢時間：{time.strftime('%Y-%m-%d %H:%M:%S')}",
             "- 來源：EasyEDA Pro 官方系統元件庫（本機 EasyEDA CLI）",
             "- **未含庫存與價格**（EasyEDA 元件庫不提供；JLCPCB 官方 API 尚未設定）", "",
             "```json", json.dumps(result, ensure_ascii=False, indent=2), "```", ""]
    out.write_text("\n".join(lines), encoding="utf-8")
    logs = project / "logs"
    logs.mkdir(exist_ok=True)
    with open(logs / "part_lookup.log", "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"time": time.strftime("%Y-%m-%d %H:%M:%S"), "kind": kind, "query": label,
                             "report": str(out)}, ensure_ascii=False) + "\n")
    return str(out)


def main() -> None:
    argv = sys.argv[1:]
    save_to = None
    if "--save" in argv:
        i = argv.index("--save")
        if i + 1 >= len(argv):
            fail("--save 後面要接 <專案>/research 或 <專案>/manufacturing")
        save_to = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if not argv:
        fail('用法：part_lookup.py lcsc <C編號>... | search "<關鍵字>" [1-10] | stock <C編號>...  [--save <專案>/<research|manufacturing>]')

    cmd, rest = argv[0], argv[1:]
    if cmd == "lcsc":
        codes = [c.strip().upper() for c in rest]
        if not codes or len(codes) > MAX_CODES or not all(CODE_RE.match(c) for c in codes):
            fail(f"請給 1–{MAX_CODES} 個 LCSC C 編號（例如 C2848306）", got=rest)
        value, secs = query(JS_LCSC, {"codes": codes})
        result = {"ok": True, "source": "easyeda-system-library", "stock_price": "not included",
                  "seconds": secs, "parts": value}
        label = ",".join(codes)
    elif cmd == "search":
        if not rest or len(rest) > 2:
            fail('用法：part_lookup.py search "<關鍵字>" [1-10]')
        wd = rest[0].strip()
        if not wd or len(wd) > 256:
            fail("關鍵字長度要在 1–256")
        try:
            limit = int(rest[1]) if len(rest) == 2 else 5
        except ValueError:
            fail("limit 要是 1–10 的整數")
        if not 1 <= limit <= 10:
            fail("limit 要是 1–10 的整數")
        value, secs = query(JS_SEARCH, {"wd": wd, "limit": limit})
        result = {"ok": True, "source": "easyeda-system-library", "stock_price": "not included",
                  "seconds": secs, **(value or {})}
        label = wd
    elif cmd == "stock":
        need = ["JLCPCB_APP_ID", "JLCPCB_API_KEY", "JLCPCB_API_SECRET"]
        missing = [k for k in need if not os.environ.get(k)]
        fail("JLCPCB 官方 Components API 尚未設定（第二步）：需要老闆申請憑證並填入 profile .env",
             missing=missing) if missing else fail("第二步尚未實作；憑證已存在，請通知 Kiro 完成整合")
    else:
        fail("未知指令", command=cmd)

    if save_to:
        result["report"] = save(save_to, cmd, label, result)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
