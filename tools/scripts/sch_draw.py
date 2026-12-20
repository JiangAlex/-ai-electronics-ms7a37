#!/usr/bin/env python3
"""Draw one schematic block in EasyEDA as a readable schematic (Kiro 2026-12-11).

The agent decides WHERE every part goes and WHAT every pin connects to, and writes that into a
layout spec (JSON). This script does the rest on the agent's open EasyEDA session:
  1. place the parts (tools/easyeda/place.js) and read the real pin positions;
  2. route the wires on a grid (sch_route.py: no accidental joins, crossings allowed);
  3. draw wires, power / ground symbols, net labels, no-connect marks (tools/easyeda/wire.js)
     and check that every net landed on exactly its own pins;
  4. render a PNG of the block next to the spec, for visual review.

  python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_draw.py --session <sessionId> --netlist <design_netlist.json> <spec.json>
      (projects/*: --netlist or a "netlist" field in the spec is required; every pin of the spec's parts
       must match it, otherwise nothing is drawn and the mismatches are listed)
  python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/sch_draw.py --session <sessionId> --page <pageUuid> --pins C2667024 C11147 ...
      → for each LCSC code: pin numbers, names and offsets from the part's x, y at rot 0 / 90 / 180 / 270
        and which way each pin leaves the body (placed far away on the page, then deleted again).
        Use it BEFORE writing a spec, instead of placing test parts yourself.

spec.json (must be under projects/<p>/02_schematic/drafts/ or training/):
  { "page": "<pageUuid>",
    "parts":  [ {"ref": "U4", "code": "C427602", "x": 600, "y": 3100, "rot": 0}, ... ],
    "nets":   { "U4-1": "VCC", "C8-2": "VCC", "U4-2": "GND", ... },   every connected pin
    "nc":     [ "U4-4" ],                                            pins left open
    "power":  [ "VCC", "3V3" ], "ground": [ "GND" ],
    "external": [ "SPICLK", ... ] }                                  nets that leave this block
Writes <spec>.result.json and <spec>.png; prints a JSON summary. Exit 0 = drawn and checked.
Guard rails: the JavaScript sent to EasyEDA is fixed (tools/easyeda/*.js); only the spec data is
passed. No export, no file access, no network from inside EasyEDA.
"""
from __future__ import annotations

import argparse
import os
import base64
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
JS = ROOT / "tools" / "easyeda"
sys.path.insert(0, str(HERE))
from sch_route import route  # noqa: E402
import eda_awake  # noqa: E402  (2026-12-15: screen lock stops EasyEDA)

TIMEOUT = 200
REF_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,15}$")
CODE_RE = re.compile(r"^C\d{1,9}$")
PIN_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,15}-[A-Za-z0-9/_]{1,12}$")
NET_RE = re.compile(r"^[A-Za-z0-9_+\-./#]{1,40}$")
SID_RE = re.compile(r"^[0-9a-f-]{8,64}$")


def out(obj, code=0):
    print(json.dumps(obj, ensure_ascii=False))
    sys.exit(code)


def fail(msg, **extra):
    out({"ok": False, "error": msg, **extra}, 1)


# The EasyEDA CLI finds the running editor through a socket in $TMPDIR. Agent profiles set their own
# TMPDIR (cache/scratch), so without this the CLI missed the owner's EasyEDA (socket in /tmp) and
# started a second one on the same userData (2026-12-14). Always talk to the /tmp instance.
EDA_ENV = {**os.environ, "TMPDIR": "/tmp"}


