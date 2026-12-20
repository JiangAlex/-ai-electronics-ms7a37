"""Create a genuine output file for the guard test #2.

The point of this file is to be real work, so that the FIRST guard (the
placeholder check) passes and the SECOND guard (the fake QA check) is the
one under test.
"""
from pathlib import Path

p = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/"
         "logs/verify/guardtest/real_produced.txt")
p.parent.mkdir(parents=True, exist_ok=True)
p.write_text(
    "防護測試用產出（真實內容，用來讓第一道防護通過）\n"
    "本檔刻意寫成有實質內容的樣子，讓 output_is_real() 判定為真，\n"
    "這樣第二道防護（假 QA 報告）才是被測試的那一個。\n",
    encoding="utf-8",
)
print(f"wrote {p} ({p.stat().st_size} bytes)")
print(p.read_text())
