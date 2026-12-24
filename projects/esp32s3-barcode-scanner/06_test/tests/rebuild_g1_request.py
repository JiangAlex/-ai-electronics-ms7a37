"""Rebuild the G1 request so the fixed prompt is in the file.

2026-12-22: the request file on disk was the one written on 2026-12-21,
and start_gate used to reuse it as-is. The prompt has been fixed
(GATE_WORK_EXTRA: transcribe, don't research; and the two file names
now point at the two skeletons that exist).

This only writes the request file. It does NOT start anything - the
owner presses the button.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import queue_core as qc  # noqa: E402

PROJECT = "barcode-scanner-ms7a37"
GATE = "G1"


def test_rebuild_g1_request():
    q = qc.build_gate_request(PROJECT, GATE)
    qc.REQUESTS_DIR.mkdir(parents=True, exist_ok=True)
    path = qc.REQUESTS_DIR / f"{q['name']}.json"
    path.write_text(json.dumps(q, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nname:", q["name"])
    print("timeout:", q["stages"][0].get("timeout"))
    print("produces:")
    for p in q["stages"][0]["produces"]:
        print("  -", p)
    # the state file must be left alone: it says which phase the gate is
    # in, and the runner needs it to continue from "work".
    st = qc.STATE_DIR / f"{q['name']}.state.json"
    print("state exists:", st.exists())
    assert "轉寫" in q["stages"][0]["work_prompt"]
    # 2026-12-23 00:20: the state may be "failed" (the owner pressed and
    # the run failed) or "waiting_owner" (the runner stopped it after
    # MAX_RETURNS). Rebuilding the request must not change either - the
    # phase is what the runner continues from, and
    # reopen_gate_for_another_fix_round() is what resets it.
    if st.exists():
        status = json.loads(st.read_text(encoding="utf-8")).get("status")
        assert status in ("failed", "waiting_owner", "running"), \
            f"不該動到 state，但狀態是 {status}"
