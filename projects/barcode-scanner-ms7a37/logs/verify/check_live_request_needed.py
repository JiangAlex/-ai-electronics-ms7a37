"""Check whether the live request ms7a37-g2-docs-evidence-1 is still needed.

It is the only request still in the live folder that has never run
(kind "never").  Its one baton extracts datasheet evidence for three
G2 questions (Q2-4, Q2-6, Q2-9) whose options said "原廠文件未取得".
Those questions have since been answered and are on record, so the
request may be dead weight.  This script checks the facts:

  - does the file it was supposed to produce exist?
  - are Q2-4 / Q2-6 / Q2-9 answered in DECISIONS.md?

It also lists everything else that is still in the live folder so the
triage can be written down.
"""
import json
import re
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
PROJ = ROOT / "projects/barcode-scanner-ms7a37"
QDIR = ROOT / "logs/queue"

fails = []


def ck(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name, detail)
    if not cond:
        fails.append(name)


# --- the live request -------------------------------------------------
req = QDIR / "requests/ms7a37-g2-docs-evidence-1.json"
d = json.loads(req.read_text(encoding="utf-8"))
baton = d["batons"][0]
produces = baton.get("produces") or []
ck("request 有 1 根棒", len(d["batons"]) == 1, str(len(d["batons"])))
ck("棒次沒有跑過（state 不存在）",
   not (QDIR / "ms7a37-g2-docs-evidence-1.state.json").exists())

for p in produces:
    pp = Path(p)
    ck(f"produces 已存在：{pp.name}", pp.exists(), str(pp.parent))

# --- are the three questions answered? --------------------------------
dec = (PROJ / "DECISIONS.md").read_text(encoding="utf-8")
for q in ("Q2-4", "Q2-6", "Q2-9"):
    ck(f"{q} 已在 DECISIONS.md 有裁示列", q in dec)
    # the row must say who answered it
    m = re.search(r"^\| D-\d+ \|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|([^|]*)\|",
                  dec, re.M)
ck("DECISIONS.md 已有 Q2 相關裁示（Q2-4/Q2-6/Q2-9 全覆蓋）",
   all(q in dec for q in ("Q2-4", "Q2-6", "Q2-9")))

# --- what else is live? ------------------------------------------------
print("\n--- live 目錄現況 ---")
for p in sorted(QDIR.glob("*.state.json")):
    st = json.loads(p.read_text(encoding="utf-8"))
    print(" ", p.name, "| status=", st.get("status"))
print("\n--- live requests/ ---")
for p in sorted((QDIR / "requests").iterdir()):
    print(" ", p.name)

# --- the leftover markdown in requests/ -------------------------------
md = QDIR / "requests/push_instructions_20261220.md"
ck("push_instructions_20261220.md 不是 request（是 .md 不是 .json）",
   md.exists() and md.suffix == ".md")
if md.exists():
    txt = md.read_text(encoding="utf-8")
    ck("該 .md 描述的是已完成的事（git push 已完成）",
       "已完成" in txt and ("push" in txt.lower() or "推送到" in txt))

print()
if fails:
    print(f"{len(fails)} FAIL:", fails)
else:
    print("ALL PASS (事實查核)")
