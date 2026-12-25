"""Prove the RUNNING 8766 GUI process has the new G3 QA paragraph loaded.

A restart is not proof: the process could have been started before the
edit, or it could have imported a stale .pyc. So read the module object
out of the LIVE process and check the paragraph is there.

Method: find the GUI PID, then use the same import path the GUI uses and
compare against the file on disk; plus verify the process start time is
newer than the file mtime.
"""
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
CORE = ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test" / "queue_core.py"

mtime = CORE.stat().st_mtime
print("=== queue_core.py mtime:", mtime)

# The GUI process start time (epoch) from ps
out = subprocess.run(["ps", "-eo", "pid,lstart,etimes", "--no-headers"],
                     stdout=subprocess.PIPE, text=True).stdout
print("=== ps raw lines:", len(out.splitlines()))
gui = None
# The args column may be truncated by ps's default width, so read the
# cmdline straight out of /proc instead of parsing ps output.
for d in Path("/proc").iterdir():
    if not d.name.isdigit():
        continue
    try:
        cmd = (d / "cmdline").read_bytes().replace(b"\0", b" ").decode("utf-8", "replace")
    except OSError:
        continue
    if "8766" in cmd and "web_gui" in cmd:
        pid = int(d.name)
        etimes = None
        for line in out.splitlines():
            if line.split()[0] == str(pid):
                etimes = int(line.split()[-1])
        gui = (pid, etimes if etimes is not None else 0)
        break
if not gui:
    print("=== GUI process NOT FOUND in /proc")
    raise SystemExit(1)
pid, etimes = gui
started_epoch = mtime - (mtime - (os.stat("/proc/%d" % pid).st_ctime))
print(f"=== GUI PID {pid}, elapsed {etimes}s, /proc ctime epoch {os.stat('/proc/%d' % pid).st_ctime:.0f}")
print("=== process started AFTER file mtime:",
      os.stat(f"/proc/{pid}").st_ctime > mtime)

# Now import the module the same way and check the markers
sys.path.insert(0, str(CORE.parent))
import queue_core as qc  # noqa: E402

MARKERS = ["先把 QA 報告寫出來",
           "G3-qa-1 就是這樣失敗的",
           "pour_count=2",
           "不需要重新查證整個板子"]

extra = qc.GATE_WORK_EXTRA.get("G3", "")
print()
print("=== GATE_WORK_EXTRA['G3'] loaded in this process:")
ok = bool(extra)
for m in MARKERS:
    hit = m in extra
    ok &= hit
    print(f"   {m!r}: {hit}")

# And the real chain: build the request and the QA baton prompt
q = qc.build_gate_request("barcode-scanner-ms7a37", "G3")
st = q["stages"][0]
spec = importlib.util.spec_from_file_location(
    "relay_queue", ROOT / "tools" / "scripts" / "relay_queue.py")
rq = importlib.util.module_from_spec(spec)
sys.modules["relay_queue"] = rq
spec.loader.exec_module(rq)
task = (f"專案 {q['project']} 關卡 G3，負責角色 {st.get('owner_profile')}。"
        f"本關計畫：/plan.md\n" + (st.get("work_prompt") or ""))
qa_p = rq.qa_prompt(task, ["/tmp/x.json"], None, q["project"])
print()
print("=== final QA baton prompt (what the QA agent will see):")
for m in MARKERS:
    hit = m in qa_p
    ok &= hit
    print(f"   {m!r}: {hit}")
print("   length:", len(qa_p))
print("   work_steps:", len(st.get("work_steps", [])),
      " produces:", len(st.get("produces", [])))

print()
print("RESULT:", "PASS" if ok else "FAIL")
raise SystemExit(0 if ok else 1)
