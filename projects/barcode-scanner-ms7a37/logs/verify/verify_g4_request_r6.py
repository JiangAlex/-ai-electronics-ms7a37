"""Check the fresh G4 request carries round 6 (D-048) and not round 5.

The queue rebuilds the request from queue_core whenever the owner
presses "start".  If the request still carries the round-5 prompt
(the five rulings D-043..D-047 and the old P-1..P-10 list), the
mechanical agent would be told the scan-key hole position is still
undecided -- which the owner has already decided (D-048).  ceo would
then either re-ask a settled question or edit the wrong lines.

This checks the built request, not the source text:
  1. the request's work_prompt names D-048,
  2. it quotes the owner's own wording for Q-G4-6,
  3. it points at the round-6 instruction file,
  4. it does NOT still tell the role the hole position is undecided,
  5. it still keeps D-043..D-047 (must not roll them back),
  6. it lists the new P-1..P-8 and the immutable numbers,
  7. the review baton gets 3600 s and the work baton 3600 s,
  8. produces still points at the folder ceo may write.
"""
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects/esp32s3-barcode-scanner/06_test"))
import queue_core as qc  # noqa: E402

fails = []


def ck(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (("  " + extra) if extra else ""))
    if not cond:
        fails.append(name)


st = qc.build_gate_request("barcode-scanner-ms7a37", "G4")["stages"][0]
wp = st.get("work_prompt", "")

ck("work_prompt 提到 D-048", "D-048" in wp, f"{wp.count('D-048')} 處")
ck("work_prompt 帶老闆原話（握持段上緣 Y 85–90.5）",
   "握持段上緣" in wp and "85" in wp and "90.5" in wp)
ck("work_prompt 指向第 6 輪指示檔",
   "g4_d048_apply_instruction_20251226.md" in wp)
ck("work_prompt 不再指向第 5 輪指示檔",
   "g4_d043_d047_apply_instruction_20251226.md" not in wp)
ck("work_prompt 不再說「掃描鍵孔位置老闆尚未指定」",
   "掃描鍵孔位置老闆尚未指定" not in wp)
# The QA baton gets a "these phrases must be gone" list, so the phrase
# itself appears in the prompt -- but only inside a "must not appear"
# instruction.  Look for the stale wording used as an instruction.
# The QA baton gets a "these phrases must be gone" list, so the phrase
# itself appears in the prompt -- but only inside that "must not appear"
# instruction.  Check: the phrase appears in the QA list, and nowhere
# else (i.e. not in the role's own instructions).
marker = "交付物**不得再出現**"
head, _, tail = wp.partition(marker)
qa_para = tail.split("；")[0] if tail else ""
ck("『位置待老闆指定』出現在 QA 的禁語清單裡",
   "位置待老闆指定" in qa_para, qa_para[:80])
ck("『位置待老闆指定』不出現在負責角色的指示裡",
   "位置待老闆指定" not in head, "")
ck("work_prompt 仍保留 D-043～D-047（不得回退）",
   all(d in wp for d in ("D-043", "D-044", "D-045", "D-046", "D-047")))
ck("work_prompt 仍寫明『不得自行開孔』", "不得自行開孔" in wp)
ck("work_prompt 列出 P-1～P-8 的新補件",
   "P-8" in wp and "§6.1 開孔表待補列" in wp)
ck("work_prompt 保留不可動數值（171.0／2749.86／207.92）",
   all(v in wp for v in ("171.0", "2749.86", "207.92")))
ck("work_prompt 仍聲明不做 D-040（pcb 角色工作）",
   "不做 D-040" in wp or "D-040 的內層重分配" in wp)
ck("review_timeout = 3600", st.get("review_timeout") == 3600, str(st.get("review_timeout")))
ck("work baton timeout = 3600", st.get("timeout") == 3600, str(st.get("timeout")))
produces = st.get("produces") or []
ck("produces 指向 ceo 可寫的 drafts/ 資料夾",
   any("04_mechanical" in p and "drafts" in p for p in produces), str(produces))
ck("produces 仍為同檔修訂（單一 .md）",
   len([p for p in produces if p.endswith(".md")]) == 1, str(produces))

print()
if fails:
    print("FAILED:", len(fails))
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("ALL PASS")
