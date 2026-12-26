"""Check the real G4 state can be rescued by the reopen fix.

G4 is stopped: status waiting_owner, phase review, last review is the
PM's fail with 15 reasons (D-048 not reflected in the deliverable).

This does NOT start the queue -- the owner starts gates.  It only
checks that the reopen helper, applied to the REAL state file, produces
a state the runner can pick up:

  1. phase becomes "work" so the next run hands the deliverable back to
     ms7a37-ceo,
  2. attempt is back to 0 so the retry budget is fresh,
  3. the PM's reasons survive in the state (the work baton prompt is
     built from them: relay_queue.py:1168-1174),
  4. the request that will be built carries the round-6 instructions
     (D-048) so ceo is not told the hole position is still undecided,
  5. the deliverable on disk really is unchanged (so the fix does not
     pretend the work was done).

The state file is restored afterwards, byte for byte.
"""
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROJ = "barcode-scanner-ms7a37"
QUEUE = "gate-barcode-scanner-ms7a37-g4"
sys.path.insert(0, str(ROOT / "projects/esp32s3-barcode-scanner/06_test"))
import queue_core as qc  # noqa: E402

fails = []


def ck(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (("  " + extra) if extra else ""))
    if not cond:
        fails.append(name)


sf = qc.state_path(QUEUE)
ck("G4 state 檔存在", sf.exists(), str(sf))
backup = sf.read_bytes()
before = json.loads(backup.decode("utf-8"))

stage = before.get("stage") or {}
ck("G4 目前停在 waiting_owner", before.get("status") == "waiting_owner", str(before.get("status")))
ck("G4 phase 是 review", stage.get("phase") == "review", str(stage.get("phase")))
revs = stage.get("reviews") or []
pm_fail = [r for r in revs if r.get("result") == "fail" and r.get("by") != "QA"]
ck("有一筆 PM 的 fail 記錄", len(pm_fail) >= 1, f"{len(pm_fail)} 筆")

try:
    msg = qc.reopen_gate_for_another_fix_round(QUEUE)
    after = json.loads(sf.read_text(encoding="utf-8"))
    ck("重設後 phase 為 work", after["stage"]["phase"] == "work", after["stage"]["phase"])
    ck("重設後 attempt 為 0", after["stage"]["attempt"] == 0, str(after["stage"]["attempt"]))
    ck("重設後 status 為 failed", after["status"] == "failed", after["status"])
    reasons = after["stage"]["reviews"][-1].get("reasons") or []
    ck("PM 理由仍留在 state（work 棒靠它）", len(reasons) >= 10, f"{len(reasons)} 條")
    ck("理由內容含 D-048", any("D-048" in r for r in reasons))
    ck("重設訊息是給負責角色再修一輪", "退回" in msg, msg[:60])
finally:
    sf.write_bytes(backup)

restored = json.loads(sf.read_text(encoding="utf-8"))
ck("state 檔已還原成原樣",
   restored["stage"]["phase"] == before["stage"]["phase"]
   and restored["stage"]["attempt"] == before["stage"]["attempt"]
   and restored["status"] == before["status"])

print()
print("=== the request the owner will start must carry round 6 (D-048)")
req = qc.build_gate_request(PROJ, "G4")
st = req["stages"][0]
wp = st.get("work_prompt", "")
ck("request 的 work_prompt 提到 D-048", "D-048" in wp, f"{wp.count('D-048')} 處")
ck("request 帶老闆原話（握持段上緣）", "握持段上緣" in wp)
head = wp.split("交付物**不得再出現**")[0]
# The role's own instructions may only QUOTE the old wording as the thing
# to be changed ("把『位置未經老闆指定』改為…"); they must never tell the
# role to keep it.  The quote and the "改" can sit on different lines,
# so judge whole numbered items, not single lines.
items = re.split(r"\n[①②③④⑤⑥⑦⑧⑨⑩]", head)
bad = []
for it in items:
    if ("未經老闆指定" in it or "位置待老闆指定" in it) and "改" not in it:
        bad.append(it.strip()[:70])
ck("負責角色的指示裡，舊措辭只作為『要改掉的對象』出現",
   not bad, str(bad[:1]))
ck("負責角色的指示裡確實有引用舊措辭的改寫指示",
   any("未經老闆指定" in it and "改" in it for it in items))
ck("request 的 review_timeout = 3600", st.get("review_timeout") == 3600, str(st.get("review_timeout")))
ck("request 的 work timeout = 3600", st.get("timeout") == 3600, str(st.get("timeout")))

print()
print("=== the deliverable really is not updated yet (the fix must not fake it)")
d = ROOT / "projects/barcode-scanner-ms7a37/04_mechanical/drafts/mechanical_v0.1_20261226.md"
text = d.read_text(encoding="utf-8")
ck("交付物仍沒有 D-048（老闆還沒讓 ceo 改）", "D-048" not in text, f"{text.count('D-048')} 處")
ck("交付物仍寫『位置待老闆指定』", "位置待老闆指定" in text, f"{text.count('位置待老闆指定')} 處")

print()
if fails:
    print("FAILED:", len(fails))
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("ALL PASS")
