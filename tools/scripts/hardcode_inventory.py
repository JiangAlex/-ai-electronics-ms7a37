#!/usr/bin/env python3
"""Inventory of project-specific values hard-coded in the shared code.

Read-only. Redmine #164, step S0 (2026-12-26). The workstation serves many
projects, so shared code (engine, tools, templates, skills, agent docs) must
not carry one project's names, roles, paths, ids or numbers. This tool finds
them, so S1/S2 can remove them and S2 can prove the count is zero.

Usage:
  hardcode_inventory.py [--out FILE] [--root DIR] [--summary]

Exit code is 0 always; read "baseline" in the output to see the numbers.
"""
from __future__ import annotations

import argparse
import ast
import io
import json
import re
import sys
import tokenize
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# What is shared code. Paths are relative to the workstation root.
SCAN = [
    ("tools/workflow", "engine"),                      # shared engine (moved here in S1)
    ("projects/esp32s3-barcode-scanner/06_test", "engine"),
    ("tools/scripts", "tool"),
    ("tools/easyeda", "tool"),
    ("tools/plugins", "tool"),
    ("tools/node", "tool"),
    ("tools/python", "tool"),
    ("skills/shared", "skill"),
    ("skills/manufacturing", "skill"),
    ("skills/mechanical", "skill"),
    ("skills/parts", "skill"),
    ("agents", "agent_doc"),
    ("templates", "template"),
    ("projects/PROJECT_TEMPLATE", "template"),
    ("evals", "eval"),
    ("mcp", "config"),
    ("deployment", "deploy"),
    ("PROJECT_RULES.md", "rules_doc"),
    ("README.md", "rules_doc"),
]
# Not scanned: third-party or data, listed in the output with the reason.
SKIPPED = {
    "tools/vendor": "第三方程式",
    "tools/easyeda-format": "EasyEDA 格式資料",
    "skills/pcb": "第三方 skill",
    "shared": "共用資料",
    "training": "訓練資料",
    "backups": "備份",
    "logs": "紀錄",
    "projects/barcode-scanner-ms7a37": "專案本身（本來就是專案內容）",
    "projects/esp32s3-barcode-scanner (06_test 以外)": "專案本身",
    "projects/_cad_tests": "測試專案",
    "projects/_eda_tests": "測試專案",
}
TEXT_EXT = {".py", ".sh", ".js", ".json", ".md", ".yaml", ".yml", ".service",
            ".txt", ".toml", ".cfg", ".ini", ".csv", ""}
MAX_BYTES = 2_000_000
EXCLUDE_PARTS = {"__pycache__", "node_modules", ".git", ".pytest_cache", "_stage"}