def cli(args):
    b = shutil.which("easyeda-pro")
    if not b:
        fail("找不到 easyeda-pro")
    with tempfile.NamedTemporaryFile("w+", suffix=".out", delete=False) as fh:
        path = fh.name
    try:
        with open(path, "w") as fh:   # a file, not a pipe: a server started by the CLI inherits stdout
            subprocess.run([b, *args], stdout=fh, stderr=subprocess.DEVNULL, timeout=TIMEOUT,
                           start_new_session=True, stdin=subprocess.DEVNULL, env=EDA_ENV)
        text = Path(path).read_text(errors="replace")
    except subprocess.TimeoutExpired:
        fail(f"EasyEDA 逾時：{args[0]}")
    finally:
        Path(path).unlink(missing_ok=True)
    for line in reversed(text.splitlines()):
        if line.strip().startswith("{"):
            try:
                return json.loads(line)
            except json.JSONDecodeError:
                pass
    fail(f"EasyEDA 沒有回傳 JSON：{args[0]}")


PING_JS = "return {ping: 1};"


def preflight(sid):
    """2026-12-15 (Redmine #155): fail in seconds, not after a 180 s timeout, when EasyEDA cannot work."""
    err = eda_awake.hold()
    if err:
        fail(err)
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as fh:
        fh.write(PING_JS)
        ping = fh.name
    try:
        b = shutil.which("easyeda-pro")
        with tempfile.NamedTemporaryFile("w+", suffix=".out", delete=False) as fo:
            out = fo.name
        try:
            with open(out, "w") as fo:
                subprocess.run([b, "invoke", "--session", sid, "--timeout", "15000", "--code-file", ping, "--args", "{}"],
                               stdout=fo, stderr=subprocess.DEVNULL, timeout=40, start_new_session=True,
                               stdin=subprocess.DEVNULL, env=EDA_ENV)
            text = Path(out).read_text(errors="replace")
        except subprocess.TimeoutExpired:
            text = ""
        finally:
            Path(out).unlink(missing_ok=True)
    finally:
        Path(ping).unlink(missing_ok=True)
    j = None
    for line in reversed(text.splitlines()):
        if line.startswith("{"):
            try:
                j = json.loads(line)
                break
            except ValueError:
                continue
    if not j or not j.get("ok"):
        code = ((j or {}).get("error") or {}).get("code", "沒有回應")
        fail(f"EasyEDA 在 15 秒內沒有回應（{code}），先停下回報老闆：可能螢幕已鎖定、視窗被最小化或 session 已失效；"
             "不要重試、不要重開 EasyEDA。", detail=(j or {}).get("error"))


def invoke(sid, js, args):
    a = json.dumps(args, ensure_ascii=False)
    if len(a) > 120_000:
        fail("這個區塊太大，請拆成較小的區塊（args 超過 120 KB）")
    r = cli(["invoke", "--session", sid, "--timeout", str((TIMEOUT - 20) * 1000), "--code-file", str(JS / js), "--args", a])
    if not r.get("ok"):
        fail(f"{js} 失敗", detail=r.get("error"))
    return r["value"]


def in_allowed(p: Path) -> bool:
    allowed = [ROOT / "training"] + [d / "02_schematic" / "drafts" for d in (ROOT / "projects").glob("*") if d.is_dir()]
    return any(str(p).startswith(str(a.resolve()) + "/") for a in allowed)


def load_netlist(path: Path):
    """Design netlist: {"pins": {"U4-1": "VCC", ...}, "nc": [...]} or {"nets": {"VCC": ["U4-1", ...]}, "nc": [...]}."""
    p = path.resolve()
    if not in_allowed(p):
        fail("設計網表必須放在 projects/<專案>/02_schematic/drafts/（或 training/）底下")
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        fail(f"設計網表不是合法的 JSON：{e}")
    pins = dict(d.get("pins") or {})
    for net, members in (d.get("nets") or {}).items():
        for k in members:
            if k in pins and pins[k] != net:
                fail(f"設計網表自相矛盾：{k} 同時在 {pins[k]} 與 {net}")
            pins[k] = net
    if not pins:
        fail("設計網表是空的（要有 pins 或 nets）")
    for k, v in pins.items():
        if not PIN_RE.match(k) or not isinstance(v, str) or not NET_RE.match(v):
            fail(f"設計網表的項目不合法：{k!r}: {v!r}")
    return p, pins, set(d.get("nc") or [])


