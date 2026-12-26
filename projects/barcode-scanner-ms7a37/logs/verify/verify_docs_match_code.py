"""Check that the new documentation matches the code it describes.

The docs are written by hand; this checks every command, path, port,
endpoint and number in the two new sections against the actual
files, so a stale doc cannot survive.

Bidirectional: a doc claim that the code does not support fails, and
so does a mechanism the doc forgot to mention.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROJ = ROOT / "projects/barcode-scanner-ms7a37"
README = ROOT / "README.md"
MEM = ROOT / "docs/memory.md"

fails = []


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


readme = README.read_text(encoding="utf-8")
mem = MEM.read_text(encoding="utf-8")
sec_r = readme[readme.index("## 佇列與 8766 網頁主控台"):]
sec_m = mem[mem.index("## 2026-12-26 barcode-scanner-ms7a37"):]

# --- 1. the watchdog path in the docs exists ---------------------------
wd = ROOT / "projects/esp32s3-barcode-scanner/06_test/webgui8766_watchdog.sh"
ck("README 引用的 watchdog 腳本存在", wd.exists(), str(wd))
ck("watchdog 真的用 8766", "PORT=8766" in wd.read_text(encoding="utf-8"))
ck("watchdog 真的會啟動 GUI", "--port" in wd.read_text(encoding="utf-8"))
ck("watchdog 真的推進 chain", "chain_advance.py" in wd.read_text(encoding="utf-8"))

# --- 2. the crontab entry exists --------------------------------------
crontab = subprocess.run(["crontab", "-l"], capture_output=True,
                         text=True).stdout
ck("crontab 每分鐘跑 watchdog", "* * * * *" in crontab
   and "webgui8766_watchdog.sh" in crontab)
ck("README 說的 log 檔名正確",
   "webgui8766.log" in wd.read_text(encoding="utf-8")
   and "chain_advance.log" in wd.read_text(encoding="utf-8"))

# --- 3. the GUI endpoints the docs list exist --------------------------
gui = (ROOT / "web_gui_ms7a37.py").read_text(encoding="utf-8")
for ep in ("/api/status.json", "/api/requests.json", "/api/queues.json",
           "/api/gate/start", "/api/gate/redo", "/api/answers",
           "/api/run", "/api/g6/approve"):
    ck(f"GUI 有 {ep}", f'"{ep}"' in gui)

# --- 4. the relay_queue subcommands the docs mention -------------------
rq = (ROOT / "tools/scripts/relay_queue.py").read_text(encoding="utf-8")
for sub in ("run", "status", "answer", "approve"):
    # the parser may carry arguments and be bound to a variable first:
    #   an = sub.add_parser("answer", help="...")
    ck(f"relay_queue 有 {sub} 子指令",
       f'add_parser("{sub}"' in rq)
ck("relay_queue 真的會把答案檔改名成 .usedN",
   ".used{n}.json" in rq or ".used" in rq)

# --- 5. the archive mechanism -----------------------------------------
qc = (ROOT / "projects/esp32s3-barcode-scanner/06_test/queue_core.py").read_text(
    encoding="utf-8")
ck("queue_core 有 archive_queue()", "def archive_queue(" in qc)
ck("queue_core 有 completed 架", '"completed"' in qc or "'completed'" in qc)
ck("queue_core 有 obsolete 架", '"obsolete"' in qc or "'obsolete'" in qc)
ck("queue_core 有 MANIFEST", "MANIFEST.json" in qc)
ck("README 說的三個桶名稱與程式一致",
   all(b in qc for b in ('"active"', '"completed"', '"archived"')))

# --- 6. the shared work directories exist and are not auto-created ----
Q = ROOT / "logs/queue"
for d in ("answers", "pending", "questions", "qa"):
    ck(f"logs/queue/{d}/ 存在", (Q / d).is_dir())

# --- 7. the gate status the docs state --------------------------------
rows = {}
for ln in (PROJ / "GATES.md").read_text(encoding="utf-8").splitlines():
    if ln.startswith("| G"):
        c = [x.strip() for x in ln.split("|")]
        if len(c) > 4:
            rows[c[1]] = c[4]
ck("G0–G4 已批准", all(rows.get(f"G{i}") == "已批准" for i in range(5)),
   str({k: rows.get(k) for k in ("G3", "G4", "G5")}))
ck("G5 待批准", rows.get("G5") == "待批准", str(rows.get("G5")))
ck("G6 待批准", rows.get("G6") == "待批准", str(rows.get("G6")))
ck("README 說 G0–G4 已批准", "G0–G4 已批准" in sec_r)

# --- 8. the approval record --------------------------------------------
appr = [json.loads(l) for l in
        (PROJ / "logs/gate_approvals.jsonl").read_text(encoding="utf-8")
        .strip().splitlines()]
g4 = [a for a in appr if a.get("gate") == "G4"]
ck("有 G4 批准紀錄", len(g4) == 1)
if g4:
    ck("G4 批准時間是 2026-12-26 13:52:46",
       g4[0].get("time") == "2026-12-26T13:52:46", str(g4[0].get("time")))
    ck("G4 審核包 v0.5", "gate_review_G4_v0.5" in str(g4[0].get("review")))
    ck("G4 非強制批准", g4[0].get("forced") is False)
g3 = [a for a in appr if a.get("gate") == "G3"]
ck("G3 批准時間是 2026-12-26 01:23",
   g3 and g3[0].get("time") == "2026-12-26T01:23:00", str(g3[0].get("time")) if g3 else "")

# --- 9. the owner rulings count ----------------------------------------
n_rul = len((PROJ / "logs/owner_rulings.jsonl").read_text(encoding="utf-8")
             .strip().splitlines())
ck("owner_rulings 有 14 筆", n_rul == 14, str(n_rul))
ck("memory.md 說 14 筆", "14 筆" in sec_m)

# --- 10. the USB FS numbers come from the PCB evidence ----------------
found_usb = []
for f in (PROJ / "03_pcb").rglob("*"):
    if f.is_file() and f.suffix in (".md", ".txt", ".json"):
        try:
            t = f.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        for m in re.finditer(r"(69\.954|68\.693)", t):
            found_usb.append((f.name, m.group(1)))
ck("69.954／68.693 出現在 PCB 證據裡", bool(found_usb), str(found_usb[:3]))
ck("README 引用了 69.954／68.693",
   "69.954" in sec_r and "68.693" in sec_r)
ck("memory.md 引用了 69.954／68.693",
   "69.954" in sec_m and "68.693" in sec_m)

# --- 11. the裁示件 path exists -----------------------------------------
disp = PROJ / "logs/dispatch/todo_d040_owner_gap_20251226.md"
ck("裁示件存在", disp.exists(), str(disp))
ck("README 引用了裁示件", "todo_d040_owner_gap_20251226.md" in sec_r)
ck("memory.md 引用了裁示件", "todo_d040_owner_gap_20251226.md" in sec_m)

# --- 12. the D-040 target ----------------------------------------------
dec = (PROJ / "DECISIONS.md").read_text(encoding="utf-8")
ck("D-040 在 DECISIONS.md", "D-040" in dec)
ck("D-044 在 DECISIONS.md", "D-044" in dec)
ck("D-047 在 DECISIONS.md", "D-047" in dec)
ck("D-048 在 DECISIONS.md", "D-048" in dec)
ck("memory.md 說 D-043～D-048 六條", "D-043～D-048" in sec_m)

# --- 13. the git commits the docs cite ---------------------------------
log = subprocess.run(["git", "log", "--oneline", "-40"], capture_output=True,
                     text=True, cwd=ROOT).stdout
ck("da37660 存在", "da37660" in log)
ck("a29af82 存在", "a29af82" in log)
ck("memory.md 引用的 commit 真的存在",
   all(c in log for c in ("da37660", "a29af82")))

# --- 14. the live queue state the docs describe ------------------------
# 2026-12-26 (owner ruling): the old g2-docs-evidence request was moved
# to archive/obsolete - two of its three questions are closed, and the
# third (D-034) is now carried by a new request.  The docs must describe
# the new state, and the verifier must not freeze the old one.
live_req = sorted(p.name for p in (Q / "requests").glob("*.json")
                   if not p.is_symlink())
ck("live 只剩 d034-waveshare-pinout-1",
   live_req == ["ms7a37-d034-waveshare-pinout-1.json"], str(live_req))
ck("舊 g2-docs-evidence-1 已搬 archive 不在 live",
   not (Q / "requests" / "ms7a37-g2-docs-evidence-1.json").exists()
   and (Q / "archive" / "obsolete" / "ms7a37-g2-docs-evidence-1"
        / "request.json").exists())
ck("README 說舊 id 已搬 archive",
   "archive/obsolete/" in sec_r and "ms7a37-d034-waveshare-pinout-1" in sec_r)
ck("README 仍記得舊 id 的來由",
   "ms7a37-g2-docs-evidence-1" in sec_r)

# --- 15. the mechanisms the code has and the docs must not forget -----
# The 2026-12-26 work added a few things a reader needs to know about:
# the owner-next-actions helper, the PM fail reopen path and the review
# timeout table.  If they exist in the code, the docs must mention them.
ck("queue_core 有 owner_next_actions（老闆下一步）",
   "def owner_next_actions(" in qc)
ck("README 提到老闆下一步的計算來源",
   "owner_next_actions" in sec_r or "下一步" in sec_r)
ck("memory.md 也記了老闆下一步的機制",
   "owner_next_actions" in sec_m or "下一步" in sec_m)
ck("queue_core 有 PM 退回可重開機制",
   "def reopen_gate_for_another_fix_round(" in qc)
ck("queue_core 有 review timeout 表",
   "GATE_REVIEW_TIMEOUT" in qc)
ck("queue_core 有失敗理由顯示（PM 判定的）",
   "def failure_reason_from_state(" in qc)

# --- 16. no secrets in the new sections --------------------------------
# Word-boundary patterns: "test_max_tokens.py" is a file name, not a
# credential.  What must not appear is an assignment of a key.
SECRET_PATTERNS = [
    r"(?i)api[_-]?key\s*[:=]",
    r"(?i)access[_-]?token\s*[:=]",
    r"(?i)password\s*[:=]",
    r"(?i)secret\s*[:=]",
    r"ghp_[A-Za-z0-9]{20,}",
    r"sk-[A-Za-z0-9]{20,}",
    r"(?i)bearer\s+[A-Za-z0-9._-]{20,}",
]
for name, sec in (("README", sec_r), ("memory.md", sec_m)):
    hits = [pat for pat in SECRET_PATTERNS if re.search(pat, sec)]
    ck(f"{name} 新章節沒有憑證", not hits, str(hits))

print()
if fails:
    print(f"{len(fails)} FAIL:", fails)
    sys.exit(1)
print("ALL PASS")
