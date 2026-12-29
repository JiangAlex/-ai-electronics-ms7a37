"""A skeleton is not a deliverable.

2026-12-22 (owner): "先完成" - the two G1 documents were still
skeletons, and relay_queue's output_is_real() called them real work,
so the web page said "2 / 2" for two files with no content in them.

relay_queue.py must not be modified, so the check lives in the shared
core (queue_core.is_skeleton_document) and the web layer uses it.
"""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import queue_core as qc  # noqa: E402

PROJECT = "barcode-scanner-ms7a37"

SKELETON_12 = """# G1 電路架構報告 v0.1（草稿）

專案：barcode-scanner-ms7a37　對應關卡：G1（元件選型與電路架構）
撰寫角色：ms7a37-rd（硬體研發）　日期：2026-12-21

## 1. 架構總覽（骨架，待補）
## 2. 電源樹（骨架，待補）
## 3. I²C 匯流排（骨架，待補）
## 4. 掃碼模組介面（骨架，待補）
## 5. 面板介面（骨架，待補）
## 6. SD 介面（骨架，待補）
## 7. ESP32-S3-WROOM-1-N16R8 腳位對應（骨架，待補）
## 8. 介面交叉檢查（骨架，待補）
## 9. 電路分塊（骨架，待補）
## 10. 與 DECISIONS.md 之一致性（骨架，待補）
## 11. 未驗證與未解事項（骨架，待補）
## 12. G2 待辦（骨架，待補）
"""

ONE_SEED_SECTION = """# G1 元件選型報告 v0.1（草稿）

專案：barcode-scanner-ms7a37　對應關卡：G1
撰寫角色：ms7a37-rd（硬體研發）　日期：2026-12-21

## 1. 選型範圍與方法（骨架，待補）
- 查詢方式：待補
- 查詢日期：2026-12-21
- Tier 定義：Tier A／B／C

## 2. 選型總表（骨架，待補）

## 3. 電量計 IC（骨架，待補）
## 4. I²C 匯流排（骨架，待補）
## 5. 掃碼模組 QL3301L（骨架，待補）
## 6. 面板模組（骨架，待補）
## 7. 電芯（骨架，待補）
## 8. 儲存（骨架，待補）
## 9. 電源與被動元件（骨架，待補）
## 10. 峰值負載重算（骨架，待補）
## 11. 未驗證與未解事項（骨架，待補）
## 12. 與 DECISIONS.md 之一致性（骨架，待補）
"""

FILLED = """# G1 元件選型報告 v0.1（草稿）

專案：barcode-scanner-ms7a37　對應關卡：G1

## 1. 選型範圍與方法
查詢方式：元件庫查詢（EasyEDA parts search）。查詢日期：2026-12-21。
Tier 定義：Tier A 為量產料，Tier B 為替代料，Tier C 為待確認。

## 2. 選型總表
| 元件 | 料號 | 封裝 | 說明 |
|---|---|---|---|
| 電量計 | MAX17048G+T10 | TDFN-EP | 7-bit I2C 位址 0x6C |

## 3. 電量計 IC
MAX17048G+T10，LCSC C2682616，8-Lead TDFN-EP。

## 4. I²C 匯流排
與觸控共用，位址 0x6C。

## 5. 掃碼模組 QL3301L
待確認。

## 6. 面板模組
待確認。

## 7. 電芯
待確認。

## 8. 儲存
待確認。

## 9. 電源與被動元件
待確認。

## 10. 峰值負載重算
待確認。

## 11. 未驗證與未解事項
MAX17048 封裝需老闆裁示。

## 12. 與 DECISIONS.md 之一致性
D-017、D-024。
"""


def test_the_real_g1_files_are_no_longer_skeletons():
    """2026-12-22 18:19 / 18:23 - the rd agent finally wrote them.

    They were skeletons from 2026-12-21 until then, and three runs
    (12m36s / 17m10s / 24m32s) had failed because the agent researched
    instead of writing. The mechanism tests below use fixtures so they
    keep working; this one checks the real files.
    """
    for rel in ["01_research/drafts/g1_part_selection_v0.1_20261221.md",
                "02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md"]:
        p = ROOT / "projects" / PROJECT / rel
        if not p.exists():
            continue
        assert not qc.is_skeleton_file(p), f"{p.name} 還是骨架"
        assert p.stat().st_size > 20000, f"{p.name} 長度不像寫完的交付物"


def test_the_runner_thinks_they_are_real():
    """This is the gap that has to be closed: relay_queue says real."""
    rq, _ = qc.load_relay()
    p = ROOT / "projects" / PROJECT / \
        "02_schematic/drafts/g1_circuit_architecture_v0.1_20261221.md"
    ok, _why = rq.output_is_real(str(p))
    assert ok is True, "runner 的判定沒有變（relay_queue.py 不得修改）"


def test_a_twelve_section_skeleton_is_a_skeleton():
    assert qc.is_skeleton_document(SKELETON_12) is True


def test_one_seeded_section_out_of_twelve_is_still_a_skeleton():
    """§1 had three lines of seed material; the QA still sent it back."""
    assert qc.is_skeleton_document(ONE_SEED_SECTION) is True


def test_a_filled_document_is_not_a_skeleton():
    assert qc.is_skeleton_document(FILLED) is False


def test_an_empty_document_is_a_skeleton():
    assert qc.is_skeleton_document("") is True
    assert qc.is_skeleton_document("   \n\n") is True


def test_a_document_without_sections_needs_prose():
    assert qc.is_skeleton_document("# 標題\n\nTODO\n") is True
    assert qc.is_skeleton_document("# 標題\n\n本文件採用 MAX17048G+T10。\n") is False


def test_the_placeholder_phrases_do_not_count_as_content():
    body = "## 1. A（骨架，待補）\n（待補）\n待確認\n"
    assert qc.is_skeleton_document(body) is True


def test_a_table_of_numbers_counts_as_content():
    body = "## 1. A\n\n| 元件 | 值 |\n|---|---|\n| 電壓 | 3.3 V |\n"
    assert qc.is_skeleton_document(body) is False


def test_a_skeleton_is_not_counted_as_a_deliverable(tmp_path, monkeypatch):
    """The web page said "2 / 2" for two skeletons."""
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    doc = tmp_path / "skeleton.md"
    doc.write_text(SKELETON_12, encoding="utf-8")
    req = {"batons": [{"produces": [str(doc)]}]}
    out = qc.real_progress(req)
    assert out["have"] == 0
    assert out["done"] is False
    assert "骨架" in " ".join(out["missing"])


def test_a_filled_document_is_counted_as_a_deliverable(tmp_path, monkeypatch):
    monkeypatch.setattr(qc, "ROOT", tmp_path)
    doc = tmp_path / "filled.md"
    doc.write_text(FILLED, encoding="utf-8")
    req = {"batons": [{"produces": [str(doc)]}]}
    out = qc.real_progress(req)
    assert out["have"] == 1
    assert out["done"] is True


@pytest.mark.parametrize("body", [
    "## 1. A（骨架，待補）\n## 2. B（骨架，待補）\n",
    "## 1. A\n（待補）\n",
    "# T\n\n| a | b |\n|---|---|\n| 甲 | 乙 |\n",
])
def test_placeholders_only_never_count(body):
    assert qc.is_skeleton_document(body) is True
