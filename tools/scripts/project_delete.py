#!/usr/bin/env python3
"""Delete a project in two stages, with a backup (owner 2026-12-26 / 12-28, Redmine #164).

Stage 1  delete   back up projects/<p>/ (and its live queue files, and the EasyEDA
                  folders the owner ticked) into backups/deleted_<YYYYMMDD>/<p>.tar.gz,
                  check the backup file by file, then remove the originals.
                  The project disappears from the page and can be restored.
Stage 2  purge    remove the backup for good. Only after the retention period
                  (365 days) or when the owner names the backup explicitly with --now.

The owner's rules:
  * confirmation = the project name typed in full + a one-time code, the same
    kind as the G6 code: made in the owner's CLI (or by the PM / Telegram),
    typed into the page; the page never makes it          (decisions 2, 12-28 a)
  * EasyEDA folders are listed, not ticked; only ticked ones are touched (3)
  * build artifacts are not backed up                       (4)
  * backups are kept a year unless the owner purges them now (5)

Never touched: git history, the two audit logs, Redmine, Hermes histories, the
queue archive. A project is refused while it is a template, has a running or
waiting queue, a pending approval, a change request in progress, is wired into
shared programs (symlinks into or out of it) or has an EasyEDA folder open.

Usage
  project_delete.py preview <p> [--easyeda NAME ...] [--json]
  project_delete.py code    <p>                        (owner CLI / PM only)
  project_delete.py delete  <p> --confirm-name <p> --code CODE [--easyeda NAME ...]
  project_delete.py restore <backup.tar.gz>
  project_delete.py list
  project_delete.py purge   <backup.tar.gz> [--now]
  project_delete.py web-delete  <p> --confirm-name <p> --code CODE --secret S [--easyeda NAME ...]
  project_delete.py web-restore <backup.tar.gz> --secret S
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[2]
PROJECTS = ROOT / "projects"
QDIR = ROOT / "logs" / "queue"
BACKUPS = ROOT / "backups"
LOG = ROOT / "logs" / "project_deletions.jsonl"
EASYEDA = Path.home() / "Documents" / "EasyEDA-Pro" / "projects"
RETENTION_DAYS = 365
EXCLUDE_DIRS = {".pio", "__pycache__", "node_modules", ".pytest_cache"}   # build artifacts
PROTECTED = {"PROJECT_TEMPLATE"}
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")
CODE_KIND = "DELETE"
OWNER = "Alex Chiang"
OWNER_EMAIL = "alex_chiang@probiz.local"


class DeleteError(Exception):
    pass


# ---------------------------------------------------------------- what belongs to a project
def project_dir(name: str) -> Path:
    if not NAME_RE.match(name or ""):
        raise DeleteError(f"專案名稱不合法：{name!r}")
    d = PROJECTS / name
    if d.is_symlink() or not d.is_dir():
        raise DeleteError(f"沒有這個專案：{name}")
    return d


def _json(p: Path) -> dict:
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {}


def queue_names(project: str) -> list[str]:
    """The live queues of a project: from the request files and the state files."""
    names = set()
    for f in sorted((QDIR / "requests").glob("*.json")):
        d = _json(f)
        if d.get("project") == project and d.get("name"):
            names.add(str(d["name"]))
    for f in sorted(QDIR.glob("*.state.json")):
        d = _json(f)
        if d.get("project") == project and d.get("name"):
            names.add(str(d["name"]))
    return sorted(names)


def queue_items(project: str) -> list[Path]:
    """Every live queue file of the project (the archive is history and stays)."""
    items: list[Path] = []
    names = queue_names(project)
    for n in names:
        for p in (QDIR / "requests" / f"{n}.json", QDIR / f"{n}.state.json",
                  QDIR / f"{n}.runner.log", QDIR / n):
            if p.exists() or p.is_symlink():
                items.append(p)
        for sub in ("answers", "questions"):
            items += sorted((QDIR / sub).glob(f"{n}__*.json"))
        items += sorted((QDIR / "pending").glob(f"*{n}*.json"))
    items += sorted((QDIR / "gate_codes").glob(f"{project}__*"))
    seen, out = set(), []
    for p in items:
        if str(p) not in seen:
            seen.add(str(p))
            out.append(p)
    return out


def easyeda_candidates(project: str) -> list[str]:
    """EasyEDA project folders whose name starts with the project name (never ticked)."""
    if not EASYEDA.is_dir():
        return []
    return sorted(d.name for d in EASYEDA.iterdir()
                  if d.is_dir() and not d.is_symlink()
                  and (d.name == project or d.name.startswith((project + "-", project + "_"))))


def _walk(base: Path):
    """Files under base, skipping build artifacts. Yields (path, is_symlink)."""
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        keep = []
        for d in dirnames:
            full = Path(dirpath) / d
            if d in EXCLUDE_DIRS:
                continue
            if full.is_symlink():
                yield full, True
                continue
            keep.append(d)
        dirnames[:] = keep
        for f in filenames:
            full = Path(dirpath) / f
            yield full, full.is_symlink()


def _size(base: Path) -> tuple[int, int, int]:
    """(files kept, bytes kept, bytes of build artifacts left out)."""
    n = b = 0
    for p, link in _walk(base):
        n += 1
        if not link:
            try:
                b += p.stat().st_size
            except OSError:
                pass
    excl = 0
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        if Path(dirpath).name in EXCLUDE_DIRS or any(part in EXCLUDE_DIRS for part in Path(dirpath).relative_to(base).parts):
            for f in filenames:
                try:
                    excl += (Path(dirpath) / f).stat().st_size
                except OSError:
                    pass
    return n, b, excl


# ---------------------------------------------------------------- what blocks a deletion
def _pid_alive(pid) -> bool:
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, ValueError, TypeError):
        return False


def _wired(project: str, pdir: Path) -> list[str]:
    """Symlinks that tie the project to shared programs, either way."""
    out = []
    real = pdir.resolve()
    for p, link in _walk(pdir):
        if link:
            try:
                target = p.resolve()
            except OSError:
                continue
            if real not in target.parents and target != real:
                out.append(f"專案內 {p.relative_to(ROOT)} 指到專案外的 {target}")
    roots = [ROOT] + [ROOT / d for d in ("tools", "skills", "agents", "templates", "docs")]
    for base in roots:
        if not base.is_dir():
            continue
        for p in base.iterdir():
            if p.is_symlink():
                try:
                    target = p.resolve()
                except OSError:
                    continue
                if target == real or real in target.parents:
                    out.append(f"{p.relative_to(ROOT)} 指到這個專案")
    return out


def _open_by_a_process(folder: Path) -> list[str]:
    """Processes with a file open inside folder (pure /proc, no lsof)."""
    hits = []
    real = str(folder.resolve()) + os.sep
    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue
        fd_dir = f"/proc/{pid}/fd"
        try:
            for fd in os.listdir(fd_dir):
                try:
                    if os.readlink(f"{fd_dir}/{fd}").startswith(real):
                        name = Path(f"/proc/{pid}/comm").read_text().strip()
                        hits.append(f"{name}（pid {pid}）")
                        break
                except OSError:
                    continue
        except OSError:
            continue
    return hits


def blockers(project: str, easyeda: list[str]) -> list[str]:
    out = []
    if project in PROTECTED:
        out.append(f"{project} 是新專案的範本，不能刪")
    pdir = project_dir(project)
    names = queue_names(project)
    for n in names:
        st = _json(QDIR / f"{n}.state.json")
        status = st.get("status")
        if status == "running" and _pid_alive(st.get("pid")):
            out.append(f"佇列 {n} 正在執行")
        elif status == "waiting_owner":
            out.append(f"佇列 {n} 停在等老闆處理")
    for f in sorted((QDIR / "pending").glob("*.json")):
        d = _json(f)
        if d.get("queue") in names:
            out.append(f"佇列 {d.get('queue')} 有指令等批准（{f.name}）")
    # Read the change requests directly. change_tool.active_change() returns None
    # for a project without GATES.md, so it alone could let a change in progress
    # through (2026-12-28).
    for f in sorted((pdir / "logs" / "changes").glob("CR-*.json")):
        d = _json(f)
        if d.get("status") == "in_progress":
            out.append(f"變更單 {d.get('id') or f.stem} 還在進行中")
    out += _wired(project, pdir)
    cands = set(easyeda_candidates(project))
    for e in easyeda:
        if e not in cands:
            out.append(f"EasyEDA 資料夾 {e} 不是這個專案的（只能勾選列出的資料夾）")
            continue
        who = _open_by_a_process(EASYEDA / e)
        if who:
            out.append(f"EasyEDA 資料夾 {e} 正被開著：{'、'.join(who[:3])}（先在 EasyEDA 關掉專案）")
    return out


# ---------------------------------------------------------------- preview
def preview(project: str, easyeda: list[str] | None = None) -> dict:
    easyeda = list(easyeda or [])
    pdir = project_dir(project)
    n, b, excl = _size(pdir)
    q = queue_items(project)
    today = dt.date.today()
    return {
        "project": project,
        "files": n, "bytes": b, "excluded_build_bytes": excl,
        "excluded_dirs": sorted(EXCLUDE_DIRS),
        "queue_items": [str(p.relative_to(ROOT)) for p in q],
        "easyeda_candidates": easyeda_candidates(project),
        "easyeda_selected": easyeda,
        "backup_to": str((BACKUPS / f"deleted_{today:%Y%m%d}" / f"{project}.tar.gz").relative_to(ROOT)),
        "purge_after": (today + dt.timedelta(days=RETENTION_DAYS)).isoformat(),
        "kept": ["git 歷史", "logs/queue/approvals_audit.jsonl", "logs/gate_approvals.jsonl（各專案內的會跟著備份）",
                 "logs/queue/archive/", "Redmine", "Hermes 對話紀錄"],
        "blockers": blockers(project, easyeda),
    }


# ---------------------------------------------------------------- code (same kind as G6)
def make_code(project: str) -> dict:
    project_dir(project)
    import gate_approve
    import gate_web
    try:
        via = gate_approve.code_issuer()
    except gate_approve.GateError as e:
        raise DeleteError(str(e).replace("G6 確認碼", "刪除專案的確認碼"))
    return gate_web.generate_code(QDIR, project, CODE_KIND, issued_via=via)


# ---------------------------------------------------------------- the backup
def _sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _members(project: str, q: list[Path], easyeda: list[str]):
    """(source path, name in the archive)."""
    pdir = PROJECTS / project
    for p, _ in _walk(pdir):
        yield p, "projects/" + str(p.relative_to(PROJECTS))
    for item in q:
        if item.is_dir() and not item.is_symlink():
            for p, _ in _walk(item):
                yield p, "queue/" + str(p.relative_to(QDIR))
        else:
            yield item, "queue/" + str(item.relative_to(QDIR))
    for e in easyeda:
        base = EASYEDA / e
        for p, _ in _walk(base):
            yield p, "easyeda/" + str(p.relative_to(EASYEDA))


def _backup(project: str, q: list[Path], easyeda: list[str]) -> tuple[Path, dict]:
    bdir = BACKUPS / f"deleted_{dt.date.today():%Y%m%d}"
    bdir.mkdir(parents=True, exist_ok=True)
    os.chmod(bdir, 0o700)
    tar_path, k = bdir / f"{project}.tar.gz", 2
    while tar_path.exists():
        tar_path, k = bdir / f"{project}_{k}.tar.gz", k + 1
    expect = {}
    with tarfile.open(tar_path, "w:gz") as tf:
        for src, arc in _members(project, q, easyeda):
            tf.add(str(src), arcname=arc, recursive=False)
            if src.is_file() and not src.is_symlink():
                expect[arc] = (src.stat().st_size, _sha(src))
            else:
                expect[arc] = None
    os.chmod(tar_path, 0o600)
    # check: every member is there, every file has the same bytes
    got = {}
    with tarfile.open(tar_path, "r:gz") as tf:
        for m in tf.getmembers():
            if m.isfile():
                h = hashlib.sha256()
                f = tf.extractfile(m)
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
                got[m.name] = (m.size, h.hexdigest())
            else:
                got[m.name] = None
    missing = [a for a in expect if a not in got]
    differ = [a for a, v in expect.items() if v is not None and got.get(a) != v]
    if missing or differ:
        tar_path.unlink(missing_ok=True)
        raise DeleteError(f"備份檢查失敗，沒有刪任何東西（缺 {len(missing)}、內容不同 {len(differ)}）")
    info = {"members": len(expect), "files": sum(1 for v in expect.values() if v is not None),
            "bytes": sum(v[0] for v in expect.values() if v is not None), "sha256": _sha(tar_path)}
    return tar_path, info


def _git(*args) -> subprocess.CompletedProcess:
    env = dict(os.environ, GIT_AUTHOR_NAME=OWNER, GIT_COMMITTER_NAME=OWNER,
               GIT_AUTHOR_EMAIL=OWNER_EMAIL, GIT_COMMITTER_EMAIL=OWNER_EMAIL)
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, env=env)


def _git_tracked(rel: str) -> list[str]:
    r = _git("ls-files", "-z", "--", rel)
    return [x for x in r.stdout.split("\0") if x] if r.returncode == 0 else []


def _git_commit_files(files: list[str], message: str) -> str:
    """Commit exactly these paths (their deletion or their return); nothing else.
    Files git did not track before stay untracked."""
    if not files:
        return "（git 沒有追蹤這個專案的檔案，沒有 commit）"
    if _git("rev-parse", "--git-dir").returncode != 0:
        return "（不是 git 倉庫，沒有 commit）"
    spec = ROOT / ".git" / "project_delete.pathspec"
    spec.write_text("\0".join(files) + "\0", encoding="utf-8")
    try:
        r = _git("add", "-A", "--pathspec-from-file", str(spec), "--pathspec-file-nul")
        if r.returncode != 0:
            return f"（git add 失敗：{(r.stderr or r.stdout).strip()[:200]}）"
        r = _git("commit", "-q", "-m", message, "--pathspec-from-file", str(spec), "--pathspec-file-nul")
        if r.returncode != 0:
            return f"（git commit 失敗：{(r.stderr or r.stdout).strip()[:200]}）"
    finally:
        spec.unlink(missing_ok=True)
    return _git("rev-parse", "--short", "HEAD").stdout.strip()


def _log(entry: dict) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- stage 1: delete
def delete(project: str, confirm_name: str, code: str, easyeda: list[str] | None, via: str) -> str:
    easyeda = list(easyeda or [])
    if (confirm_name or "").strip() != project:
        raise DeleteError("輸入的專案名稱和要刪的專案不一樣，沒有刪除")
    pdir = project_dir(project)
    bl = blockers(project, easyeda)
    if bl:
        raise DeleteError("還不能刪：\n- " + "\n- ".join(bl))
    import gate_web
    ok, why = gate_web.check_code(QDIR, project, CODE_KIND, code)
    if not ok:
        raise DeleteError(why)
    q = queue_items(project)
    tracked = _git_tracked(f"projects/{project}")
    tar_path, info = _backup(project, q, easyeda)
    purge_after = (dt.date.today() + dt.timedelta(days=RETENTION_DAYS)).isoformat()
    manifest = {"project": project, "deleted_at": dt.datetime.now().isoformat(timespec="seconds"),
                "via": via, "backup": tar_path.name, "backup_sha256": info["sha256"],
                "members": info["members"], "files": info["files"], "bytes": info["bytes"],
                "queue_items": [str(p.relative_to(ROOT)) for p in q], "easyeda": easyeda,
                "excluded_dirs": sorted(EXCLUDE_DIRS), "purge_after": purge_after,
                "git_tracked": tracked,
                "restore": f"python3 {ROOT}/tools/scripts/project_delete.py restore {tar_path}"}
    man_path = tar_path.with_name(tar_path.name[:-len(".tar.gz")] + ".manifest.json")
    man_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    os.chmod(man_path, 0o600)
    # the backup is checked: now remove the originals
    shutil.rmtree(pdir)
    for item in q:
        if item.is_dir() and not item.is_symlink():
            shutil.rmtree(item)
        else:
            item.unlink(missing_ok=True)
    for e in easyeda:
        shutil.rmtree(EASYEDA / e)
    gate_web.consume_code(QDIR, project, CODE_KIND, via)
    commit = _git_commit_files(tracked, f"{project}: project deleted by owner ({via}); backup {tar_path.name}")
    _log({"time": manifest["deleted_at"], "action": "delete", "project": project, "by": OWNER, "via": via,
          "backup": str(tar_path.relative_to(ROOT)), "backup_sha256": info["sha256"],
          "files": info["files"], "bytes": info["bytes"], "queue_items": len(q), "easyeda": easyeda,
          "purge_after": purge_after, "commit": commit})
    return (f"🗑 已刪除專案 {project}（管道：{via}）\n"
            f"備份：{tar_path.relative_to(ROOT)}（{info['files']} 個檔，sha256 {info['sha256'][:16]}…，已逐檔核對）\n"
            f"一起移走：佇列檔 {len(q)} 個、EasyEDA 資料夾 {len(easyeda)} 個\n"
            f"保留到 {purge_after}，之後才能永久清除。還原：project_delete.py restore {tar_path.relative_to(ROOT)}\n"
            f"commit：{commit}")


# ---------------------------------------------------------------- restore
def _manifest_of(tar_path: Path) -> dict:
    man = tar_path.with_name(tar_path.name[:-len(".tar.gz")] + ".manifest.json")
    if not man.exists():
        raise DeleteError(f"找不到備份說明檔 {man.name}")
    return json.loads(man.read_text(encoding="utf-8"))


def _backup_path(arg: str) -> Path:
    p = Path(arg)
    if not p.is_absolute():
        p = ROOT / p
    p = p.resolve()
    if BACKUPS.resolve() not in p.parents or not p.name.endswith(".tar.gz") or not p.is_file():
        raise DeleteError(f"不是 backups/ 底下的刪除備份：{arg}")
    return p


def restore(arg: str, via: str) -> str:
    tar_path = _backup_path(arg)
    man = _manifest_of(tar_path)
    project = man["project"]
    if not NAME_RE.match(project):
        raise DeleteError("備份說明檔裡的專案名稱不合法")
    if _sha(tar_path) != man.get("backup_sha256"):
        raise DeleteError("備份檔的 sha256 和說明檔不符，不還原")
    if (PROJECTS / project).exists():
        raise DeleteError(f"projects/{project} 已經存在，不覆蓋")
    targets = {"projects/": PROJECTS, "queue/": QDIR, "easyeda/": EASYEDA}
    with tarfile.open(tar_path, "r:gz") as tf:
        members = tf.getmembers()
        plan = []
        for m in members:
            base = next((k for k in targets if m.name.startswith(k)), None)
            rel = m.name[len(base):] if base else ""
            if not base or not rel or rel.startswith("/") or ".." in Path(rel).parts:
                raise DeleteError(f"備份裡有不合法的路徑：{m.name}")
            dest = targets[base] / rel
            if base == "queue/" and dest.exists():
                raise DeleteError(f"佇列檔 {dest.relative_to(ROOT)} 已經存在，不覆蓋")
            if base == "easyeda/" and dest.exists():
                raise DeleteError(f"EasyEDA 資料夾 {dest} 已經存在，不覆蓋")
            plan.append((m, dest))
        for m, dest in plan:
            dest.parent.mkdir(parents=True, exist_ok=True)
            if m.issym():
                os.symlink(m.linkname, dest)
            elif m.isfile():
                with tf.extractfile(m) as src, open(dest, "wb") as out:
                    shutil.copyfileobj(src, out)
                os.chmod(dest, m.mode & 0o777)
                os.utime(dest, (m.mtime, m.mtime))
    commit = _git_commit_files(list(man.get("git_tracked") or []),
                               f"{project}: project restored by owner ({via}) from {tar_path.name}")
    _log({"time": dt.datetime.now().isoformat(timespec="seconds"), "action": "restore", "project": project,
          "by": OWNER, "via": via, "backup": str(tar_path.relative_to(ROOT)), "commit": commit})
    return f"↩ 已從 {tar_path.relative_to(ROOT)} 還原 {project}（{len(plan)} 項）\ncommit：{commit}"


# ---------------------------------------------------------------- list / purge
def list_backups() -> list[dict]:
    out = []
    for man in sorted(BACKUPS.glob("deleted_*/*.manifest.json")):
        try:
            d = json.loads(man.read_text(encoding="utf-8"))
        except Exception:
            continue
        tar_path = man.with_name(man.name[:-len(".manifest.json")] + ".tar.gz")
        if not tar_path.exists():
            continue
        out.append({"project": d.get("project"), "deleted_at": d.get("deleted_at"),
                    "backup": str(tar_path.relative_to(ROOT)), "purge_after": d.get("purge_after"),
                    "files": d.get("files"), "restorable": not (PROJECTS / str(d.get("project"))).exists()})
    return out


def purge(arg: str, now: bool, via: str) -> str:
    tar_path = _backup_path(arg)
    man = _manifest_of(tar_path)
    due = dt.date.fromisoformat(man["purge_after"])
    if not now and dt.date.today() < due:
        raise DeleteError(f"保留期到 {due} 才結束；要現在永久清除請加 --now（老闆直接指定）")
    man_path = tar_path.with_name(tar_path.name[:-len(".tar.gz")] + ".manifest.json")
    sha = _sha(tar_path)
    tar_path.unlink()
    man_path.unlink()
    _log({"time": dt.datetime.now().isoformat(timespec="seconds"), "action": "purge", "project": man["project"],
          "by": OWNER, "via": via, "backup": str(tar_path.relative_to(ROOT)), "backup_sha256": sha,
          "early": bool(now and dt.date.today() < due)})
    return f"✖ 已永久清除 {tar_path.relative_to(ROOT)}（{man['project']}）"


# ---------------------------------------------------------------- command line
def _owner_shell() -> None:
    """Stage 2 and restore from the CLI are the owner's own actions, not an agent's."""
    if (os.environ.get("HERMES_HOME") or "").strip():
        raise DeleteError("這個動作只能在老闆自己的終端機執行（含 Kiro CLI），agent 不行")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="delete a project in two stages, with a backup")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("preview"); p.add_argument("project"); p.add_argument("--easyeda", action="append", default=[])
    p.add_argument("--json", action="store_true")
    p = sub.add_parser("code"); p.add_argument("project")
    for name in ("delete", "web-delete"):
        p = sub.add_parser(name); p.add_argument("project"); p.add_argument("--confirm-name", required=True)
        p.add_argument("--code", required=True); p.add_argument("--easyeda", action="append", default=[])
        if name == "web-delete":
            p.add_argument("--secret", required=True)
    p = sub.add_parser("restore"); p.add_argument("backup")
    p = sub.add_parser("web-restore"); p.add_argument("backup"); p.add_argument("--secret", required=True)
    sub.add_parser("list")
    p = sub.add_parser("purge"); p.add_argument("backup"); p.add_argument("--now", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "preview":
            res = preview(a.project, a.easyeda)
            if a.json:
                print(json.dumps(res, ensure_ascii=False))
            else:
                print(f"專案 {res['project']}：{res['files']} 個檔、{res['bytes'] / 1e6:.1f} MB"
                      f"（不備份的編譯產物 {res['excluded_build_bytes'] / 1e6:.1f} MB）")
                print(f"備份到：{res['backup_to']}（保留到 {res['purge_after']}）")
                print(f"一起移走的佇列檔：{len(res['queue_items'])} 個")
                print("EasyEDA 資料夾（要加 --easyeda 才會處理）：" + ("、".join(res["easyeda_candidates"]) or "無"))
                print("擋住的原因：" + ("\n- " + "\n- ".join(res["blockers"]) if res["blockers"] else "無"))
            return 0
        if a.cmd == "code":
            res = make_code(a.project)
            print(f"刪除專案 {a.project} 的一次性確認碼（{res['expires_in'] // 60} 分鐘內有效、用一次就失效）：")
            print(res["code"])
            return 0
        if a.cmd == "delete":
            _owner_shell()
            print(delete(a.project, a.confirm_name, a.code, a.easyeda, via="cli"))
            return 0
        if a.cmd in ("web-delete", "web-restore"):
            import gate_approve
            if not gate_approve.web_secret_ok(a.secret):
                raise DeleteError("web 通道的共享密鑰不對，這不是 8766 服務發出的請求")
            if a.cmd == "web-delete":
                print(delete(a.project, a.confirm_name, a.code, a.easyeda, via="web"))
            else:
                print(restore(a.backup, via="web"))
            return 0
        if a.cmd == "restore":
            _owner_shell()
            print(restore(a.backup, via="cli"))
            return 0
        if a.cmd == "list":
            print(json.dumps(list_backups(), ensure_ascii=False, indent=1))
            return 0
        if a.cmd == "purge":
            _owner_shell()
            print(purge(a.backup, a.now, via="cli"))
            return 0
    except DeleteError as e:
        print(f"❌ {e}")
        return 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
