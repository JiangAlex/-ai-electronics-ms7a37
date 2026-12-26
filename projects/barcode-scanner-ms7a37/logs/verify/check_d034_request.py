"""Check the new D-034 request before the owner starts the queue.

Verifies the request is valid JSON, that the profile name is one the
queue accepts, that every declared needs-file really exists, and that
the produces path is inside the project (not the gitignored scratch
folders).  It also re-checks the two facts that justify the new id:
the old request is archived, and the fake cst328_ds.pdf is gone while
its real proof copy is still there.
"""
import json
from pathlib import Path

REPO = Path("/home/alex_chiang/ai-electronics-ms7a37")
NEW = REPO / "logs" / "queue" / "requests" / "ms7a37-d034-waveshare-pinout-1.json"
OLD_ID = "ms7a37-g2-docs-evidence-1"
PROJ = REPO / "projects" / "barcode-scanner-ms7a37"

fails = []


def ck(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + (f" {extra}" if extra else ""))
    if not cond:
        fails.append(name)


# --- the new request --------------------------------------------------
ck("new request exists", NEW.exists())
data = json.loads(NEW.read_text(encoding="utf-8"))
ck("name matches filename", data.get("name") == "ms7a37-d034-waveshare-pinout-1")
ck("project is barcode-scanner-ms7a37", data.get("project") == "barcode-scanner-ms7a37")
ck("no notify field", "notify" not in data)
ck("no fake field", "fake" not in data)
ck("has summary", bool(data.get("summary")))
ck("has next_note", bool(data.get("next_note")))

batons = data.get("batons") or []
ck("exactly one baton", len(batons) == 1, str(len(batons)))
b = batons[0]
ck("baton id", b.get("id") == "d034-pinout")
ck("profile is ms7a37-rd", b.get("profile") == "ms7a37-rd")
ck("prompt mentions the dispatch doc",
   "g4_d034_waveshare_pinout_20261226.md" in b.get("prompt", ""))
ck("prompt forbids deciding",
   "不得寫任何裁示結論" in b.get("prompt", ""))
ck("prompt names all three source docs",
   all(x in b.get("prompt", "") for x in (
       "datasheet_waveshare_esp32-s3-touch-lcd-2.8.txt",
       "datasheet_waveshare_esp32-s3-touch-lcd-2.8.pdf",
       "mechanical_drawing_waveshare_esp32-s3-touch-lcd-2.8_structure.pdf")))

for n in b.get("needs") or []:
    ck(f"needs exists: {Path(n).name}", Path(n).exists(), n)
for p in b.get("produces") or []:
    pp = Path(p)
    ck(f"produces parent exists: {pp.parent.name}", pp.parent.is_dir(), str(pp))
    ck("produces inside project", str(pp).startswith(str(PROJ)))

# --- the old request is archived, not deleted -------------------------
arch = REPO / "logs" / "queue" / "archive" / "obsolete" / OLD_ID
ck("old request archived", (arch / "request.json").exists(), str(arch))
ck("old request not live",
   not (REPO / "logs" / "queue" / "requests" / f"{OLD_ID}.json").exists())

man = json.loads((REPO / "logs" / "queue" / "archive" / "MANIFEST.json")
                 .read_text(encoding="utf-8"))
ids = {a.get("id") for a in man.get("archived") or []}
ck("old request in manifest", OLD_ID in ids)
ck("manifest has 35 entries", len(man.get("archived") or []) == 35,
   str(len(man.get("archived") or [])))

# --- the fake pdf is gone, its proof is not ---------------------------
ck("fake cst328_ds.pdf removed",
   not (PROJ / "01_research" / "drafts" / "cst328_ds.pdf").exists())
proof = PROJ / "logs" / "verify" / "cst328_addr_proof" / "Touch_CST328.h"
ck("CST328 proof copy present", proof.exists())
if proof.exists():
    ck("proof carries 0x1A",
       "CST328_ADDR 0x1A" in proof.read_text(encoding="utf-8", errors="replace"))

print()
print(f"{len(fails)} FAIL" if fails else "ALL PASS")
raise SystemExit(1 if fails else 0)
