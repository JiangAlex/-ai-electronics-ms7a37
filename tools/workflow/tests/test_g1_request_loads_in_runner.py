"""Check the rebuilt G1 request against the real runner.

relay_queue.py is the authority on the request format and it must not be
modified, so its own loader is used to validate.
"""
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
# 2026-12-24: the finished G1 queue was moved into the archive
# (logs/queue/archive/completed/<id>/request.json) - the request file is
# kept, only its place changed. The live path is used when it is there.
LIVE = ROOT / "logs" / "queue" / "requests" / "gate-barcode-scanner-ms7a37-g1.json"
ARCHIVED = (ROOT / "logs" / "queue" / "archive" / "completed"
            / "gate-barcode-scanner-ms7a37-g1" / "request.json")
REQ = LIVE if LIVE.exists() else ARCHIVED


def _load_runner():
    spec = importlib.util.spec_from_file_location(
        "relay_queue", ROOT / "tools" / "scripts" / "relay_queue.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_runner_accepts_the_rebuilt_request():
    mod = _load_runner()
    q = mod.load_queue(REQ)
    assert q["name"] == "gate-barcode-scanner-ms7a37-g1"
    st = q["stages"][0]
    assert st["owner_profile"] == "ms7a37-rd"
    assert st.get("timeout") == 3600
    assert st["produces"] == [
        "projects/barcode-scanner-ms7a37/01_research/drafts/g1_part_selection_v0.1_20261221.md",
        "projects/barcode-scanner-ms7a37/02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md",
    ]
    w = st["work_prompt"]
    assert "轉寫" in w
    assert "07_G1-work-5.output.txt" in w
    print("\nload_queue: PASS")
    print("timeout:", st.get("timeout"))
    for p in st["produces"]:
        print("  produces:", p)
