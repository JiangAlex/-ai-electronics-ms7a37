"""End-to-end run against a fake streaming OpenAI-compatible server."""
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run_eval  # noqa: E402

SEEN = []


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        SEEN.append((self.headers.get("Authorization"), body))
        if self.headers.get("Authorization") != "Bearer testkey":
            self.send_response(401)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        chunks = [{"choices": [{"delta": {"reasoning_content": "thinking about it"}}]},
                  {"choices": [{"delta": {"content": "ANSWER: 34"}}]},
                  {"choices": [{"delta": {}, "finish_reason": "stop"}],
                   "timings": {"predicted_per_second": 20.0}},
                  {"choices": [], "usage": {"prompt_tokens": 50, "completion_tokens": 10}}]
        for c in chunks:
            self.wfile.write(f"data: {json.dumps(c)}\n\n".encode())
        self.wfile.write(b"data: [DONE]\n\n")


def test_end_to_end(tmp_path, monkeypatch):
    srv = HTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.setattr(run_eval, "RESULTS", tmp_path)
    monkeypatch.setenv("LOCAL_LLM_API_KEY", "testkey")
    args = SimpleNamespace(config="Q4-off", base=f"http://127.0.0.1:{srv.server_port}/v1",
                           sets="project", limit=2, max_tokens=256, timeout=10)
    run_eval.cmd_run(args)
    recs = [json.loads(l) for l in (tmp_path / "Q4-off.jsonl").read_text().splitlines()]
    assert [r["id"] for r in recs] == ["P01", "P02"]
    assert recs[0]["correct"] is True          # P01 answer is 34
    assert recs[1]["correct"] is False         # P02 answer is 0.325
    assert recs[0]["reasoning_tokens_est"] > 0
    assert recs[0]["gen_tps"] == 20.0
    # Qwen4 "off" sends reasoning controls
    body = SEEN[-1][1]
    assert body["reasoning_effort"] == "off"
    assert body["chat_template_kwargs"]["enable_thinking"] is False
    assert body["temperature"] == 0.7
    # resume: rerun skips finished items
    run_eval.cmd_run(args)
    recs2 = (tmp_path / "Q4-off.jsonl").read_text().splitlines()
    assert len(recs2) == 4  # next two items (P03, P04) appended, P01/P02 not repeated
    assert [json.loads(l)["id"] for l in recs2][2:] == ["P03", "P04"]
    run_eval.cmd_summarize(SimpleNamespace())
    assert "Q4-off" in (tmp_path / "accuracy_summary.md").read_text()
    srv.shutdown()


def test_bad_key_recorded_as_error(tmp_path, monkeypatch):
    srv = HTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.setattr(run_eval, "RESULTS", tmp_path)
    monkeypatch.setenv("LOCAL_LLM_API_KEY", "wrong")
    args = SimpleNamespace(config="Q3-Inst", base=f"http://127.0.0.1:{srv.server_port}/v1",
                           sets="project", limit=1, max_tokens=64, timeout=10)
    run_eval.cmd_run(args)
    rec = json.loads((tmp_path / "Q3-Inst.jsonl").read_text())
    assert "401" in rec["error"]
    assert "reasoning_effort" not in SEEN[-1][1]
    srv.shutdown()
