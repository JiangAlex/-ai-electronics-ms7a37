"""Pull the FIRST version of the keep-out pour measurement out of git history.

QA-3 claims the earlier "16.06 mm2" was an artefact of misreading the fill
coordinate unit (10 mil instead of mil). This probe extracts the previous
version of pcb_drc_v0.1_20261225.json and prints the keep-out measurement
block plus the notes, so the two methods can be compared.
"""
import json
import subprocess

ROOT = "/home/alex_chiang/ai-electronics-ms7a37"
REPO = ROOT + "/.git"

REVS = ["38c424e", "2e0e009"]
PATH = "projects/barcode-scanner-ms7a37/03_pcb/drafts/pcb_drc_v0.1_20261225.json"

for rev in REVS:
    out = subprocess.run(
        ["git", "-C", ROOT, "show", f"{rev}:{PATH}"],
        capture_output=True, text=True)
    if out.returncode != 0:
        print(f"=== {rev}: not present ({out.stderr.strip()[:120]})")
        continue
    try:
        d = json.loads(out.stdout)
    except Exception as e:
        print(f"=== {rev}: not JSON ({e})")
        continue
    print(f"\n######## {rev} ########")
    block = None
    for key in d:
        if isinstance(d[key], dict) and "antenna_keepout_pour_check" in d[key]:
            block = d[key]["antenna_keepout_pour_check"]
            holder = key
    if block is None:
        # maybe top level
        if "antenna_keepout_pour_check" in d:
            block = d["antenna_keepout_pour_check"]
            holder = "(top level)"
        else:
            print("   no antenna_keepout_pour_check in this version")
            print("   top-level keys:", list(d)[:20])
            continue
    print(f"   holder: {holder}")
    print(json.dumps(block, ensure_ascii=False, indent=2)[:4000])
    print("\n--- notes mentioning 16.06 or units ---")
    for i, n in enumerate(d.get("notes", []), 1):
        if ("16.06" in n) or ("mil" in n and ("單位" in n or "unit" in n)) \
                or ("量測" in n and "覆銅" in n):
            print(f"   note {i}: {n[:900]}")