# name -> (category, regex). Order matters only for readability.
PATTERNS = [
    ("project_name", "barcode-scanner-ms7a37", re.compile(r"barcode-scanner-ms7a37")),
    ("project_name", "esp32s3-barcode-scanner", re.compile(r"esp32s3-barcode-scanner")),
    ("host_name", "ms7a37 (this host)", re.compile(r"ms7a37(?!-(?:pm|rd|product|ceo|qa|fw|queue)\b)")),
    ("profile", "ms7a37-<role>", re.compile(r"ms7a37-(?:pm|rd|product|ceo|qa|fw|queue)\b")),
    ("role_key", "orgarch(-<role>) role key", re.compile(r"\borgarch(?:-(?:rd|product|ceo|qa|fw))?\b")),
    ("root_path", "/home/alex_chiang", re.compile(r"/home/alex_chiang")),
    ("session_id", "uuid", re.compile(
        r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b")),
    ("easyeda_id", "pcb/page id (16-32 hex)", re.compile(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{16,32}\b")),
    ("easyeda_project", "easyeda project dir", re.compile(r"EasyEDA-Pro/projects/[\w.-]+")),
    ("expected_number", "parity/net/part counts", re.compile(
        r"\b45\s*[／/]\s*45\b|\b37\s*[／/]\s*37\b|nets_ok\W{1,4}37\b|parts[_\w]*\W{1,4}45\b")),
    ("board_value", "board size / keepout mm", re.compile(
        r"\b49\.9\b|\b69\.0\b|\b16\.0\s*[–-]\s*34\.0\b|\b48\.0\s*[–-]\s*69\.0\b")),
    ("part_number", "named parts", re.compile(
        r"\b(?:TPS63020|MAX17048|LTC2941|ESP32-S3-WROOM-1|CST328|QL3301L|MAX98357|ST7789|AXP\d+)\b")),
    ("decision_ref", "D-nnn / Q-Gn-n", re.compile(r"\bD-0\d\d\b|\bQ-G\d-\d+\b|\bU-\d\d\b")),
]
# Only these categories count as "project-specific that must be zero in S2".
CATS = {p[0] for p in PATTERNS}
MUST_BE_ZERO = {"project_name", "profile", "root_path", "session_id", "easyeda_id",
                "easyeda_project", "expected_number", "board_value", "part_number"}


def group_of(rel: str, role: str) -> str:
    """shared = code that runs or is sent to an agent; test = tests, evals,
    one-off checks; doc = install logs and rule documents (history)."""
    if is_test(rel) or role == "eval":
        return "test"
    if rel.startswith("projects/esp32s3-barcode-scanner/06_test/"):
        return "test"            # the old project's tests and one-off scripts; the engine moved out (S1)
    if role in ("deploy", "rules_doc"):
        return "doc"
    return "shared"


# Not shared code: one-off scripts that only ever served one project or one test
# profile. They stay where they are until they are moved into the project
# (see docs/hardcode_inventory_s0_20261226.md section 7).
ONE_OFF = {"tools/scripts/build_parts_evidence.py", "tools/scripts/phase5_test.sh"}


def is_test(rel: str) -> bool:
    if rel in ONE_OFF:
        return True
    p = rel.split("/")
    return ("tests" in p or "selftests" in p or p[-1].startswith("test_")
            or p[-1].startswith("calibrate_") or p[-1].startswith("repro_"))


def iter_files(root: Path):
    for rel, role in SCAN:
        base = root / rel
        if not base.exists():
            continue
        paths = [base] if base.is_file() else sorted(base.rglob("*"))
        for f in paths:
            if not f.is_file() or f.is_symlink():
                continue
            if EXCLUDE_PARTS & set(f.relative_to(root).parts):
                continue
            if f.suffix.lower() not in TEXT_EXT or f.stat().st_size > MAX_BYTES:
                continue
            yield f, role


class PyKinds:
    """Tell whether a (row, col) in a Python file is a comment, a docstring,
    a string literal or code."""

    def __init__(self, text: str):
        self.comments, self.strings, self.docs = [], [], []
        try:
            for tok in tokenize.generate_tokens(io.StringIO(text).readline):
                if tok.type == tokenize.COMMENT:
                    self.comments.append((tok.start, tok.end))
                elif tok.type == tokenize.STRING:
                    self.strings.append((tok.start, tok.end))
                elif hasattr(tokenize, "FSTRING_START") and tok.type in (
                        tokenize.FSTRING_START, tokenize.FSTRING_MIDDLE, tokenize.FSTRING_END):
                    self.strings.append((tok.start, tok.end))
        except (tokenize.TokenError, IndentationError, SyntaxError):
            pass
        try:
            tree = ast.parse(text)
            for node in ast.walk(tree):
                if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                    b = node.body[0] if node.body else None
                    if (isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant)
                            and isinstance(b.value.value, str)):
                        self.docs.append((b.lineno, b.end_lineno))
        except SyntaxError:
            pass

    def kind(self, row: int, col: int) -> str:
        pos = (row, col)
        for a, b in self.comments:
            if a <= pos < b:
                return "comment"
        for a, b in self.docs:
            if a <= row <= b:
                return "docstring"
        for a, b in self.strings:
            if a <= pos < b:
                return "string"
        return "code"


ALLOW_MARK = "hardcode-ok"      # a line carrying this marker is a deliberate host-level name


def scan_file(f: Path, rel: str):
    try:
        text = f.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return []
    kinds = PyKinds(text) if f.suffix == ".py" else None
    out = []
    for row, line in enumerate(text.splitlines(), 1):
        if ALLOW_MARK in line:
            continue
        for cat, name, rx in PATTERNS:
            for m in rx.finditer(line):
                if kinds:
                    kind = kinds.kind(row, m.start())
                elif f.suffix in (".md", ".txt"):
                    kind = "doc"
                elif f.suffix == ".sh" and line.lstrip().startswith("#"):
                    kind = "comment"
                elif f.suffix == ".js" and line.lstrip().startswith(("//", "*", "/*")):
                    kind = "comment"
                else:
                    kind = "code"
                out.append({"line": row, "category": cat, "pattern": name,
                            "kind": kind, "text": m.group(0)})
    return out


def count_only(root: Path, rel_dir: str) -> int:
    """Number of files under a skipped directory that contain a project name."""
    base = root / rel_dir
    if not base.exists():
        return 0
    n = 0
    rx = re.compile(r"ms7a37|barcode-scanner")
    for f in base.rglob("*"):
        try:
            if (f.is_file() and not f.is_symlink() and f.suffix.lower() in TEXT_EXT
                    and f.stat().st_size <= MAX_BYTES
                    and rx.search(f.read_text(encoding="utf-8", errors="ignore"))):
                n += 1
        except OSError:
            pass
    return n


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--out", default=None, help="write JSON here")
    ap.add_argument("--summary", action="store_true", help="print a short table")
    a = ap.parse_args()
    root = Path(a.root)

    files, total = [], Counter()
    by_cat_role = defaultdict(Counter)
    for f, role in iter_files(root):
        rel = str(f.relative_to(root))
        hits = scan_file(f, rel)
        if not hits:
            continue
        if rel == "tools/scripts/hardcode_inventory.py":
            continue                                   # this tool names the patterns
        grp = group_of(rel, role)
        per = Counter((h["category"], h["kind"]) for h in hits)
        files.append({
            "file": rel, "role": role, "group": grp, "hits": len(hits),
            "lines_with_project_name": len({h["line"] for h in hits
                                            if "ms7a37" in h["text"] or "barcode-scanner" in h["text"]}),
            "by_category": dict(Counter(h["category"] for h in hits)),
            "by_kind": dict(Counter(h["kind"] for h in hits)),
            "lines": [{k: h[k] for k in ("line", "category", "kind", "text")} for h in hits[:5000]],
            "truncated": len(hits) > 5000,
        })
        for (cat, kind), n in per.items():
            total[(grp, cat, kind)] += n
            by_cat_role[(grp, role)][cat] += n
    files.sort(key=lambda x: (-x["hits"], x["file"]))

    def tot(group, cats, kinds=None):
        return sum(n for (g, c, k), n in total.items()
                   if g == group and c in cats and (kinds is None or k in kinds))

    live = {"code", "string"}                  # executes or is sent to an agent
    baseline = {
        "shared_all_hits": tot("shared", CATS - set()),
        "shared_must_be_zero_all_kinds": tot("shared", MUST_BE_ZERO),
        "shared_must_be_zero_code_and_string": tot("shared", MUST_BE_ZERO, live),
        "shared_must_be_zero_comment_doc": tot("shared", MUST_BE_ZERO, {"comment", "docstring", "doc"}),
        "shared_ms7a37_any": sum(
            1 for f in files if f["group"] == "shared"
            for h in f["lines"] if "ms7a37" in h["text"]),
        "shared_ms7a37_code_and_string": sum(
            1 for f in files if f["group"] == "shared"
            for h in f["lines"] if "ms7a37" in h["text"] and h["kind"] in live),
        "test_hits": tot("test", CATS),
        "shared_lines_with_project_name": sum(f["lines_with_project_name"] for f in files if f["group"] == "shared"),
        "doc_hits": tot("doc", CATS),
        "files_with_hits_shared": sum(1 for f in files if f["group"] == "shared"),
        "files_with_hits_test": sum(1 for f in files if f["group"] == "test"),
    }
    cat_table = defaultdict(dict)
    for (g, c, k), n in sorted(total.items()):
        cat_table[f"{g}/{c}"][k] = n

    result = {
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "tool": "tools/scripts/hardcode_inventory.py",
        "redmine": "#164 S0",
        "meaning": ("shared = 共用程式（引擎、工具、模板、skill、角色文件）；test = 測試與一次性驗證。"
                    "kind: code=會執行的程式碼；string=字串（含派給 agent 的 prompt）；"
                    "comment/docstring/doc=只是說明文字。S2 的驗收看 shared_must_be_zero_code_and_string。"),
        "baseline": baseline,
        "by_group_category_kind": cat_table,
        "by_role": {f"{g}/{r}": dict(c) for (g, r), c in sorted(by_cat_role.items())},
        "scanned": [{"path": p, "role": r} for p, r in SCAN],
        "not_scanned": {p: {"reason": why, "files_with_project_name":
                            count_only(root, p) if (root / p).exists() else None}
                        for p, why in SKIPPED.items() if "(" not in p},
        "files": files,
    }
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
        print("wrote", a.out)
    if a.summary or not a.out:
        print(json.dumps(baseline, ensure_ascii=False, indent=1))
        print(f"\n{'檔案':<72}{'處':>5}  類別")
        for f in files[:25]:
            cats = ",".join(f"{c}:{n}" for c, n in sorted(f["by_category"].items(), key=lambda x: -x[1])[:3])
            print(f"{f['file']:<72}{f['hits']:>5}  [{f['group']}] {cats}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
