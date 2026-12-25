"""Append the PM's 2026-12-25 17:0x ruling on the keep-out pour conflict."""
import json
import time
from pathlib import Path

P = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37"
         "/logs/owner_rulings.jsonl")

TEXT = (
    "PM 2026-12-25 17:0x 裁決（禁布區覆銅量測衝突，QA 第 3 輪 vs 老闆兩份指示）："
    "專案裡有兩個互相矛盾的量測——第 3 棒 16:38 重跑版說 0.00 mm²、"
    "第 4 棒獨立量測說 Inner2 = 16.06 mm²。"
    "PM 查證：QA 第 3 輪的前提「poured fill 座標單位是 10 mil 而非 mil」不成立"
    "（同一份 pcb_drc 檔內 pour 覆蓋 bbox [0.75,0.50,49.25,68.25] mm 與面積 "
    "2356.81／2543.69 mm² 只有 mil 才成立；禁布區 region 多邊形 630.2362 mil = 16.008 mm "
    "對上 D-255 標稱；QA 自稱的 3.937 倍與 10 mil／mil = 10 倍不自洽；"
    "扣孔洞環只能減少面積、不可能把 16.06 變成 0.00）；"
    "但 PM 不在文件上仲裁量測。裁決：第 3 棒做一次可判偽的新量測"
    "（logs/dispatch/redo_g3_step3_keepout_pour_recheck_20251225.md，附自我一致性判準 1–4），"
    "第 4 棒的禁布區覆銅數值以第 3 棒補測結果為準，不准寫死 16.06 也不准寫死 0.00。"
    "QA 第 3 輪第一條的修法本輪不採用；第二條（工作日誌宣稱已加註 D-039 但未落實）成立，"
    "由第 4 棒刪除未落實的宣稱。"
)

rec = {"at": time.time(), "date": "2026-12-25", "kind": "ruling", "text": TEXT}
with P.open("a", encoding="utf-8") as f:
    f.write(json.dumps(rec, ensure_ascii=False) + "\n")

last = json.loads(P.read_text(encoding="utf-8").splitlines()[-1])
assert last["text"] == TEXT, "the last line is not the record just written"
print("appended; date:", last["date"], "kind:", last["kind"], "len:", len(last["text"]))
