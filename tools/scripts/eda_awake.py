#!/usr/bin/env python3
"""eda_awake: keep the D500MA desktop from locking while agents use EasyEDA (Kiro 2026-12-15, Redmine #155).

Why: the XFCE screen locker (light-locker, 600 s idle) hands the display to the lightdm greeter.
While locked, the EasyEDA editor window is not visible, so Electron stops processing canvas work:
every CLI / MCP invoke waits until it times out (12-15 18:12-22:32, EasyEDA wrote no log line at all).

What it does (owner choice 2 + 3):
  hold()        called by sch_draw.py / part_lookup.py before they talk to EasyEDA. It
                1. fails fast when the screen is already locked (owner must unlock), and
                2. starts or extends a small background keeper that resets the X idle timer
                   (`xset s reset`) every 60 s for HOLD_MIN minutes after the last EasyEDA use.
                   Normal locking works again by itself once agents stop using EasyEDA.
  locked()      True when the lightdm greeter (lock screen) is up on this host.
  keep          the keeper loop (started by hold() through systemd-run; never run by agents).

Nothing changes the owner's lock settings. On hosts without a local X display / locker
(MS-7A37 uses Xvfb :99 and has no lock) hold() does nothing.
"""
from __future__ import annotations

import os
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


def _applies() -> bool:
    """Only on a host whose real desktop (:0) runs light-locker (the workstation)."""
    try:
        r = subprocess.run(["pgrep", "-u", str(os.getuid()), "-x", "light-locker"], capture_output=True, timeout=5)
        return r.returncode == 0 and shutil.which("xset") is not None
    except Exception:
        return False


def locked() -> bool:
    """The lock screen is the lightdm greeter session (class 'greeter') being active."""
    try:
        out = subprocess.run(["loginctl", "list-sessions", "--no-legend"], capture_output=True, text=True,
                             timeout=5).stdout
        for line in out.splitlines():
            parts = line.split()
            if not parts:
                continue
            info = subprocess.run(["loginctl", "show-session", parts[0], "-p", "Name", "-p", "Class", "-p", "State",
                                   "--value"], capture_output=True, text=True, timeout=5).stdout.split()
            if len(info) >= 3 and info[0] == "lightdm" and info[1] == "greeter" and info[2] in ("active", "online"):
                return True
    except Exception:
        return False
    return False


def _keeper_alive() -> bool:
    try:
        pid = int(PIDF.read_text().strip())
        return Path(f"/proc/{pid}").exists() and "eda_awake" in Path(f"/proc/{pid}/cmdline").read_text(errors="replace")
    except Exception:
        return False


def hold() -> str | None:
    """Return an error text when EasyEDA cannot work (screen locked); None when OK."""
    if not _applies():
        return None
    if locked():
        return ("D500MA 的螢幕已鎖定：鎖定時 EasyEDA 不處理任何指令（只會等到逾時）。"
                "請老闆解鎖螢幕後再執行；不要重開 EasyEDA。")
    STATE.mkdir(parents=True, exist_ok=True)
    UNTIL.write_text(str(time.time() + HOLD_MIN * 60))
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


def keep() -> int:
    STATE.mkdir(parents=True, exist_ok=True)
    PIDF.write_text(str(os.getpid()))
    try:
        while True:
            try:
                until = float(UNTIL.read_text().strip())
            except Exception:
                until = 0
            if time.time() > until:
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
        try:
            left = max(0, float(UNTIL.read_text()) - time.time())
        except Exception:
            left = 0
        print(f"applies={_applies()} locked={locked()} keeper={_keeper_alive()} hold_left={int(left // 60)} min")
        sys.exit(0)
    err = hold()
    print(err or "ok")
    sys.exit(1 if err else 0)