def compare_to_netlist(spec, design_pins, design_nc):
    """Every pin of every part in this spec must match the design netlist, before anything is drawn."""
    refs = {q["ref"] for q in spec["parts"]}
    want = {k: v for k, v in design_pins.items() if k.rsplit("-", 1)[0] in refs}
    want_nc = {k for k in design_nc if k.rsplit("-", 1)[0] in refs}
    got, got_nc = spec["nets"], set(spec.get("nc", []))
    bad = []
    for k, v in sorted(got.items()):
        if k in want and want[k] != v: bad.append(f"{k}：spec 寫 {v}，設計網表是 {want[k]}")
        elif k not in want and k in want_nc: bad.append(f"{k}：spec 接到 {v}，設計網表是不接（nc）")
        elif k not in want: bad.append(f"{k}：設計網表沒有這支腳")
    for k, v in sorted(want.items()):
        if k not in got: bad.append(f"{k}：設計網表接 {v}，spec 漏了" + ("（spec 放成 nc）" if k in got_nc else ""))
    for k in sorted(want_nc - got_nc):
        if k not in got: bad.append(f"{k}：設計網表是 nc，spec 沒有放進 nc")
    # two-pin parts whose nets are swapped: the usual cause is fixing the direction by swapping
    hints = []
    for q in spec["parts"]:
        r = q["ref"]
        a, b = f"{r}-1", f"{r}-2"
        if a in want and b in want and got.get(a) == want[b] and got.get(b) == want[a] and want[a] != want[b]:
            hints.append(f"{r} 的 1、2 腳網路對調了：要改方向請改 rot（用 --pins 查各角度哪支腳朝上），不要對調網路")
    return bad, hints


def check_spec(spec_path: Path):
    p = spec_path.resolve()
    allowed = [ROOT / "training"] + [d / "02_schematic" / "drafts" for d in (ROOT / "projects").glob("*") if d.is_dir()]
    if not any(str(p).startswith(str(a.resolve()) + "/") for a in allowed):
        fail("spec 必須放在 projects/<專案>/02_schematic/drafts/（或 training/）底下")
    try:
        s = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        fail(f"spec 不是合法的 JSON：{e}")
    if not isinstance(s.get("page"), str) or not re.match(r"^[0-9a-f]{8,40}$", s["page"]):
        fail("spec.page 要是原理圖頁的 pageUuid")
    parts = s.get("parts")
    if not isinstance(parts, list) or not 1 <= len(parts) <= 60:
        fail("spec.parts 要有 1–60 個元件（大區塊請拆開）")
    refs = set()
    for q in parts:
        if not REF_RE.match(str(q.get("ref", ""))) or q["ref"] in refs: fail(f"位號不合法或重複：{q.get('ref')}")
        if not CODE_RE.match(str(q.get("code", ""))): fail(f"{q['ref']} 的料號要是 LCSC C 編號：{q.get('code')}")
        for k in ("x", "y"):
            if not isinstance(q.get(k), (int, float)) or q[k] % 5: fail(f"{q['ref']}.{k} 要是 5 的倍數的數字（不要用字串）")
        if q.get("rot", 0) not in (0, 90, 180, 270): fail(f"{q['ref']}.rot 只能是 0 / 90 / 180 / 270")
        q.setdefault("rot", 0)
        refs.add(q["ref"])
    nets = s.get("nets") or {}
    if not isinstance(nets, dict) or not nets: fail("spec.nets 不能是空的")
    for k, v in nets.items():
        if not PIN_RE.match(k) or k.rsplit("-", 1)[0] not in refs: fail(f"nets 的鍵要是本區塊的「位號-腳號」：{k}")
        if not isinstance(v, str) or not NET_RE.match(v): fail(f"{k} 的網路名稱不合法：{v!r}")
    for k in s.get("nc", []):
        if k.rsplit("-", 1)[0] not in refs or k in nets: fail(f"nc 的 {k} 不是本區塊的空腳")
    for key in ("power", "ground", "external"):
        s.setdefault(key, [])
        if not all(isinstance(v, str) and NET_RE.match(v) for v in s[key]): fail(f"spec.{key} 要是網路名稱清單")
    return p, s


