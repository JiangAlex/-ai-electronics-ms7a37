import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from grading import (extract_choice, extract_number, grade, last_boxed, math_ok,  # noqa: E402
                     numeric_ok, strip_think)


def test_answer_field_wins_over_other_numbers():
    assert extract_number("功率 = 1.7 V × 20 mA\nANSWER: 34") == 34.0


def test_answer_field_with_unit_and_markdown():
    assert extract_number("...\n**ANSWER: 0.417 V**") == 0.417


def test_fallback_last_number():
    assert extract_number("so the total is 1,250 dollars") == 1250.0


def test_think_block_ignored():
    assert extract_number("<think>maybe 99</think>ANSWER: 10") == 10.0
    assert strip_think("abc</think> final") == "final"


def test_numeric_tolerance():
    assert numeric_ok(199.1, 199, 0.05)
    assert numeric_ok(208.9, 199, 0.05)
    assert not numeric_ok(209.0, 199, 0.05)
    assert not numeric_ok(None, 1, 0.05)


def test_choice():
    assert extract_choice("理由...\nANSWER: B") == "B"
    assert extract_choice("I pick option C.\nANSWER: (c)") == "C"
    assert extract_choice("The answer is \\boxed{D}") == "D"


def test_boxed_nested():
    assert last_boxed(r"x \boxed{\frac{1}{2}} y") == r"\frac{1}{2}"
    assert last_boxed("none") is None


def test_math_normalization():
    assert math_ok(r"\boxed{\dfrac{1}{2}}", r"\frac12")[0]
    assert math_ok(r"\boxed{0.5}", r"\frac{1}{2}")[0]
    assert math_ok(r"\boxed{7 \pi}", r"7\pi")[0]
    assert math_ok(r"\boxed{x = -5}", "-5")[0]
    assert math_ok(r"\boxed{90^\circ}", "90")[0]
    assert not math_ok(r"\boxed{6+5i}", "6 - 5i")[0]
    assert not math_ok("no box here", "5")[0]
    # ordinal / trailing words, unordered solution lists
    assert math_ok(r"\boxed{12^{\text{th}} \text{ grade}}", "12")[0]
    assert math_ok(r"\boxed{12^{\text{th}}}", "12")[0]
    assert math_ok(r"\boxed{1, \ -2}", "-2,1")[0]
    assert not math_ok(r"\boxed{1, 2}", "-2,1")[0]
    assert not math_ok(r"\boxed{2216_8}", "2516_8")[0]
    assert math_ok(r"\boxed{2516}", "2516_8")[0]
    assert math_ok(r"\boxed{2516_{8}}", "2516_8")[0]
    assert not math_ok(r"\boxed{2216}", "2516_8")[0]
    assert not math_ok(r"\boxed{\frac{3\sqrt{3} + 2}{2}}", r"1+2\sqrt{3}")[0]


def test_grade_dispatch():
    assert grade({"type": "gsm8k", "answer": "18"}, "ANSWER: 18")[0]
    assert not grade({"type": "gsm8k", "answer": "18"}, "ANSWER: 18.5")[0]
    assert grade({"type": "numeric", "answer": 14.7, "tol": 0.05}, "ANSWER: 14.71")[0]
    assert grade({"type": "choice", "answer": "B"}, "ANSWER: B")[0]
