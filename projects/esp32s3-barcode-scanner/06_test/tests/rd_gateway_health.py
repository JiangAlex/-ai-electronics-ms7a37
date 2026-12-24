"""Is the rd gateway alive and able to take work?

2026-12-22 (owner): "先完成" - two things were left over:

  1. a restart of the rd gateway had failed with "Another gateway
     instance is already running (PID 3687296)"
  2. nothing had checked that the rd profile still answers

This is the health check for that. It talks to the rd api_server over
loopback, sends one short message, and throws the answer away. It
writes nothing into the project.
"""
import json
import re
import subprocess
import urllib.request
from pathlib import Path

PROFILE = "ms7a37-rd"
ENV = Path("/home/alex_chiang/.hermes/profiles") / PROFILE / ".env"


def read_env() -> dict:
    out = {}
    if not ENV.exists():
        return out
    for ln in ENV.read_text(encoding="utf-8").splitlines():
        if "=" in ln and not ln.strip().startswith("#"):
            k, v = ln.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def gateway_pids() -> list[int]:
    out = subprocess.run(["ps", "-eo", "pid,cmd"], capture_output=True,
                         text=True).stdout
    pids = []
    for ln in out.splitlines():
        if PROFILE in ln and "gateway" in ln and "grep" not in ln:
            try:
                pids.append(int(ln.strip().split()[0]))
            except ValueError:
                pass
    return pids


def api_base() -> str:
    env = read_env()
    host = env.get("API_SERVER_HOST", "127.0.0.1")
    port = env.get("API_SERVER_PORT", "8661")
    return f"http://{host}:{port}"


def call(base, path, payload=None, method="GET", timeout=240):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(base + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    key = read_env().get("API_SERVER_KEY", "")
    if key:
        req.add_header("Authorization", "Bearer " + key)
        req.add_header("X-API-Key", key)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read().decode("utf-8", "replace")


def check() -> dict:
    """Return the health of the rd channel."""
    out = {"profile": PROFILE, "pids": gateway_pids(), "api": api_base()}
    out["process_alive"] = bool(out["pids"])
    if not out["process_alive"]:
        out["ok"] = False
        out["why"] = "gateway 程序沒有在跑"
        return out
    try:
        st, body = call(out["api"], "/api/sessions",
                        {"name": "healthcheck-rd"}, "POST")
        out["create_session"] = st
        j = json.loads(body)
        sid = (j.get("session") or {}).get("id") or j.get("id")
        out["session_id"] = sid
        st2, body2 = call(out["api"], f"/api/sessions/{sid}/chat",
                          {"message": "回一句就好：通道測試。"}, "POST")
        out["chat"] = st2
        j2 = json.loads(body2)
        out["reply"] = (j2.get("message") or {}).get("content", "")
        out["model"] = (j2.get("runtime") or {}).get("model", "")
        try:
            call(out["api"], f"/api/sessions/{sid}", None, "DELETE")
            out["cleaned"] = True
        except Exception:
            out["cleaned"] = False
        out["ok"] = st2 == 200 and bool(out["reply"])
    except Exception as e:
        out["ok"] = False
        out["why"] = str(e)
    return out


if __name__ == "__main__":
    r = check()
    print("gateway pids :", r["pids"])
    print("api base     :", r["api"])
    print("alive        :", r["process_alive"])
    print("create       :", r.get("create_session"))
    print("chat         :", r.get("chat"))
    print("reply        :", str(r.get("reply", ""))[:120])
    print("model        :", r.get("model"))
    print("cleaned      :", r.get("cleaned"))
    print("OK           :", r.get("ok"), r.get("why", ""))
