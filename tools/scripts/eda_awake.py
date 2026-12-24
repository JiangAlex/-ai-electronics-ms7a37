#!/usr/bin/env python3
"""eda_awake: keep the D500MA desktop from locking while agents use EasyEDA (Kiro 2026-12-15, Redmine #155).

Why: the XFCE screen locker (light-locker, 600 s idle) locks the desktop. While locked, the EasyEDA
editor window is not visible, so Electron stops processing canvas work: every CLI / MCP invoke waits
until it times out (12-15 18:12-22:32; again 12-24 G2-work-10, 60 min lost).

What it does (owner choice 2 + 3):
  hold([seconds])  called by sch_draw.py / part_lookup.py / sch_check.py before they talk to EasyEDA,
                   and by relay_queue.py for the whole length of every "easyeda": true baton
                   (2026-12-24: an agent calling the EasyEDA MCP directly never went through
                   sch_draw.py, so the keeper ran out after 30 min and the screen locked mid-baton). It
                   1. fails fast when the screen is already locked (owner must unlock), and
                   2. starts or extends a small background keeper that resets the X idle timer
                      (`xset s reset`) every 60 s until the hold runs out. A hold never shortens a
                      longer hold that is already running.
  release()        ends the hold (relay_queue.py, when the EasyEDA baton is over). Normal locking
                   works again by itself.
  lock_state()     ("locked" | "unlocked" | "unknown", how). 2026-12-24: the old check looked for an
                   active lightdm *greeter* session, but on D500MA light-locker never shows one
                   (loginctl: session 3 = alex_chiang / user / active while locked), so it always
                   said "not locked". Now it asks light-locker itself (`light-locker-command --query`),
                   then falls back to a viewable light-locker X window, then to the greeter check.
                   "unknown" never blocks: a broken check must not stop the queue.
  locked()         lock_state() == "locked".
  keep             the keeper loop (started by hold() through systemd-run; never run by agents).

Nothing changes the owner's lock settings. On hosts without a local X display / locker
(MS-7A37 uses Xvfb :99 and has no lock) hold() does nothing.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HOLD_MIN = int(os.environ.get("EDA_AWAKE_MIN", "30"))
STATE = Path.home() / ".cache" / "eda-awake"
UNTIL = STATE / "until"
PIDF = STATE / "keeper.pid"
DISPLAY = ":0"
XAUTH = str(Path.home() / ".Xauthority")


def _env() -> dict:
    return {**os.environ, "DISPLAY": DISPLAY, "XAUTHORITY": XAUTH}


def _run(cmd: list[str]) -> subprocess.CompletedProcess | None:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=5, env=_env())
    except Exception:
        return None


def _applies() -> bool:
    """Only on a host whose real desktop (:0) runs light-locker (the workstation)."""
    try:
        r = subprocess.run(["pgrep", "-u", str(os.getuid()), "-x", "light-locker"], capture_output=True, timeout=5)
        return r.returncode == 0 and shutil.which("xset") is not None
    except Exception:
        return False


def _by_query() -> str | None:
    """light-locker's own answer: 'The screensaver is active' / '... inactive'."""
    if not shutil.which("light-locker-command"):
        return None
    r = _run(["light-locker-command", "--query"])
    if r is None or r.returncode != 0:
        return None
    text = (r.stdout + r.stderr).lower()
    if re.search(r"\binactive\b", text):
        return "unlocked"
    if re.search(r"\bactive\b", text):
        return "locked"
    return None


def _by_window() -> str | None:
    """A viewable light-locker window covering the whole screen means locked."""
    if not shutil.which("xwininfo"):
        return None
    r = _run(["xwininfo", "-root", "-tree"])
    if r is None or r.returncode != 0:
        return None
    ids = re.findall(r"^\s*(0x[0-9a-f]+)\s+\"[^\"]*light-locker[^\"]*\"", r.stdout, re.I | re.M)
    ids += [m for m in re.findall(r"^\s*(0x[0-9a-f]+).*\(\"light-locker\"", r.stdout, re.I | re.M) if m not in ids]
    # Idle light-locker keeps small viewable windows around (e.g. 200x200), so only a window
    # that covers the whole screen counts as locked.
    def _size(text: str) -> tuple[int, int] | None:
        mw = re.search(r"Width:\s*(\d+)", text)
        mh = re.search(r"Height:\s*(\d+)", text)
        return (int(mw.group(1)), int(mh.group(1))) if mw and mh else None

    root = _run(["xwininfo", "-root"])
    screen = _size(root.stdout) if root is not None and root.returncode == 0 else None
    if screen is None:
        return None
    for wid in ids:
        w = _run(["xwininfo", "-id", wid])
        if w is None or w.returncode != 0 or not re.search(r"Map State:\s*IsViewable", w.stdout):
            continue
        size = _size(w.stdout)
        if size and size[0] >= screen[0] and size[1] >= screen[1]:
            return "locked"
    return "unlocked"


