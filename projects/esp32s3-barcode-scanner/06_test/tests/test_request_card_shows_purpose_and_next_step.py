"""The 啟動佇列 cards must say what the work is and what comes next.

2026-12-23 (owner): "你的進度與下一步 都沒說明下一步: ms7a37-lib-split-1
模組庫第一批拆分：先查庫、查不到才自建，只做試跑與草稿，不寫入資料庫。
請在 8766 按該項的「啟動」  WEB沒有明確表示，USER會不知道要做什麼"

So every request card carries:
  - purpose: the numbered steps of the work
  - next_step: what the owner has to do about it right now
"""
import pathlib
import sys

ROOT = pathlib.Path("/home/alex_chiang/ai-electronics-ms7a37")
sys.path.insert(0, str(ROOT / "projects" / "esp32s3-barcode-scanner" / "06_test"))
import queue_core as qc  # noqa: E402

GUI_SRC = (ROOT / "projects/esp32s3-barcode-scanner/06_test"
           / "web_gui_ms7a37.py").read_text(encoding="utf-8")


def test_the_numbered_work_steps_are_read_out_of_the_request():
    req = {
        "name": "x",
        "summary": "一句話摘要",
        "batons": [{
            "id": "b1",
            "profile": "ms7a37-rd",
            "prompt": ("雜訊行\n"
                       "1. 先跑 lookup 查每一個分類\n"
                       "2. 讀 BOM 拆成模組\n"
                       "3. 產出草稿\n"),
        }],
    }
    steps = qc._purpose_steps(req)
    assert steps == [
        "1. 先跑 lookup 查每一個分類",
        "2. 讀 BOM 拆成模組",
        "3. 產出草稿",
    ]


def test_the_same_step_in_two_numbered_lists_is_not_shown_twice():
    req = {
        "name": "x",
        "batons": [{
            "id": "b1",
            "profile": "p",
            "prompt": ("1. 產出回報草稿\n"
                       "----\n"
                       "1. 產出回報草稿\n"),
        }],
    }
    assert qc._purpose_steps(req) == ["1. 產出回報草稿"]


def test_a_step_that_continues_on_the_next_line_stays_one_step():
    req = {
        "name": "x",
        "batons": [{
            "id": "b1",
            "profile": "p",
            "prompt": ("1. 待補元件那 11 列不要編造料號。\n"
                       "把它們列進回報的「待補元件」清單，\n"
                       "2. 產出草稿\n"),
        }],
    }
    steps = qc._purpose_steps(req)
    assert len(steps) == 2, steps
    assert "待補元件" in steps[0] and "清單" in steps[0]


def test_a_line_that_only_names_a_file_is_not_a_work_step():
    req = {
        "name": "x",
        "batons": [{
            "id": "b1",
            "profile": "p",
            "prompt": ("1. 做第一步\n"
                       "2. 回報草稿：/home/x/y/out.md\n"),
        }],
    }
    steps = qc._purpose_steps(req)
    assert steps == ["1. 做第一步"], steps


def test_next_step_says_what_the_owner_has_to_do():
    prog = {"have": 0, "total": 1, "missing": ["a"]}
    assert "啟動" in qc._next_step("r", "never", prog, {})
    assert "失敗原因" in qc._next_step("r", "failed", prog, {})
    assert "還缺 1 個產出" in qc._next_step("r", "stale", prog, {})
    assert "不用再動作" in qc._next_step("r", "done", prog, {})
    assert "等它跑完" in qc._next_step("r", "running", prog, {})


def test_a_request_can_add_its_own_next_note():
    prog = {"have": 0, "total": 1, "missing": ["a"]}
    out = qc._next_step("r", "never", prog, {"next_note": "跑完我會回報給你"})
    assert "跑完我會回報給你" in out


def test_describe_request_carries_purpose_and_next_step():
    d = qc.describe_request({
        "name": "probe-1",
        "summary": "測試",
        "batons": [{
            "id": "b1",
            "profile": "ms7a37-rd",
            "prompt": "1. 做第一步\n2. 做第二步\n",
            "produces": [],
            "needs": [],
        }],
    })
    assert d["purpose"], "purpose must not be empty"
    assert d["next_step"], "next_step must not be empty"
    assert d["owner_profile"] == ["ms7a37-rd"]


def test_the_page_renders_both_blocks():
    assert "function purposeBlock(" in GUI_SRC
    assert "function nextBlock(" in GUI_SRC
    assert "${purposeBlock(r)}" in GUI_SRC
    assert "${nextBlock(r)}" in GUI_SRC
    assert "下一步：" in GUI_SRC
