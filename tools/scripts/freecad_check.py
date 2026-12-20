#!/usr/bin/env python3
"""FreeCAD batch checks for the mechanical-cad agent (phase 2, item 2).

Actions:
  info <file>                                   size, volume, validity of a STEP/STL
  interference <enclosure> <part> [x,y,z]       interference volume + min clearance;
                                                optional offset (mm) applied to <part>
  to-step <file.stl>                            convert an OpenSCAD STL to STEP (draft)

Guard rails:
  * Inputs: STEP/STL inside projects/<project>/04_mechanical/drafts/ or
    projects/<project>/03_pcb/drafts/ (PCB STEP is read only). Same project.
  * Outputs: only projects/<project>/04_mechanical/drafts/; never overwritten.
  * The interference result is written there as JSON next to the enclosure.
  * FreeCAD runs with a time limit; every run is appended to
    projects/<project>/logs/freecad.log.

Prints one JSON object. Exit code 0 only on success.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECTS_ROOT = HERE.parents[1] / "projects"
JOB_SCRIPT = HERE / "_freecad_job.py"
READ_DIRS = {("04_mechanical", "drafts"), ("03_pcb", "drafts")}
WRITE_DIR = ("04_mechanical", "drafts")
EXTS = {".step", ".stp", ".stl"}
MAX_INPUT_BYTES = 50 * 1024 * 1024
TIMEOUT_SEC = 300


def fail(msg: str, **extra) -> None:
    print(json.dumps({"ok": False, "error": msg, **extra}, ensure_ascii=False))
    sys.exit(1)


def check_input(arg: str, exts=EXTS) -> tuple[Path, Path]:
    p = Path(arg)
    if not p.is_absolute():
        fail("請使用絕對路徑", input=arg)
    p = p.resolve()
    if p.suffix.lower() not in exts:
        fail("不支援的檔案格式", input=str(p), allowed=sorted(exts))
    if not p.is_file():
        fail("檔案不存在", input=str(p))
    try:
        parts = p.relative_to(PROJECTS_ROOT).parts
    except ValueError:
        fail("檔案不在 projects/ 底下", input=str(p))
    if len(parts) != 4 or tuple(parts[1:3]) not in READ_DIRS or parts[0].startswith("."):
        fail("只能讀取 projects/<專案>/04_mechanical/drafts/ 或 03_pcb/drafts/ 內的檔案", input=str(p))
    if p.stat().st_size > MAX_INPUT_BYTES:
        fail("檔案過大", input=str(p))
    return p, PROJECTS_ROOT / parts[0]


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run_job(project: Path, job: dict) -> dict:
    fc = shutil.which("freecad.cmd") or shutil.which("freecadcmd")
    if not fc:
        fail("找不到 freecad.cmd")
    logs = project / "logs"
    logs.mkdir(exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S") + f"_{os.getpid()}"
    job_file = logs / f".freecad_job_{stamp}.json"
    res_file = logs / f".freecad_result_{stamp}.json"
    job["result"] = str(res_file)
    job_file.write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
    start = time.time()
    try:
        proc = subprocess.run([fc, str(JOB_SCRIPT)], env={**os.environ, "AIE_FC_JOB": str(job_file)},
                              capture_output=True, text=True, timeout=TIMEOUT_SEC)
        rc = proc.returncode
    except subprocess.TimeoutExpired:
        rc = "timeout"
    elapsed = round(time.time() - start, 2)
    result = json.loads(res_file.read_text(encoding="utf-8")) if res_file.exists() else {
        "ok": False, "error": f"FreeCAD 沒有產生結果（rc={rc}）"}
    job_file.unlink(missing_ok=True)
    res_file.unlink(missing_ok=True)
    result["seconds"] = elapsed
    record = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), **{k: v for k, v in job.items() if k != "result"},
              "ok": result.get("ok"), "seconds": elapsed, "error": result.get("error")}
    with open(logs / "freecad.log", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")
    return result


def parse_offset(s: str) -> list[float]:
    try:
        vals = [float(x) for x in s.split(",")]
    except ValueError:
        fail("offset 格式要是 x,y,z（mm）", offset=s)
    if len(vals) != 3:
        fail("offset 格式要是 x,y,z（mm）", offset=s)
    return vals


def main() -> None:
    a = sys.argv[1:]
    if not a or a[0] not in {"info", "interference", "to-step"}:
        fail("用法：freecad_check.py info <檔> | interference <外殼> <零件> [x,y,z] | to-step <檔.stl>")

    if a[0] == "info" and len(a) == 2:
        src, project = check_input(a[1])
        result = run_job(project, {"action": "info", "input": str(src)})

    elif a[0] == "interference" and len(a) in (3, 4):
        enc, p1 = check_input(a[1])
        part, p2 = check_input(a[2])
        if p1 != p2:
            fail("外殼與零件必須在同一個專案")
        if tuple(enc.relative_to(PROJECTS_ROOT).parts[1:3]) != WRITE_DIR:
            fail("外殼必須在 04_mechanical/drafts/")
        offset = parse_offset(a[3]) if len(a) == 4 else [0.0, 0.0, 0.0]
        tag = "" if offset == [0.0, 0.0, 0.0] else "_off" + "_".join(f"{v:g}" for v in offset)
        out = enc.with_name(f"{enc.stem}__{part.stem}{tag}_interference.json")
        if out.exists():
            fail("檢查結果已存在，不覆蓋；請另存新版本的外殼或零件再檢查", output=str(out))
        result = run_job(p1, {"action": "interference", "enclosure": str(enc), "part": str(part), "offset": offset})
        result["inputs_sha256"] = {"enclosure": sha256(enc), "part": sha256(part)}
        result["note"] = "草稿檢查：mesh 轉換有誤差；未含公差堆疊；不代表 G4 通過"
        if result.get("ok"):
            out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
            result["report"] = str(out)

    elif a[0] == "to-step" and len(a) == 2:
        src, project = check_input(a[1], {".stl"})
        if tuple(src.relative_to(PROJECTS_ROOT).parts[1:3]) != WRITE_DIR:
            fail("只能轉換 04_mechanical/drafts/ 內的 STL")
        out = src.with_suffix(".step")
        if out.exists():
            fail("STEP 已存在，不覆蓋", output=str(out))
        result = run_job(project, {"action": "to-step", "input": str(src), "output": str(out)})
        if result.get("ok") and out.exists():
            result.update({"output": str(out), "bytes": out.stat().st_size, "sha256": sha256(out),
                           "note": "由 mesh 轉換的草稿 STEP（面為三角形），不是正式機構版本"})
        else:
            out.unlink(missing_ok=True)
            result["ok"] = False
    else:
        fail("參數數量不對")

    print(json.dumps(result, ensure_ascii=False))
    sys.exit(0 if result.get("ok") else 1)


if __name__ == "__main__":
    main()
