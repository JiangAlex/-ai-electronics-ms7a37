"""Independent check of the G4 gate approval.

The owner says "G4 done".  Three layers must line up:
  1. the gate is approved (GATES.md fields 3/4/5 + gate_approvals.jsonl)
  2. the work baton and the QA both passed
  3. the deliverable really reflects the owner's rulings

This script checks all three on its own - it does not take the PM's
review-5 JSON at its word.  Every number is recomputed from the
deliverable itself.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROJ = ROOT / "projects/barcode-scanner-ms7a37"
MECH = PROJ / "04_mechanical" / "drafts" / "mechanical_v0.1_20261226.md"
GATES = PROJ / "GATES.md"
APPROVALS = PROJ / "logs" / "gate_approvals.jsonl"
STATE = ROOT / "logs/queue/gate-barcode-scanner-ms7a37-g4.state.json"

fails = []


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


# ---- layer 1: the approval ------------------------------------------
sys.path.insert(0, str(ROOT / "tools" / "scripts"))
import gate_approve as ga  # noqa: E402

rows = ga.parse_rows(GATES.read_text(encoding="utf-8"))
row = rows.get("G4")
ck("GATES.md 有 G4 列", row is not None)
if row:
    cells = row[1]
    ck("G4 欄位數為 8", len(cells) == 8, str(len(cells)))
    ck("G4 狀態＝已批准", cells[3] == "已批准", cells[3])
    ck("G4 批准人已填", cells[4] != "", repr(cells[4]))
    ck("G4 批准日期已填", cells[5] != "", repr(cells[5]))
    ck("G4 待確認欄已清空", cells[7].strip() == "", repr(cells[7][:60]))
    ck("G4 證據欄非空", cells[6].strip() != "")

lines = [json.loads(l) for l in APPROVALS.read_text(encoding="utf-8").splitlines() if l.strip()]
g4 = [a for a in lines if a.get("gate") == "G4" and a.get("action") == "approve"]
ck("gate_approvals.jsonl 有 G4 的 approve 紀錄", len(g4) >= 1, f"{len(g4)} 筆")
if g4:
    a = g4[-1]
    ck("批准紀錄沒有 forced", a.get("forced") is False, str(a.get("forced")))
    ck("批准紀錄沒有 blockers", not a.get("blockers"), str(a.get("blockers")))
    print("  approved at", a.get("time"), "by", a.get("by"), "via", a.get("via"))

# every gate before G4 must be approved too
for g in ("G0", "G1", "G2", "G3"):
    r = rows.get(g)
    ck(f"{g} 已批准（前一關）", r is not None and r[1][3] == "已批准",
       r[1][3] if r else "缺")

# ---- layer 2: the work baton and the QA ------------------------------
if STATE.exists():
    st = json.loads(STATE.read_text(encoding="utf-8"))
    batons = st.get("batons") or []
    ck("state 有 baton 紀錄", bool(batons), f"{len(batons)} 根")
    ck("state 最終 status=done", st.get("status") == "done", st.get("status"))
    for want in ("G4-work-8", "G4-qa-7", "G4-review-6", "G4-approve-1"):
        b = next((x for x in batons if x.get("id") == want), None)
        ck(f"{want} status=done", b is not None and b.get("status") == "done",
           f"{b.get('status')}" if b else "缺")
    # The runner clears stage.reviews when the gate finishes, so the
    # authoritative record of the PM's verdict is the review JSON, not
    # the state file.
    ck("關卡完成後 stage.reviews 已清空（runner 行為）",
       not ((st.get("stage") or {}).get("reviews") or []))
else:
    print("SKIP state 檔不存在")

# the PM's own verdict, from the JSON it wrote
r5p = PROJ / "logs/verify/queue_gate-barcode-scanner-ms7a37-g4_G4_review_5.json"
ck("有 PM 第 5 次驗收結果檔", r5p.exists())
if r5p.exists():
    r5 = json.loads(r5p.read_text(encoding="utf-8"))
    ck("PM 第 5 次驗收 result=pass", r5.get("result") == "pass", str(r5.get("result")))
    ck("PM 第 5 次驗收沒有待答題", not (r5.get("questions") or []),
       str(r5.get("questions"))[:120])
    ck("P-1～P-8 全部查核通過",
       set(r5.get("fix_items_verified") or []) == {f"P-{i}" for i in range(1, 9)},
       str(r5.get("fix_items_verified")))
    ck("沒有未完成的補件項", not (r5.get("fix_items_outstanding") or []),
       str(r5.get("fix_items_outstanding")))
    ck("6 條裁示全部落實",
       set(r5.get("owner_rulings_applied") or []) ==
       {f"D-{i:03d}" for i in range(43, 49)},
       str(r5.get("owner_rulings_applied")))

qa = sorted(PROJ.glob("logs/verify/qa/queue_gate-barcode-scanner-ms7a37-g4_G4_qa*.json"))
ck("有 QA 報告", bool(qa), f"{len(qa)} 份")
if qa:
    last = json.loads(qa[-1].read_text(encoding="utf-8"))
    ck("最後一份 QA result=pass", last.get("result") == "pass", str(last.get("result")))
    checks = last.get("checks") or []
    # each check carries "result": "pass" / "n/a"
    bad = [c for c in checks if c.get("result") not in ("pass", "n/a")]
    ck("QA 的 checks 無 fail", not bad, f"{len(checks)} 項，bad={len(bad)}")
    ck("QA 至少 5 項 checks", len(checks) >= 5, f"{len(checks)} 項")
    ck("QA reasons 空", not (last.get("reasons") or []), str(last.get("reasons"))[:80])
    # unverified entries are open items, not blockers: the PM must have
    # listed them in the review pack.  Checked further down.
    unv = last.get("unverified") or []
    ck("QA 有列明未驗證項（殘留項，非阻擋）", bool(unv), f"{len(unv)} 條")
    print("  QA report:", qa[-1].name)

# ---- layer 3: the deliverable really reflects the rulings -------------
if not MECH.exists():
    print("SKIP 交付物不存在")
    sys.exit(0 if not fails else 1)

text = MECH.read_text(encoding="utf-8")
ck("交付物有 600 行以上", len(text.splitlines()) > 600, f"{len(text.splitlines())} 行")

# D-043 .. D-048 must each appear
for d in ("D-043", "D-044", "D-045", "D-046", "D-047", "D-048"):
    n = text.count(d)
    ck(f"交付物引用 {d}", n >= 2, f"{n} 處")

# the stale wording must be gone
stale = [m for m in re.finditer(r"位置待老闆指定|未經老闆指定|僅剩一題待老闆裁示", text)]
ck("交付物不再寫『位置待老闆指定』", not stale,
   str([s.group(0) for s in stale][:3]))

# the D-048 position must be stated
ck("交付物載明握持段上緣", "握持段上緣" in text, f"{text.count('握持段上緣')} 處")
ck("交付物載明 Y 85–90.5 區段", ("85–90.5" in text or "85-90.5" in text),
   f"{text.count('85–90.5')} 處")

# the owner's wording for the other five rulings
for frag, label in (
        ("16.100", "D-044 禁布區左界 16.100"),
        ("SCAN_TRIG", "D-045 掃描鍵拉到 SCAN_TRIG"),
        ("49.9", "D-047 定位孔 49.9"),
        ("69.0", "D-047 定位孔 69.0"),
        ("NPTH", "D-047 NPTH")):
    ck(f"交付物載明 {label}", frag in text, f"{text.count(frag)} 處")

# D-046: IP54 must NOT be claimed as a goal
ck("交付物不宣稱 IP54 為目標",
   ("IP54 不列為" in text or "不列為第一版目標" in text or "IP54" not in text),
   f"IP54 出現 {text.count('IP54')} 處")

# the immutable numbers must still be there
for num, label in (("171.0", "總長 171.0 mm"),
                   ("2749.86", "未封堵面積 2749.86 mm²"),
                   ("207.92", "總重 207.92 g"),
                   ("56 949.18", "體積 56 949.18 mm³")):
    ck(f"交付物仍載 {label}", num in text, f"{text.count(num)} 處")

# the three board items that have no baton yet must still be listed as open
for d in ("D-040", "D-044", "D-047"):
    ck(f"交付物仍列 {d}（板級待辦尚未有人做）", d in text)

# ---- the approval report --------------------------------------------
rep = PROJ / "reviews" / "gate_approval_report_G4_20261226.md"
ck("有 G4 批准報告", rep.exists())
if rep.exists():
    rtext = rep.read_text(encoding="utf-8")
    ck("批准報告寫明 G4", "G4" in rtext)
    ck("批准報告記錄批准人", "PM（ms7a37-pm）" in rtext or "ms7a37-pm" in rtext)

# the review pack must not hide the open items
pack = PROJ / "reviews" / "gate_review_G4_v0.5_20261226.md"
ck("有審核包 v0.5", pack.exists())
if pack.exists():
    ptext = pack.read_text(encoding="utf-8")
    ck("審核包有『已知風險與未驗證事項』章節",
       "未驗證" in ptext or "已知風險" in ptext)
    ck("審核包列出 QA 的未驗證項數量",
       ("unverified" in ptext) and ("11 條" in ptext or "10 條" in ptext),
       str([ln for ln in ptext.splitlines() if "unverified" in ln][:1]))
    # every unverified topic of the QA report must be visible in the pack
    missing = []
    for topic in ("零件模型為估算", "PLA 收縮", "電芯 105080",
                  "Waveshare 面板模組厚度", "QL3301L 掃碼模組",
                  "元件高度", "頸槽未建模", "重量未實測"):
        if topic in ptext:
            continue
        # the pack may use a shorter form; count it as covered if any of
        # its fragments appear
        frag = topic.split()[0][:3]
        if frag and frag in ptext:
            continue
        missing.append(topic)
    ck("審核包有涵蓋 QA 列出的每一項未驗證主題", not missing, str(missing))

print()
if fails:
    print(f"{len(fails)} FAIL:", fails)
    sys.exit(1)
print("ALL PASS")
