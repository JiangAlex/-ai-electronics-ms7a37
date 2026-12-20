#!/usr/bin/env python3
"""calc: safe arithmetic for the agents (2026-12-17, owner; Redmine #160).

`python3 -c` always asks for approval (Hermes: script execution via -c), and nobody can approve while
the queue waits for sub-agents. This tool lives in tools/scripts/ (allowed without approval) and
evaluates arithmetic ONLY: numbers, + - * / // % **, parentheses, a few math functions and constants,
and simple variables (NAME=expression). No attribute access, imports, strings, files or other code.

Usage:
  calc.py "3.3/1.2"
  calc.py "R1=10e3" "R2=4.7e3" "3.3*R2/(R1+R2)"      # several expressions, evaluated in order
  calc.py "Vout=0.8*(1+100e3/22e3); Vout"             # ';' also separates expressions
Prints one line per expression ("expression = value"); exit code 2 on any error.
"""
from __future__ import annotations

import ast
import math
import operator
import sys

MAX_EXPR = 500          # characters per expression
MAX_POW = 10_000        # |exponent| limit for **
MAX_ABS = 1e300         # results beyond this are refused

BINOPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
          ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: operator.pow}
UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}
FUNCS = {n: getattr(math, n) for n in ("sqrt", "log", "log10", "log2", "exp", "sin", "cos", "tan", "asin", "acos",
                                       "atan", "atan2", "sinh", "cosh", "tanh", "hypot", "radians", "degrees",
                                       "floor", "ceil")}
FUNCS.update({"abs": abs, "round": round, "min": min, "max": max})
CONSTS = {"pi": math.pi, "e": math.e, "tau": math.tau}
NAME_OK = lambda n: n.isidentifier() and len(n) <= 32 and n not in FUNCS and n not in CONSTS and not n.startswith("_")


class CalcError(ValueError):
    pass


def _num(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise CalcError("結果不是數字")
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)) or abs(v) > MAX_ABS:
        raise CalcError("結果超出範圍")
    return v


def _eval(node, env):
    if isinstance(node, ast.Expression):
        return _eval(node.body, env)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in BINOPS:
        a, b = _eval(node.left, env), _eval(node.right, env)
        if isinstance(node.op, ast.Pow) and abs(b) > MAX_POW:
            raise CalcError("次方太大")
        try:
            return _num(BINOPS[type(node.op)](a, b))
        except ZeroDivisionError:
            raise CalcError("除以 0")
    if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY:
        return _num(UNARY[type(node.op)](_eval(node.operand, env)))
    if isinstance(node, ast.Name):
        if node.id in CONSTS:
            return CONSTS[node.id]
        if node.id in env:
            return env[node.id]
        raise CalcError(f"不認得的名稱：{node.id}")
    if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FUNCS
            and not node.keywords and len(node.args) <= 8):
        args = [_eval(a, env) for a in node.args]
        try:
            return _num(FUNCS[node.func.id](*args))
        except (ValueError, TypeError, OverflowError) as e:
            raise CalcError(f"{node.func.id}() 無法計算：{e}")
    raise CalcError(f"不支援的寫法：{type(node).__name__}（只能算數學式）")


def evaluate(expr: str, env: dict) -> tuple[str, float]:
    expr = expr.strip()
    if not expr or len(expr) > MAX_EXPR:
        raise CalcError(f"式子是空的或超過 {MAX_EXPR} 字元")
    name = None
    if "=" in expr and not any(op in expr for op in ("==", "<=", ">=", "!=")):
        name, expr = (x.strip() for x in expr.split("=", 1))
        if not NAME_OK(name):
            raise CalcError(f"變數名稱不合法：{name}")
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError:
        raise CalcError(f"式子寫法錯誤：{expr}")
    value = _eval(tree, env)
    if name:
        env[name] = value
    return (f"{name} = {expr}" if name else expr), value


def fmt(v) -> str:
    if isinstance(v, int):
        return str(v)
    return f"{v:.10g}"


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0 if argv else 2
    env: dict = {}
    for arg in argv:
        for part in arg.split(";"):
            if not part.strip():
                continue
            try:
                label, value = evaluate(part, env)
            except CalcError as e:
                print(f"錯誤：{e}", file=sys.stderr)
                return 2
            print(f"{label} = {fmt(value)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
