"""Measure the copper-pour intrusion into ANT_KEEPOUT for real (2026-12-25).

QA round 2 reason 2 claims Inner2 (SYS_3V3) has ~16.06 mm2 of pour inside
ANT_KEEPOUT (X 29.88-33.88 / Y 48.13-54.88) while DRC reports 0 errors.
The report claims "禁布區內物件 0、覆銅頂點 0/339、禁布區覆銅侵入 0 頂點".

Independently measure:
  * read the keepout region polygon (in mil -> mm)
  * read both pours and their poured fill polygons
  * count fill vertices inside the keepout, per layer
  * compute the intersected area
Compare with what the report says.

Uses the EasyEDA MCP through the same helper the agents use.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
D = ROOT / "projects" / "barcode-scanner-ms7a37" / "03_pcb" / "drafts"

SESSION = "bca739a5-d0cc-44d1-9f58-f062f46ac297"
PCB = "780a73dc2883f659"

MIL = 0.0254


def find_tool():
    """Locate the easyeda MCP client helper used by the other agents."""
    for cand in (ROOT / "tools" / "easyeda" / "mcp_client.py",
                 ROOT / "tools" / "easyeda" / "client.py"):
        if cand.exists():
            return cand
    hits = sorted((ROOT / "tools").rglob("*easyeda*"))
    for h in hits:
        if h.suffix == ".py":
            return h
    return None


print("=== what the report claims")
rep = (D / "pcb_v0.1_20261224.md").read_text()
for pat in (r"禁布區內物件.*", r"禁布區覆銅侵入.*"):
    for m in re.finditer(pat, rep):
        print("  ", m.group(0)[:200])

print("\n=== keepout + pour evidence already in the repo")
drc = json.loads((D / "pcb_drc_v0.1_20261225.json").read_text())
for key in ("raw_stdout_copper_pour", "raw_stdout_geometry_measurements",
            "raw_stdout_status", "raw_stdout_drc_detail"):
    v = drc.get(key)
    print(f"\n--- {key}: {type(v).__name__}")
    if isinstance(v, dict):
        for k, val in v.items():
            s = json.dumps(val, ensure_ascii=False) if isinstance(val, (dict, list)) else repr(val)
            print(f"    {k} = {s[:300]}")

print("\n=== place_check keepout facts")
pc = json.loads((D / "pcb_place_check_v0.1_20261225.json").read_text())
rs = pc.get("raw_stdout") or {}
print("  result =", rs.get("result"))
for k in ("keepout", "edge", "overlap", "hole"):
    print(f"  {k} = {json.dumps(rs.get(k), ensure_ascii=False)[:300]}")
print("  counts =", json.dumps(rs.get("counts"), ensure_ascii=False))

print("\n=== tool helper")
print("  ", find_tool())
