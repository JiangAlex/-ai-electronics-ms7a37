"""Add the missing "product standard" questions to the G0 question file.

2026-12-21: the owner pointed out that G0 never asked about the
product's build standards - component packages (0603 vs 0805),
appearance, housing material, colour, eco requirements and so on.

The G0 work_prompt only listed "功能、規格、尺寸、電源、環境、成本",
so the spec that came out had no chapter for any of it. This script
appends the missing questions to the question file the queue reads.

It never removes or edits an existing question: the 13 questions the
owner may already have answered stay exactly as they are.

Usage: python3 add_g0_standard_questions.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
QF = ROOT / "logs" / "queue" / "questions" / "gate-barcode-scanner-ms7a37-g0__G0.json"

# The questions G0 should have asked and did not. Each one is a choice
# the owner has to make - PM must not decide any of them.
NEW = [
    {
        "id": "Qn14",
        "text": "電阻／電容等被動元件的封裝尺寸基準？（規格書缺此章節。權威站各處混用 0603／0402／0805：0603 多數去耦、0805 給 22 µF 電源電容、0402 給 R3 470 kΩ；本專案無全案統一裁示）",
        "type": "choice",
        "options": [
            "(a) 全案 0603（電源電容允許 0805）",
            "(b) 全案 0402／0603（最小化，放不下才例外）",
            "(c) 全案 0805（易手焊、體積較大）",
            "(d) 依權威站現況逐項繼承，不另立基準",
        ],
        "suggest": "(d)",
    },
    {
        "id": "Qn15",
        "text": "IC／連接器／機構件有無封裝尺寸限制？（如 SOT-23、SOT-23-6、SOIC-8、WSON-8、MX1.25 電池座、TF-110 卡座）",
        "type": "choice",
        "options": [
            "(a) 不設限制（依功能需要）",
            "(b) 限制為手焊友善封裝（SOP／SOT）",
            "(c) 依權威站現況繼承",
        ],
        "suggest": "(c)",
    },
    {
        "id": "Qn16",
        "text": "外觀參考的具體要求？（老闆口述：以寶鋒 UV-5R 為參考、無外接天線）外觀是照抄其造型，還是僅取其風格（分體／配色／按鍵布局）？",
        "type": "choice",
        "options": [
            "(a) 僅取風格與配色",
            "(b) 造型與按鍵布局比照 UV-5R",
            "(c) 其他（請指定）",
        ],
        "suggest": "(a)",
    },
    {
        "id": "Qn17",
        "text": "外殼材質與製程？（權威站 D-018 定案 PLA／FDM，ABS/ASA 僅列量產備選）本專案維持 3D 列印，還是改為量產注塑？",
        "type": "choice",
        "options": [
            "(a) 維持 PLA／FDM 3D 列印",
            "(b) 改為注塑 ABS／ABS+PC",
            "(c) 先做 3D 列印樣機，量產方式後議",
        ],
        "suggest": "(a)",
    },
    {
        "id": "Qn18",
        "text": "外殼與色件配色？（外殼本體色、面板邊框色、按键色、絲印字色）",
        "type": "choice",
        "options": [
            "(a) 全黑（工程機最省事）",
            "(b) 依 UV-5R 風格配色（請指定色號或照片）",
            "(c) 其他（請指定）",
        ],
        "suggest": "(a)",
    },
    {
        "id": "Qn19",
        "text": "環保與法規標章需求？（RoHS／REACH／無鹵 Halogen-free、回收標章、產地標示）",
        "type": "choice",
        "options": [
            "(a) RoHS＋REACH（歐規銷售必備）",
            "(b) RoHS only",
            "(c) 內銷自用，不做環保標章",
        ],
        "suggest": "(a)",
    },
    {
        "id": "Qn20",
        "text": "PCB 製程基準？（層數、銅厚、阻抗控制、板材、表面處理、是否需要盲埋孔）",
        "type": "choice",
        "options": [
            "(a) 依權威站現況繼承",
            "(b) 雙層板、1 oz、無阻抗控制",
            "(c) 其他（請指定）",
        ],
        "suggest": "(a)",
    },
    {
        "id": "Qn21",
        "text": "標示與包裝？（絲印：品名／型號／製造商／序號／安規標記；包裝：單顆泡殼／防靜電袋／整箱）",
        "type": "choice",
        "options": [
            "(a) 沿用權威站現況",
            "(b) 內銷自用，簡單防靜電袋即可",
            "(c) 其他（請指定）",
        ],
        "suggest": "(a)",
    },
    {
        "id": "Qn22",
        "text": "試作與量產策略？（先做幾台工程樣機？樣機階段容許手焊／改板？正式量產前是否需要先送可靠性試件？）",
        "type": "choice",
        "options": [
            "(a) 先 3～5 台工程樣機驗證，再談量產",
            "(b) 直接小批量試產",
            "(c) 只做 1 台展示機",
        ],
        "suggest": "(a)",
    },
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if not QF.exists():
        print(f"FAIL: the question file is gone: {QF}")
        return 1

    data = json.loads(QF.read_text(encoding="utf-8"))
    existing = {q.get("id") for q in data.get("questions", [])}
    todo = [q for q in NEW if q["id"] not in existing]
    if not todo:
        print("the standard questions are already there, nothing to do")
        return 0

    print(f"existing questions: {len(data.get('questions', []))}")
    print(f"to add: {len(todo)} -> {', '.join(q['id'] for q in todo)}")
    for q in todo:
        print(f"  {q['id']}: {q['text'][:70]}...")

    if args.dry_run:
        print()
        print("DRY RUN - the file was not changed")
        return 0

    data.setdefault("questions", []).extend(todo)
    QF.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # the count in the text must match the questions that are really there
    check = json.loads(QF.read_text(encoding="utf-8"))
    n = len(check["questions"])
    ids = [q["id"] for q in check["questions"]]
    assert len(ids) == len(set(ids)), "duplicate question ids"
    print()
    print(f"RESULT: the file now holds {n} questions: {', '.join(ids)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
