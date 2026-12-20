"""Answer extraction and grading for the LLM eval."""
import re

NUM_RE = re.compile(r"[-+]?\d[\d,]*\.?\d*(?:[eE][-+]?\d+)?|[-+]?\.\d+")


def strip_think(text):
    """Remove inline <think>...</think> blocks (when reasoning is not split out)."""
    text = text or ""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    if "</think>" in text:  # opening tag consumed by the template
        text = text.split("</think>", 1)[1]
    return text.strip()


def last_boxed(text):
    """Return the content of the last \\boxed{...}, honoring nested braces."""
    i = text.rfind("\\boxed")
    if i < 0:
        return None
    j = text.find("{", i)
    if j < 0:
        return None
    depth = 0
    for k in range(j, len(text)):
        if text[k] == "{":
            depth += 1
        elif text[k] == "}":
            depth -= 1
            if depth == 0:
                return text[j + 1:k]
    return None


def answer_field(text):
    """Return the text after the last 'ANSWER:' marker, or None."""
    m = list(re.finditer(r"ANSWER\s*[:：]\s*(.+)", text, flags=re.I))
    if not m:
        return None
    return m[-1].group(1).strip().strip("`*").strip()


def to_number(s):
    if s is None:
        return None
    s = s.replace("\\,", "").replace("{,}", "").replace("−", "-")
    m = NUM_RE.findall(s)
    if not m:
        return None
    try:
        return float(m[0].replace(",", ""))
    except ValueError:
        return None


def extract_number(text):
    """ANSWER field first, then \\boxed, then the last number in the text."""
    text = strip_think(text)
    for cand in (answer_field(text), last_boxed(text)):
        v = to_number(cand)
        if v is not None:
            return v
    nums = NUM_RE.findall(text)
    if not nums:
        return None
    try:
        return float(nums[-1].replace(",", ""))
    except ValueError:
        return None


def extract_choice(text):
    text = strip_think(text)
    for cand in (answer_field(text), last_boxed(text)):
        if cand:
            m = re.search(r"\b([A-D])\b", cand.upper())
            if m:
                return m.group(1)
    m = re.findall(r"\b([A-D])\b", text)
    return m[-1] if m else None


def numeric_ok(pred, ref, tol):
    if pred is None:
        return False
    ref = float(ref)
    if ref == 0:
        return abs(pred) <= tol
    return abs(pred - ref) / abs(ref) <= tol


def norm_math(s):
    if s is None:
        return None
    s = s.strip().strip("$").strip()
    s = re.sub(r"\\text\{\s*([^}]*)\}", r"\1", s)
    s = re.sub(r"\\(?:mbox|mathrm)\{\s*([^}]*)\}", r"\1", s)
    for a, b in (("\\dfrac", "\\frac"), ("\\tfrac", "\\frac"), ("\\left", ""), ("\\right", ""),
                 ("^\\circ", ""), ("^{\\circ}", ""), ("\\degree", ""), ("\\%", ""), ("%", ""),
                 ("\\!", ""), ("\\,", ""), ("\\;", ""), ("\\ ", ""), ("dollars", "")):
        s = s.replace(a, b)
    s = s.replace(" ", "").rstrip(".")
    s = re.sub(r"\\frac(\d)(\d)", r"\\frac{\1}{\2}", s)
    s = re.sub(r"\\sqrt(\d+)", r"\\sqrt{\1}", s)
    if re.fullmatch(r"[a-zA-Z]=.+", s):
        s = s.split("=", 1)[1]
    return s


def _frac_value(s):
    m = re.fullmatch(r"(-?)\\frac\{(-?\d+)\}\{(-?\d+)\}", s)
    if m:
        v = int(m.group(2)) / int(m.group(3))
        return -v if m.group(1) else v
    try:
        return float(s.replace(",", ""))
    except ValueError:
        return None


def _as_set(s):
    """'1,-2' -> frozenset for unordered root/solution lists, else None."""
    if "," not in s or "(" in s or "[" in s or "\\{" in s:
        return None
    parts = [x for x in s.split(",") if x]
    return frozenset(parts) if len(parts) > 1 else None


def _leading_number(s):
    """'12^{th}grade' -> '12' when the rest is only an ordinal/unit word."""
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)(?:\^\{?(?:st|nd|rd|th)\}?|st|nd|rd|th)?[a-zA-Z]*", s)
    return m.group(1) if m else None


def math_ok(pred_text, ref):
    text = strip_think(pred_text)
    pred = last_boxed(text) or answer_field(text)
    p, r = norm_math(pred), norm_math(ref)
    if p is None:
        return False, None
    if p == r:
        return True, pred
    ps, rs = _as_set(p), _as_set(r)
    if ps is not None and rs is not None:
        return ps == rs, pred
    # base subscript: '2516' vs '2516_8' (the question already states the base)
    mb = re.fullmatch(r"(\w+)_\{?(\d+)\}?", r)
    if mb and re.sub(r"_\{?\d+\}?$", "", p) == mb.group(1):
        return True, pred
    if _frac_value(r) is not None and _leading_number(p) is not None:
        p = _leading_number(p)
    pv, rv = _frac_value(p), _frac_value(r)
    if pv is not None and rv is not None:
        return abs(pv - rv) <= 1e-6 * max(1.0, abs(rv)), pred
    return False, pred


def grade(item, content):
    """Return (correct, extracted) for one item."""
    t = item["type"]
    if t == "numeric":
        v = extract_number(content)
        return numeric_ok(v, item["answer"], item.get("tol", 0.05)), v
    if t == "choice":
        c = extract_choice(content)
        return c == str(item["answer"]).upper(), c
    if t == "gsm8k":
        v = extract_number(content)
        return numeric_ok(v, item["answer"], 1e-6), v
    if t == "math":
        return math_ok(content, item["answer"])
    raise ValueError(f"unknown type {t}")
