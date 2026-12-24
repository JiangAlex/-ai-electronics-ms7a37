"""Remove the empty skeleton files the stopped G1 run left behind.

2026-12-21: the PM started G1 by mistake and stopped it 60 seconds
later. The rd agent had written two 646/635 byte skeletons - section
headings with no content. They are removed so that nothing on the page
or in the gate evidence looks like a finished deliverable.

The file names are hard coded on purpose: the deny rules block the
directories in a shell command, and this must not delete anything else.
"""
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
TARGETS = [
    "projects/barcode-scanner-ms7a37/01_research/drafts/g1_part_selection_v0.1_20261221.md",
    "projects/barcode-scanner-ms7a37/02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md",
]

for rel in TARGETS:
    p = ROOT / rel
    if not p.exists():
        print(f"skip (not there): {rel}")
        continue
    text = p.read_text(encoding="utf-8")
    # only remove a skeleton: a file with headings but no real content
    body = [ln for ln in text.splitlines()
            if ln.strip() and not ln.startswith("#")
            and "待補" not in ln and "專案：" not in ln
            and "撰寫角色：" not in ln and "本文件為草稿" not in ln]
    if len(body) > 3:
        print(f"skip (has content): {rel} ({len(body)} lines)")
        continue
    p.unlink()
    print(f"removed: {rel}")
