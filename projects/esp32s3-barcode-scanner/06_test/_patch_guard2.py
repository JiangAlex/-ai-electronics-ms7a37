"""Close the two holes the guard regression test found.

1. output_is_real() only rejected the literal text "fake output" and the
   literal "FAKE_QA_PASS". The fake agent also writes the FAKE_QA_PASS
   *structure* as JSON - {"result": "pass", "checks": [{"item": "fake", ...}]} -
   and that was accepted as a real artefact. It is now rejected.

2. A file whose whole body is a trivial placeholder like "OK" is not real
   work either. It was accepted before. Now a file has to carry some
   substance: enough bytes, and not just one of the known filler words.

The function keeps its (ok, why) tuple interface, which is what the caller
in the baton-done path uses.
"""
import json
from pathlib import Path

RQ = Path("/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/relay_queue.py")
src = RQ.read_text(encoding="utf-8")

OLD = '''PLACEHOLDER_BODIES = (
    "fake output",
    "FAKE_QA_PASS",
)


def output_is_real(path):
    """True when the file exists and carries real content.

    The fake agent wrote the literal text "fake output" into every file it
    touched, and the fake QA wrote "FAKE_QA_PASS" into its review file.
    Existence alone was not enough to call a baton finished.
    """
    try:
        body = Path(path).read_text(encoding="utf-8", errors="replace").strip()
    except Exception:
        return False, "讀不到"
    if not body:
        return False, "內容是空的"
    if body in PLACEHOLDER_BODIES or body.lower() in ("fake output", "fake_qa_pass"):
        return False, f"只有佔位文字（{body[:40]}）"
    return True, ""
'''

NEW = '''PLACEHOLDER_BODIES = (
    "fake output",
    "FAKE_QA_PASS",
)

# filler that carries no work: a couple of words and nothing else
TRIVIAL_BODIES = {
    "ok", "okay", "done", "pass", "passed", "ok.", "done.", "pass.",
    "test", "hello", "n/a", "na", "none", "tbd", "todo", "x", "-",
}

MIN_REAL_BYTES = 16


def _looks_like_fake_qa_json(body: str) -> bool:
    """True for the FAKE_QA_PASS structure written as JSON."""
    try:
        rv = json.loads(body)
    except Exception:
        return False
    if not isinstance(rv, dict):
        return False
    checks = rv.get("checks")
    if not isinstance(checks, list) or not checks:
        return False
    items = [str(c.get("item", "")).strip().lower() for c in checks if isinstance(c, dict)]
    return bool(items) and all(i == "fake" for i in items)


def output_is_real(path):
    """True when the file exists and carries real content.

    The fake agent wrote the literal text "fake output" into every file it
    touched, and the fake QA wrote "FAKE_QA_PASS" into its review file.
    Existence alone was not enough to call a baton finished.

    Returns (ok, reason). ok is False for: unreadable, empty, a known
    placeholder, the FAKE_QA_PASS structure in JSON form, and a body that is
    only a trivial filler word.
    """
    try:
        raw = Path(path).read_text(encoding="utf-8", errors="replace")
    except Exception:
        return False, "讀不到"
    body = raw.strip()
    if not body:
        return False, "內容是空的"
    if body in PLACEHOLDER_BODIES or body.lower() in ("fake output", "fake_qa_pass"):
        return False, f"只有佔位文字（{body[:40]}）"
    if _looks_like_fake_qa_json(body):
        return False, "內容是假 QA 報告的結構（checks 全是 fake）"
    if body.lower() in TRIVIAL_BODIES:
        return False, f"只有無實質內容的佔位字（{body[:40]}）"
    if len(body) < MIN_REAL_BYTES:
        return False, f"內容太短（{len(body)} 字元），不像是真的產出"
    return True, ""
'''

assert src.count(OLD) == 1, f"anchor count={src.count(OLD)}"
src = src.replace(OLD, NEW)
print("ok: output_is_real hardened")

compile(src, str(RQ), "exec")
print("SYNTAX OK")
RQ.write_text(src, encoding="utf-8")
print("written", len(src))
