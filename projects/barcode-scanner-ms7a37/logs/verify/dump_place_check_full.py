"""Dump the real structure of pcb_place_check_v0.1_20261225.json (2026-12-25).

The owner's facts (main VIOLATIONS / keepout J3 / control run edge J3
0.30 mm / J3 x 8.28 / bbox right 16.00 / keep-out left 16.005) all come
from this file. Find where each number actually lives so the verifier can
check them without guessing key names.
"""
import json
from pathlib import Path

P = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/barcode-scanner-ms7a37"
         "/03_pcb/drafts/pcb_place_check_v0.1_20261225.json")
d = json.loads(P.read_text())


def walk(o, path="", depth=0):
    if depth > 3:
        return
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, (dict, list)):
                print(f"{'  '*depth}{path}/{k}  <{type(v).__name__} len={len(v)}>")
                walk(v, f"{path}/{k}", depth + 1)
            else:
                print(f"{'  '*depth}{path}/{k} = {v!r}")
    elif isinstance(o, list):
        for i, v in enumerate(o[:3]):
            if isinstance(v, (dict, list)):
                print(f"{'  '*depth}{path}[{i}] <{type(v).__name__}>")
                walk(v, f"{path}[{i}]", depth + 1)
            else:
                print(f"{'  '*depth}{path}[{i}] = {v!r}")
        if len(o) > 3:
            print(f"{'  '*depth}... {len(o)-3} more")


print("=== top level keys:", list(d.keys()))
walk(d)
