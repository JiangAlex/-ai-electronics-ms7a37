"""Append the owner's 2026-12-25 16:3x supplement (reason A) to owner_rulings.jsonl."""
import json
import time
from pathlib import Path

P = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37"
         "/logs/owner_rulings.jsonl")

TEXT = (
    "老闆 2026-12-25 16:3x 補充（理由 A）："
    "事實表數值取自 pcb_place_check_v0.1_20261225.json —— 主 run VIOLATIONS、"
    "keepout 違規 1 筆（J3）；不加 --exempt 時 edge 違規也是 1 筆（J3 左邊距 0.30 mm）；"
    "J3 讀回 x 8.28、bbox 右緣 16.00 mm；對禁布區名義超出 0.002 mm、實際淨空約 3 µm；"
    "--exempt 只豁免 edge，不豁免 keepout。"
    "必改處 A1～A8：QA 點名 §3.3 與 §10.1，另有 §3.1 第 114 行與 §8 D-007 第 353 行"
    "也引用錯誤的 0.17 mm；§7 新增 U-21（place_check）、U-22（禁布區覆銅），§11 加交棒說明。"
    "禁止：不移動 J3、不重跑 place_check 換掉違規結果。"
    "驗收：報告不得再出現 x=8.15／15.88／0.17 mm／place_check 的 result ok。"
)

rec = {"at": time.time(), "date": "2026-12-25", "kind": "ruling", "text": TEXT}
with P.open("a", encoding="utf-8") as f:
    f.write(json.dumps(rec, ensure_ascii=False) + "\n")

# read back and confirm
last = json.loads(P.read_text(encoding="utf-8").splitlines()[-1])
assert last["text"] == TEXT, "the last line is not the record just written"
print("appended; last record date:", last["date"], "kind:", last["kind"])
print("text length:", len(last["text"]))
