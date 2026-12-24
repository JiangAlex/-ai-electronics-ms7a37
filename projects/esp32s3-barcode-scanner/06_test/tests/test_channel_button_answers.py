"""The channel check button must answer the owner.

2026-12-22 (owner): "按下去會問六個 profile 各一句話（約 2.7 秒／個），
結果直接顯示在按鈕右邊 -> 沒有回應"

Three separate causes, all fixed:

  1. the result was written into the note span, but the panel is
     re-drawn every 10 s and that span is replaced - so the result
     went into a detached element and the owner never saw it. The
     state now lives in globals and the re-draw puts it back.
  2. the check shared RUNBUSY with every other action. A PM reply
     takes ~45 s; pressing the button while one was in flight hit
     "if(RUNBUSY) return;" and nothing happened, silently. The check
     has its own flag now.
  3. the six profiles were asked one after another - 1 min 25 s.
     They are asked in parallel now: about 12 s.
"""
import re
import sys
from pathlib import Path

ROOT = Path("/home/alex_chiang/ai-electronics-ms7a37")
GUI = (ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"
       / "web_gui_ms7a37.py").read_text(encoding="utf-8")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402


def test_the_result_is_kept_in_globals_not_in_the_span():
    """The result must survive the re-draw.

    2026-12-22 22:45: the button and the span moved OUT of #agents into
    static HTML, so the re-draw only updates the span's content. The
    state still lives in the two globals, and chkShow() writes it into
    the span.
    """
    assert "let CHKBUSY=false;" in GUI
    assert "let CHKNOTE=" in GUI
    assert "CHKNOTE=html;" in GUI, "chkShow() must store the note"
    assert "n.innerHTML=html;" in GUI, "chkShow() must write the note back"
    assert "b.textContent=CHKBUSY?" in GUI, \
        "the busy label must be updated as well"


def test_the_check_does_not_share_the_busy_flag():
    """A PM reply in flight must not swallow the button press."""
    body = GUI.split("async function channelCheck")[1].split("\n}")[0]
    code = "\n".join(ln for ln in body.splitlines()
                     if not ln.strip().startswith("//"))
    assert "RUNBUSY" not in code, \
        "the check must not use the shared RUNBUSY - it swallows the press"


def test_a_second_press_says_so_instead_of_doing_nothing():
    body = GUI.split("async function channelCheck")[1].split("\n}")[0]
    assert "if(CHKBUSY)" in body
    assert "檢查進行中" in body


def test_the_profiles_are_asked_in_parallel():
    """1 min 25 s is too long - the owner pressed again and gave up."""
    src = (ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"
           / "queue_core.py").read_text(encoding="utf-8")
    fn = src.split("def check_all_channels")[1].split("\ndef ")[0]
    assert "ThreadPoolExecutor" in fn
    assert "concurrent.futures" in src


def test_the_result_says_how_many_are_alive():
    assert "可收活" in GUI


def test_no_inline_handler():
    for m in re.finditer(r'["\']\s*(on(?:click|change|input|submit))\s*=',
                          GUI):
        raise AssertionError(f"inline handler at {m.start()}")
