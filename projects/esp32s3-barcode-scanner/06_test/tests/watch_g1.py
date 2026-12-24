"""Watch the two G1 deliverables while the agent writes them.

2026-12-22: the owner pressed "啟動 G1" and this watches whether the
two skeleton files actually grow.
"""
import pathlib
import time

ROOT = pathlib.Path("/home/alex_chiang/ai-electronics-ms7a37")
FILES = [
    ROOT / "projects/barcode-scanner-ms7a37/01_research/drafts/g1_part_selection_v0.1_20261221.md",
    ROOT / "projects/barcode-scanner-ms7a37/02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md",
]
LOG = ROOT / "logs/queue/gate-barcode-scanner-ms7a37-g1/08_G1-work-6.log"


def test_watch():
    for f in FILES:
        st = f.stat()
        print(f"{f.name}: {st.st_size} bytes, mtime {time.strftime('%H:%M:%S', time.localtime(st.st_mtime))}")
    if LOG.exists():
        lines = LOG.read_text(encoding="utf-8", errors="replace").splitlines()
        print("--- log tail ---")
        for ln in lines[-14:]:
            print(ln)