def _by_greeter() -> str | None:
    """Old check, kept for hosts where locking switches to the lightdm greeter session."""
    r = _run(["loginctl", "list-sessions", "--no-legend"])
    if r is None or r.returncode != 0:
        return None
    for line in r.stdout.splitlines():
        parts = line.split()
        if not parts:
            continue
        info = _run(["loginctl", "show-session", parts[0], "-p", "Name", "-p", "Class", "-p", "State", "--value"])
        f = info.stdout.split() if info is not None else []
        if len(f) >= 3 and f[0] == "lightdm" and f[1] == "greeter" and f[2] in ("active", "online"):
            return "locked"
    return None


def lock_state() -> tuple[str, str]:
    """('locked' | 'unlocked' | 'unknown', which check answered)."""
    if _by_greeter() == "locked":
        return "locked", "greeter"
    for how, fn in (("query", _by_query), ("window", _by_window)):
        s = fn()
        if s:
            return s, how
    return "unknown", "none"


def locked() -> bool:
    return lock_state()[0] == "locked"


def _keeper_alive() -> bool:
    try:
        pid = int(PIDF.read_text().strip())
        return Path(f"/proc/{pid}").exists() and "eda_awake" in Path(f"/proc/{pid}/cmdline").read_text(errors="replace")
    except Exception:
        return False


def _until() -> float:
    try:
        return float(UNTIL.read_text().strip())
    except Exception:
        return 0.0


def hold(seconds: float | None = None) -> str | None:
    """Return an error text when EasyEDA cannot work (screen locked); None when OK."""
    if not _applies():
        return None
    if locked():
        return ("D500MA 的螢幕已鎖定：鎖定時 EasyEDA 不處理任何指令（只會等到逾時）。"
                "請老闆解鎖螢幕後再執行；不要重開 EasyEDA。")
    STATE.mkdir(parents=True, exist_ok=True)
    want = time.time() + (seconds if seconds is not None else HOLD_MIN * 60)
    UNTIL.write_text(str(max(want, _until())))
    subprocess.run(["xset", "s", "reset"], env=_env(), capture_output=True, timeout=5)
    if not _keeper_alive():
        cmd = [sys.executable, str(Path(__file__).resolve()), "keep"]
        if shutil.which("systemd-run"):
            subprocess.run(["systemd-run", "--user", "--collect", "--quiet", f"--unit=eda-awake-{int(time.time())}",
                            f"--setenv=DISPLAY={DISPLAY}", f"--setenv=XAUTHORITY={XAUTH}"] + cmd,
                           capture_output=True, timeout=15)
        else:
            subprocess.Popen(cmd, env=_env(), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, start_new_session=True)
    return None


def release() -> None:
    """End the hold now; the keeper exits within a minute and normal locking resumes."""
    if UNTIL.exists():
        UNTIL.write_text(str(time.time()))


def keep() -> int:
    STATE.mkdir(parents=True, exist_ok=True)
    PIDF.write_text(str(os.getpid()))
    try:
        while True:
            if time.time() > _until():
                return 0
            if not locked():
                subprocess.run(["xset", "s", "reset"], env=_env(), capture_output=True, timeout=5)
            time.sleep(60)
    finally:
        PIDF.unlink(missing_ok=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "keep":
        sys.exit(keep())
    if len(sys.argv) > 1 and sys.argv[1] == "status":
        left = max(0, _until() - time.time())
        state, how = lock_state()
        print(f"applies={_applies()} locked={state == 'locked'} state={state} by={how} "
              f"keeper={_keeper_alive()} hold_left={int(left // 60)} min")
        sys.exit(0)
    err = hold()
    print(err or "ok")
    sys.exit(1 if err else 0)
