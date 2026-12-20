#!/usr/bin/env python3
"""Kiro teacher tool (2026-12-11): run lessons in order with orgarch-rd (hermes chat), grade each
from the student's actual check.js tool result, clean up orphaned EasyEDA, stop on the first failure.

  run_classes.py 4 13      # lessons 4..13
Writes grades/lessonNN_prompt.txt, lessonNN_run1.log, lessonNN_grade.log, and grades/classes_summary.json.
"""
import json, re, sqlite3, subprocess, sys, time
from pathlib import Path

COURSE = Path(__file__).resolve().parents[1]
GRADES = COURSE / "grades"
STATE = Path.home() / ".hermes" / "profiles" / "orgarch-rd" / "state.db"
APP = "/opt/apps/easyeda-pro/"
PROMPT = """你是學生，Kiro 是你的老師。這是 EasyEDA 畫電路圖的練習課（老闆指示），不是產品專案，不走 G0–G6 關卡。第 1 課到第 {prev} 課已通過。

請依序做：
1. 用 read_file 讀完：
   /home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/lesson00_tools.md
   /home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/lesson{no:02d}.md
2. 完成第 {no} 課 {no}.3 的步驟。程式的 args 只給 {{"page": "63f479142d597cdd"}}，不要改、不要用 part_lookup。
3. 照第 0 課 0.6 回報。

規則（重要）：所有 EasyEDA 操作只用 EasyEDA MCP（easyeda_pro_call），呼叫時 path 要放在 arguments 裡；工具程式一律用 codeFile 執行；不要用 terminal 碰 EasyEDA；不要自己寫程式或查 doc.api；不要 git commit；不要修改其他專案；不要動前面幾課的區塊。同一個錯誤出現 2 次就停下來，回報錯誤代碼與原文。一定要關 session。"""


def editor_pids():
    mcp = set()
    out = subprocess.run(["ps", "-eo", "pid=,ppid=,args="], capture_output=True, text=True).stdout
    rows = [l.split(None, 2) for l in out.splitlines() if l.strip()]
    kids = {}
    for pid, ppid, *a in rows:
        kids.setdefault(ppid, []).append(pid)
    stack = [pid for pid, ppid, *a in rows if a and "easyeda-pro --mcp" in a[0]]
    while stack:
        p = stack.pop(); mcp.add(p); stack += kids.get(p, [])
    return [pid for pid, ppid, *a in rows if a and a[0].startswith(APP) and pid not in mcp]


def cleanup():
    """Stop EasyEDA left behind by the finished hermes chat (it has no sessions any more)."""
    time.sleep(5)
    pids = editor_pids()
    if not pids:
        return 0
    subprocess.run(["timeout", "30", "easyeda-pro", "stop"], stdin=subprocess.DEVNULL,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(8)
    for sig in ("-TERM", "-KILL"):
        pids = editor_pids()
        if pids:
            subprocess.run(["kill", sig, *pids], stderr=subprocess.DEVNULL)
            time.sleep(4)
    return len(pids)


def tool_results(sid):
    c = sqlite3.connect(f"file:{STATE}?mode=ro", uri=True)
    out = []
    for (ct,) in c.execute("select content from messages where session_id=? and role='tool' "
                           "and tool_name like '%easyeda%' order by id", (sid,)):
        m = re.search(r'(\{"result".*\})\s*</untrusted', ct or "", re.S)
        if not m:
            continue
        try:
            out.append(json.loads(json.loads(m.group(1))["result"]))
        except Exception:
            pass
    return out


def main(a, b):
    summary_f = GRADES / "classes_summary.json"
    summary = json.loads(summary_f.read_text()) if summary_f.exists() else {}
    for no in range(a, b + 1):
        prompt = PROMPT.format(no=no, prev=no - 1)
        (GRADES / f"lesson{no:02d}_prompt.txt").write_text(prompt, encoding="utf-8")
        for attempt in range(1, 4):
            log = GRADES / f"lesson{no:02d}_run{attempt}.log"
            t0 = time.time()
            with log.open("w") as fh:
                subprocess.run(["timeout", "1500", "hermes", "--profile", "orgarch-rd", "chat", "-Q", "-q", prompt],
                               stdout=fh, stderr=subprocess.STDOUT, cwd="/tmp")
            secs = round(time.time() - t0)
            killed = cleanup()
            text = log.read_text(errors="replace")
            m = re.search(r"session_id: (\S+)", text)
            res = tool_results(m.group(1)) if m else []
            drew = any(isinstance(r.get("data"), dict) and "placed" in r["data"] for r in res)
            done = any(isinstance(r.get("data"), dict) and "pinNets" in r["data"] for r in res)
            # retry only when the run broke off before anything was drawn (model glitch);
            # a partial drawing needs the teacher (a rerun would hit "already on the page")
            if done or drew:
                break
            print(f"lesson {no} attempt {attempt}: nothing drawn, retrying", flush=True)
        calls = len(res)
        fails = [r for r in res if not r.get("ok")]
        checks = [r["data"] for r in res if isinstance(r.get("data"), dict) and "pinNets" in r["data"]]
        closed = any(r.get("path") == "session.close" and r.get("ok") for r in res)
        entry = {"lesson": no, "attempts": attempt, "session": m.group(1) if m else None, "seconds": secs, "easyeda_calls": calls,
                 "failed_calls": len(fails), "closed": closed, "orphans_killed": killed}
        if checks:
            chk = GRADES / f"lesson{no:02d}_check.json"
            chk.write_text(json.dumps({"value": checks[-1]}, ensure_ascii=False), encoding="utf-8")
            g = subprocess.run(["python3", str(COURSE / "grade.py"), str(chk), "ALL"], capture_output=True, text=True)
            gd = json.loads(g.stdout)
            entry.update(pins_checked=gd["pins_checked"], refs=len(gd["refs"]), errors=gd["errors"][:10],
                         passed=gd["pass"], shorted=checks[-1].get("shorted"), erc_pass=checks[-1].get("ercPass"),
                         erc_rules=sorted({(e.get("rule") if isinstance(e, dict) else str(e)) for e in checks[-1].get("erc", [])}))
        else:
            entry.update(passed=False, errors=["沒有 check.js 結果"])
        entry["first_errors"] = [json.dumps(r.get("error"), ensure_ascii=False)[:300] for r in fails[:3]]
        (GRADES / f"lesson{no:02d}_grade.log").write_text(json.dumps(entry, ensure_ascii=False, indent=1), encoding="utf-8")
        summary[str(no)] = entry
        summary_f.write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps({k: entry.get(k) for k in ("lesson", "passed", "refs", "pins_checked", "shorted",
                                                    "easyeda_calls", "failed_calls", "closed", "seconds")}, ensure_ascii=False), flush=True)
        if not entry.get("passed"):
            print("STOP: lesson", no, "did not pass", entry.get("errors"), entry["first_errors"], flush=True)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1]), int(sys.argv[2])))
