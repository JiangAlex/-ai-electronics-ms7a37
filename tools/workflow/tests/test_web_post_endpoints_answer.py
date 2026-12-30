"""Every owner POST must come back with a JSON answer (2026-12-29).

Owner: "失敗：TypeError: Failed to fetch ？" - pressing 刪除專案 got no answer
at all. The 12-30 edit that added /api/predecisions to the shared handler
dropped the line `ez = body.get("easyeda") or []`, so the delete branch
raised NameError, the server thread died and the browser saw a closed
connection. Source-level tests could not see it; this one sends real HTTP
requests to an in-process server. The engine calls are replaced, so
nothing is deleted, restored, saved or sent to the PM.
"""
import json
import sys
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]   # tools/workflow/tests/ -> workstation root
sys.path.insert(0, str(ROOT / "tools" / "workflow"))
import web_gui_ms7a37 as w  # noqa: E402


@pytest.fixture
def server(monkeypatch):
    seen = []
    monkeypatch.setattr(w.qc, "project_delete_web",
                        lambda *a: seen.append(("delete", a)) or (400, "❌ 測試：確認碼不對"))
    monkeypatch.setattr(w.qc, "project_restore_web",
                        lambda *a: seen.append(("restore", a)) or (400, "❌ 測試：備份不存在"))
    monkeypatch.setattr(w.gate_auto, "save_answers_web",
                        lambda *a: seen.append(("predecisions", a)) or (200, "已儲存 0 題"))
    monkeypatch.setattr(w.qc, "pm_message",
                        lambda *a: seen.append(("pm", a)) or (200, "好", "chat", {"used": "dispatch", "state": "dispatch"}))
    monkeypatch.setattr(w.Handler, "_access", lambda *a, **k: None)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), w.Handler)   # loopback: no login
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    yield f"http://127.0.0.1:{srv.server_address[1]}", seen
    srv.shutdown()
    srv.server_close()


def post(base, path, body, ctype="application/json"):
    req = urllib.request.Request(base + path, data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": ctype})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


@pytest.mark.parametrize("path,body,kind", [
    ("/api/project/delete", {"project": "p1", "confirm_name": "p1", "code": "ABCD1234", "easyeda": ["x"]}, "delete"),
    ("/api/project/delete", {"project": "p1", "confirm_name": "p1", "code": "ABCD1234"}, "delete"),
    ("/api/project/restore", {"backup": "backups/deleted_20261229/p1.tar.gz"}, "restore"),
    ("/api/predecisions", {"project": "p1", "answers": {"board.layers": "4 層"}}, "predecisions"),
    ("/api/pm/message", {"project": "p1", "text": "/plan 看一下"}, "pm"),
])
def test_the_post_answers_with_json(server, path, body, kind):
    base, seen = server
    code, j = post(base, path, body)
    assert "message" in j and isinstance(j["ok"], bool), j
    assert seen and seen[-1][0] == kind


def test_the_delete_passes_the_ticked_easyeda_folders(server):
    base, seen = server
    post(base, "/api/project/delete", {"project": "p1", "confirm_name": "p1", "code": "C", "easyeda": ["a", "b"]})
    assert seen[-1][1][3] == ["a", "b"]


@pytest.mark.parametrize("path", ["/api/project/delete", "/api/predecisions", "/api/pm/message"])
def test_a_non_json_post_is_refused(server, path):
    base, seen = server
    code, j = post(base, path, {"project": "p1"}, ctype="text/plain")
    assert code == 403 and not seen
