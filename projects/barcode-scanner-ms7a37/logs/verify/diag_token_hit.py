from pathlib import Path

m = Path("/home/alex_chiang/ai-electronics-ms7a37/docs/memory.md").read_text(
    encoding="utf-8")
i = m.index("## 2026-12-26 barcode-scanner-ms7a37")
for ln in m[i:].splitlines():
    if "token" in ln.lower():
        print(">>", ln)