def pins_mode(sid, page, codes):
    """Pin geometry of parts, measured by placing them far from the drawing and deleting them."""
    from sch_route import pin_dirs
    if not re.match(r"^[0-9a-f]{8,40}$", page or ""):
        fail("--pins 需要 --page <pageUuid>")
    codes = list(dict.fromkeys(codes))
    if not codes or len(codes) > 8 or not all(CODE_RE.match(c) for c in codes):
        fail("--pins 後面給 1–8 個 LCSC C 編號（2026-12-15 起一次最多 8 個）")
    X0, Y0 = 50000, 50000            # far outside any drawing
    parts = []
    for i, c in enumerate(codes):
        for j, rot in enumerate((0, 90, 180, 270)):
            parts.append({"ref": f"ZZP{i}R{rot}", "code": c, "x": X0 + j * 600, "y": Y0 - i * 600, "rot": rot})
    try:  # the placement itself is inside the try: a part missing from the library used to leave ZZP* probe parts on the page (2026-12-15)
        placed = invoke(sid, "place.js", {"page": page, "parts": parts})
        result = {}
        for i, c in enumerate(codes):
            per = {}
            for j, rot in enumerate((0, 90, 180, 270)):
                ref = f"ZZP{i}R{rot}"
                ax, ay = X0 + j * 600, Y0 - i * 600
                pts = {q["num"]: (q["x"], q["y"]) for q in placed["pins"][ref]}
                dirs = pin_dirs(pts, ax, ay)
                dirs.update({q["num"]: q["side"] for q in placed["pins"][ref] if q.get("side")})
                names = {q["num"]: q["name"] for q in placed["pins"][ref]}
                per[str(rot)] = [{"pin": n, "name": names[n], "dx": round(x - ax), "dy": round(y - ay), "leaves": dirs[n]}
                                 for n, (x, y) in pts.items()]
            result[c] = per
    finally:
        invoke(sid, "clear_region.js", {"page": page, "x1": X0 - 400, "y1": Y0 - len(codes) * 600, "x2": X0 + 4 * 600, "y2": Y0 + 400})
    out({"ok": True, "note": "dx / dy = pin offset from the part's x, y (SCH units, y up); leaves = side the pin exits; "
                             "two-pin parts: pick the rot whose power / signal pin leaves 'up' and ground pin 'down'",
         "parts": result})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", required=True)
    ap.add_argument("--page")
    ap.add_argument("--pins", nargs="+")
    ap.add_argument("--netlist", help="design netlist JSON (required for projects/*)")
    ap.add_argument("spec", nargs="?")
    a = ap.parse_args()
    if not SID_RE.match(a.session):
        fail("--session 要是 EasyEDA open 回傳的 sessionId")
    preflight(a.session)
    if a.pins:
        pins_mode(a.session, a.page, a.pins)
    if not a.spec:
        fail("要給 spec 檔，或用 --page <pageUuid> --pins <C編號...> 查腳位")
    spec_path, spec = check_spec(Path(a.spec))
    # 2026-12-12: the spec must agree with the design netlist before anything is drawn
    # (12-11: rd swapped C31 / C32 nets to get "power up" and sch_draw only checked the spec itself)
    netlist_info = None
    if a.netlist:
        nl = Path(a.netlist).resolve()                       # command line: relative to the working dir
    elif spec.get("netlist"):
        q = Path(spec["netlist"]); nl = q if q.is_absolute() else spec_path.parent / q   # in the spec: relative to it
    else:
        nl = None
    if nl:
        nl_path, d_pins, d_nc = load_netlist(nl)
        bad, hints = compare_to_netlist(spec, d_pins, d_nc)
        if bad:
            fail("spec 和設計網表不一致，沒有畫任何東西：先改 spec（或確認設計網表）", mismatches=bad, hints=hints,
                 netlist=str(nl_path))
        netlist_info = str(nl_path)
    elif str(spec_path).startswith(str((ROOT / "projects").resolve()) + "/"):
        fail("projects/ 底下的 spec 必須對照設計網表：加 --netlist <設計網表.json>，或在 spec 寫 \"netlist\": \"<路徑>\"")
    placed = invoke(a.session, "place.js", {"page": spec["page"], "parts": spec["parts"]})
    pins = placed["pins"]
    missing = [k for k in list(spec["nets"]) + spec["nc"]
               if not any(q["num"] == k.rsplit("-", 1)[1] for q in pins.get(k.rsplit("-", 1)[0], []))]
    if missing:
        fail("這些腳號在 EasyEDA 的符號上找不到（元件已放上，請用 clear_region 清掉這個區塊再修正 spec）",
             missing=missing, pins={r: [f"{q['num']}:{q['name']}" for q in v] for r, v in pins.items()})
    unlisted = [f"{r}-{q['num']}" for r, v in pins.items() for q in v
                if f"{r}-{q['num']}" not in spec["nets"] and f"{r}-{q['num']}" not in spec["nc"]]
    try:
        plan = route(spec, pins, {k: tuple(v) for k, v in placed["anchors"].items()})
    except RuntimeError as e:
        fail(f"繞線失敗：{e}（元件已放上，請 clear_region 後把元件拉開再試）")
    res = invoke(a.session, "wire.js", {"page": spec["page"], "refs": sorted(pins), "wires": plan["wires"],
                                        "flags": plan["flags"], "labels": plan["labels"], "nc": plan["nc"],
                                        "groups": plan["groups"]})
    x0, x1, y0, y1 = plan["box"]
    region = [x0 + 90, y0 + 90, x1 - 90, y1 - 90]
    png = spec_path.with_suffix(".png")
    try:
        snap = invoke(a.session, "snap.js", {"page": spec["page"], "region": region})
        png.write_bytes(base64.b64decode(snap["b64"]))
    except SystemExit:
        png = None
    summary = {"ok": not res["problems"], "netlist": netlist_info, "persist": res.get("persist"), "consistent": res.get("consistent"), "parts": sorted(pins), "nets": len(plan["groups"]),
               "wires": len(plan["wires"]), "power_symbols": sum(f["kind"] == "Power" for f in plan["flags"]),
               "ground_symbols": sum(f["kind"] == "Ground" for f in plan["flags"]), "labels": len(plan["labels"]),
               "label_fallback": plan["fallback"], "problems": res["problems"],
               "pins_not_in_spec": unlisted, "region": region, "png": str(png) if png else None,
               # 2026-12-15 (Redmine #155): for the agent's self-check - what was placed, and where every
               # polarised pin (A/K, +/-, B/C/E, G/D/S) is connected
               "bom": placed.get("bom", []),
               "polarity": [{"ref": r, "pins": {q["name"]: spec["nets"].get(f"{r}-{q['num']}", "NC") for q in v}}
                            for r, v in sorted(pins.items())
                            if any(re.fullmatch(r"(A|K|\+|-|B|C|E|G|D|S|VCC|VDD|GND|VSS)", str(q["name"]).strip(), re.I) for q in v)
                            and len(v) <= 4]}
    spec_path.with_suffix(".result.json").write_text(json.dumps(summary | {"netlist": res["netlist"]}, ensure_ascii=False, indent=1), encoding="utf-8")
    log = ROOT / "logs" / "sch_draw.log"
    with log.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"time": dt.datetime.now().isoformat(timespec="seconds"), "spec": str(spec_path),
                             "ok": summary["ok"], "parts": len(pins), "fallback": [f["net"] for f in plan["fallback"]],
                             "problems": res["problems"][:5]}, ensure_ascii=False) + "\n")
    out(summary, 0 if summary["ok"] else 2)


if __name__ == "__main__":
    main()
