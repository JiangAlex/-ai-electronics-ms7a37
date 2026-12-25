"""Find out why os.scandir finds the parity files but Path.exists() says no (2026-12-25)."""
import os
from pathlib import Path

D = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37/03_pcb/drafts")
for e in sorted(os.scandir(D), key=lambda x: x.name):
    if "parity" in e.name:
        print(f"name repr : {e.name!r}")
        print(f"  path.exists via os.path : {os.path.exists(e.path)}")
        p = Path(e.path)
        print(f"  Path.exists              : {p.exists()}")
        print(f"  is_file                  : {p.is_file()}")
        print(f"  size                     : {e.stat().st_size}")
        print(f"  name == 'pcb_parity_v0.1_20251224.json' : {e.name == 'pcb_parity_v0.1_20251224.json'}")
        print(f"  name codepoints tail     : {[hex(ord(c)) for c in e.name[-12:]]}")
        print()
