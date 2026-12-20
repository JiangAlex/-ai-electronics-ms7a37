import urllib.request
from pathlib import Path

url = ("https://raw.githubusercontent.com/google-gemini/demolab/main/"
       + "skills/gemini-frontend-design/SKILL.md")
out = Path("/home/alex_chiang/ai-electronics-ms7a37/shared/metadata/work/gemini_frontend_design_SKILL.md")
out.parent.mkdir(parents=True, exist_ok=True)
try:
    data = urllib.request.urlopen(url, timeout=30).read().decode("utf-8", "replace")
    out.write_text(data, encoding="utf-8")
    print(f"OK {len(data)} bytes -> {out}")
    print("---- first 120 lines ----")
    for i, ln in enumerate(data.splitlines()[:120], 1):
        print(f"{i:4}| {ln}")
except Exception as e:
    print("ERR", e)
