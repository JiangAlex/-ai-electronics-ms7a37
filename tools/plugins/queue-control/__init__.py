"""queue-control: owner-only `/q` command in the PM private chat (MS-7A37).

  /q status                          queues, pending approvals, open questions
  /q run <id> [--dry-run]            start logs/queue/requests/<id>.json (written by the PM)
  /q approve                         list pending command approvals / flash requests
  /q approve <once|session|always|deny> [n]
  /q answer                          show the open PM questions and the answers so far
  /q answer <題號> <選項編號|a|b…|skip|文字>
  /q answer done                     save (unanswered = skipped) and resume the queue
  /q answer reset                    drop the answers typed so far

Runs in the PM (orgarch) gateway as a `pre_gateway_dispatch` hook, before the LLM.
Only the owner's Telegram id in a private chat is accepted; everything else is ignored.
The PM itself can write request files but cannot start queues (deny rule *relay_queue*);
starting, approving and answering stay owner actions.

Queues are started with `systemd-run --user` in their own unit, so a gateway restart
(KillMode=mixed) does not kill a running queue. The work itself is done by
tools/scripts/relay_queue.py (load_queue / resolve_pending / save_answers), so the
results are the same as the CLI commands.
"""
from __future__ import annotations

import asyncio
import importlib.util
import json
import logging
import os
import re
import shlex
import shutil
import subprocess
import time
from pathlib import Path

logger = logging.getLogger(__name__)

OWNER_TELEGRAM_ID = "1092944593"
ROOT = Path(__file__).resolve().parents[3]   # tools/plugins/queue-control/__init__.py -> workstation root
QUEUE_SCRIPT = ROOT / "tools" / "scripts" / "relay_queue.py"
MAX_REPLY = 3800
VIA = "老闆經 Telegram /q"
USAGE = ("用法：\n"
         "/q status　佇列、待批准、待回答\n"
         "/q run <id> [--dry-run]　啟動 PM 寫好的 logs/queue/requests/<id>.json\n"
         "/q approve　列出待批准\n"
         "/q approve <once|session|always|deny> [編號]\n"
         "/q answer　看 PM 的題目和目前答案\n"
         "/q answer <題號> <選項編號|a|b…|skip|文字>\n"
         "/q answer done　送出（沒答的當跳過），佇列接著跑\n"
         "/q answer reset　清掉已輸入的答案")
CHOICE_ZH = {"once": "允許這一次", "session": "這個任務都允許", "always": "永遠允許", "deny": "拒絕"}
CLEAN_PATH = f"{Path.home()}/.local/bin:/usr/local/bin:/usr/bin:/bin"


class _Out:
    def __init__(self):
        self.lines: list[str] = []

    def __call__(self, *a, sep=" ", end="\n", **_k):
        self.lines.append(sep.join(str(x) for x in a))

    def text(self) -> str:
        return "\n".join(self.lines).strip()


def _load():
    """Fresh copy of relay_queue each call (script fixes apply without restart);
    its print() goes into a buffer instead of the gateway's stdout."""
    spec = importlib.util.spec_from_file_location("relay_queue_qctl", QUEUE_SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = _Out()
    mod.print = out
    return mod, out


def _alive(pid) -> bool:
    return bool(pid) and Path(f"/proc/{pid}").exists()


def _launch(rq, queue_file: str, name: str, dry: bool) -> str:
    rq.STATE_DIR.mkdir(parents=True, exist_ok=True)
    log = rq.STATE_DIR / f"{name}.runner.log"
    py = shutil.which("python3", path=CLEAN_PATH) or "/usr/bin/python3"
    argv = [py, str(QUEUE_SCRIPT), "run", queue_file] + (["--dry-run"] if dry else [])
    if shutil.which("systemd-run"):
        unit = f"ms7a37-queue-{name}-{time.strftime('%m%d%H%M%S')}"  # hardcode-ok: host service name
        cmd = ["systemd-run", "--user", "--collect", "--quiet", f"--unit={unit}",
               f"--working-directory={ROOT}", "-p", f"StandardOutput=append:{log}",
               "-p", f"StandardError=append:{log}", f"--setenv=PATH={CLEAN_PATH}",
               f"--setenv=LANG={os.environ.get('LANG', 'C.UTF-8')}"] + argv
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if r.returncode != 0:
            return f"❌ systemd-run 失敗（rc={r.returncode}）：{(r.stderr or r.stdout).strip()[:300]}"
        return f"▶ 佇列 {name} 已啟動{'（dry-run）' if dry else ''}\nunit：{unit}\nlog：{log}"
    env = {k: os.environ[k] for k in ("HOME", "USER", "LOGNAME", "LANG", "XDG_RUNTIME_DIR",
                                      "DBUS_SESSION_BUS_ADDRESS") if k in os.environ}
    env["PATH"] = CLEAN_PATH
    with open(log, "a", encoding="utf-8") as fh:
        subprocess.Popen(argv, stdout=fh, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                         cwd=str(ROOT), env=env, start_new_session=True)
    return f"▶ 佇列 {name} 已啟動{'（dry-run）' if dry else ''}\nlog：{log}"


# ---------- status ----------

def _pending(rq) -> list[tuple[Path, dict]]:
    items = []
    for f in sorted(rq.PENDING_DIR.glob("*.json")) if rq.PENDING_DIR.exists() else []:
        try:
            items.append((f, json.loads(f.read_text(encoding="utf-8"))))
        except Exception:
            continue
    return items


def _questions(rq) -> list[tuple[Path, dict]]:
    items = []
    for f in sorted(rq.QUESTIONS_DIR.glob("*.json")) if rq.QUESTIONS_DIR.exists() else []:
        try:
            items.append((f, json.loads(f.read_text(encoding="utf-8"))))
        except Exception:
            continue
    return items


def _requests(rq) -> list[str]:
    d = rq.STATE_DIR / "requests"
    return sorted(f.stem for f in d.glob("*.json")) if d.exists() else []


def cmd_status(rq, out) -> str:
    rq.cmd_status(None)
    parts = [out.text() or "（沒有佇列紀錄）"]
    pend, qs, reqs = _pending(rq), _questions(rq), _requests(rq)
    parts.append(f"\n待批准：{len(pend)}" + ("　→ /q approve" if pend else ""))
    parts.append(f"待回答：{len(qs)} 組" + ("　→ /q answer" if qs else ""))
    if reqs:
        parts.append("PM 的佇列請求：" + "、".join(reqs) + "　→ /q run <id>")
    return "\n".join(parts)


# ---------- run ----------

def cmd_run(rq, args: list[str]) -> str:
    dry = "--dry-run" in args
    ids = [a for a in args if a != "--dry-run"]
    if len(ids) != 1:
        reqs = _requests(rq)
        return "用法：/q run <id> [--dry-run]\n可用：" + ("、".join(reqs) if reqs else "（logs/queue/requests/ 沒有請求）")
    rid = ids[0]
    if not rq.NAME_RX.match(rid):
        return "❌ id 只能用英數、-、_"
    path = rq.STATE_DIR / "requests" / f"{rid}.json"
    if not path.exists():
        return f"❌ 找不到 logs/queue/requests/{rid}.json"
    try:
        q = rq.load_queue(path)
    except SystemExit as e:
        return f"❌ 佇列檔不合格：{e}"
    except Exception as e:
        return f"❌ 佇列檔讀不到：{type(e).__name__}: {e}"
    spath = rq.STATE_DIR / f"{q['name']}.state.json"
    raw_q = json.loads(path.read_text(encoding="utf-8"))
    parts = (raw_q.get("stages") or []) + (raw_q.get("batons") or [])
    if not dry and any("fake" in x for x in parts):
        return "❌ 請求裡有 fake 欄位（只給 --dry-run 測試用），不啟動"
    if raw_q.get("notify") not in (None, "none", rq.default_notify()):
        return f"❌ 請求指定了別的通知對象（{raw_q.get('notify')}），不啟動；請 PM 拿掉 notify 欄位"
    if spath.exists():
        try:
            old = json.loads(spath.read_text(encoding="utf-8"))
        except Exception:
            old = {}
        if old.get("status") == "running" and _alive(old.get("pid")):
            return f"❌ 佇列 {q['name']} 已經在跑（pid {old['pid']}）"
    kind = (f"關卡 {'→'.join(s['gate'] for s in q['stages'])}（專案 {q['project']}）" if q.get("stages") is not None
            else f"{len(q['batons'])} 棒：" + "、".join(f"{b['id']}({b['profile']})" for b in q["batons"]))
    return f"佇列 {q['name']}：{kind}\n" + _launch(rq, str(path), q["name"], dry)


# ---------- approve ----------

def _desc(i: int, p: dict) -> str:
    waited = rq_dur(time.time() - p.get("requested", time.time()))
    head = "燒錄申請" if p.get("kind") == "flash" else "指令需要批准"
    choices = [c for c in p.get("choices") or [] if c in CHOICE_ZH] or list(CHOICE_ZH)
    labels = {"once": "燒錄", "deny": "拒絕"} if p.get("kind") == "flash" else CHOICE_ZH
    return (f"#{i} ⚠ {head}　{p.get('queue', '')} / {p.get('baton', '')}（{p.get('profile', '')}）已等 {waited}\n"
            f"說明：{p.get('description') or '—'}\n指令：{str(p.get('command', ''))[:600]}\n"
            f"可選：" + "　".join(f"{c}={labels.get(c, c)}" for c in choices))


def rq_dur(sec: float) -> str:
    sec = int(max(sec, 0))
    return f"{sec // 60} 分 {sec % 60} 秒" if sec >= 60 else f"{sec} 秒"


def cmd_approve(rq, out, args: list[str]) -> str:
    items = _pending(rq)
    if not items:
        return "目前沒有等待批准的指令"
    if not args:
        return "\n\n".join(_desc(i, p) for i, (_, p) in enumerate(items, 1)) + \
            "\n\n回覆：/q approve <選項> [編號]"
    choice = args[0].lower()
    if choice == "flash":
        choice = "once"
    if choice not in CHOICE_ZH or len(args) > 2:
        return "用法：/q approve <once|session|always|deny> [編號]"
    if len(args) == 2:
        if not args[1].lstrip("#").isdigit() or not 1 <= int(args[1].lstrip("#")) <= len(items):
            return f"❌ 編號要在 1～{len(items)}"
        f, p = items[int(args[1].lstrip("#")) - 1]
    elif len(items) == 1:
        f, p = items[0]
    else:
        return f"有 {len(items)} 個待批准，請加編號：/q approve {choice} <編號>（/q approve 看清單）"
    allowed = [c for c in p.get("choices") or [] if c in CHOICE_ZH] or list(CHOICE_ZH)
    if choice not in allowed:
        return f"❌ 這個請求不能選 {choice}；可選：{'、'.join(allowed)}"
    if not f.exists():
        return "這個請求已經結束（已回覆或逾時）"
    rc = rq.resolve_pending(f, p, choice, f"{VIA} approve")
    txt = out.text()
    if p.get("kind") == "flash" and choice == "once" and len(txt) > 1500:
        txt = txt[:300] + "\n…\n" + txt[-1000:]
    return ("✅ " if rc == 0 else "❌ ") + (txt or f"rc={rc}")


# ---------- answer ----------

def _draft_path(rq, qi: dict) -> Path:
    return rq.ANSWERS_DIR / f".{qi['queue']}__{qi['gate']}.draft.json"


def _read_draft(rq, qi: dict) -> dict:
    try:
        return json.loads(_draft_path(rq, qi).read_text(encoding="utf-8"))
    except Exception:
        return {}


def _show(qi: dict, draft: dict, more: int) -> str:
    lines = [f"佇列 {qi['queue']}｜專案 {qi.get('project', '')}｜{qi['gate']}｜{len(qi.get('questions', []))} 題"]
    for qq in qi.get("questions", []):
        qid = qq.get("id", "")
        lines.append(f"\n【{qid}】{qq.get('text', '')}")
        if qq.get("type") == "choice" and qq.get("options"):
            sug = (qq.get("suggest") or "").strip().lower()
            for n, o in enumerate(qq["options"], 1):
                tag = "（PM 建議）" if sug and o.strip().lower().startswith(sug) else ""
                lines.append(f"  {n}. {o}{tag}")
        else:
            lines.append("  （文字題）")
        a = draft.get(qid)
        lines.append("  目前：" + ("跳過" if a and a.get("skipped") else (a["answer"] if a else "未答")))
    done = sum(1 for qq in qi.get("questions", []) if qq.get("id") in draft)
    lines.append(f"\n已答 {done}/{len(qi.get('questions', []))}。回覆：/q answer <題號> <選項編號|skip|文字>；全部答完會自動送出，或 /q answer done")
    if more:
        lines.append(f"（另外還有 {more} 組題目，這組送出後再顯示）")
    return "\n".join(lines)


def _submit(rq, out, f: Path, qi: dict, draft: dict) -> str:
    answers = [draft.get(qq.get("id")) or {"id": qq.get("id"), "skipped": True} for qq in qi.get("questions", [])]
    saved = rq.save_answers(qi, answers, f"{VIA} answer")
    _draft_path(rq, qi).unlink(missing_ok=True)
    n = sum(not a.get("skipped") for a in answers)
    msg = f"✅ 已儲存：回答 {n} 題、跳過 {len(answers) - n} 題（{saved.name}）"
    if qi.get("queue_file"):
        msg += "\n" + _launch(rq, qi["queue_file"], qi["queue"], bool(qi.get("dry_run")))
    return msg


def cmd_answer(rq, out, args: list[str], raw: str) -> str:
    items = _questions(rq)
    if not items:
        return "目前沒有等待回答的題目"
    f, qi = items[0]
    draft = _read_draft(rq, qi)
    if not args:
        return _show(qi, draft, len(items) - 1)
    if args[0].lower() == "reset" and len(args) == 1:
        _draft_path(rq, qi).unlink(missing_ok=True)
        return "已清掉這組的答案\n\n" + _show(qi, {}, len(items) - 1)
    if args[0].lower() == "done" and len(args) == 1:
        return _submit(rq, out, f, qi, draft)
    if len(args) < 2:
        return "用法：/q answer <題號> <選項編號|a|b…|skip|文字>"
    qmap = {str(qq.get("id", "")).lower(): qq for qq in qi.get("questions", [])}
    qq = qmap.get(args[0].lower())
    if qq is None:
        return f"❌ 沒有題號 {args[0]}；這組有：{'、'.join(str(x.get('id')) for x in qi.get('questions', []))}"
    qid = qq.get("id")
    # value = everything after the question id in the original text (keeps spaces / newlines)
    m = re.match(r"\s*answer\s+\S+\s+(.*)\Z", raw, re.S | re.I)
    value = (m.group(1) if m else " ".join(args[1:])).strip()
    if value.lower() == "skip":
        draft[qid] = {"id": qid, "skipped": True}
    elif qq.get("type") == "choice" and qq.get("options"):
        opts = qq["options"]
        pick = None
        if value.isdigit() and 1 <= int(value) <= len(opts):
            pick = opts[int(value) - 1]
        else:
            hits = [o for o in opts if o.strip().lower().startswith(value.lower())]
            pick = hits[0] if len(hits) == 1 else None
        if pick is None:
            return f"❌ {qid} 是選擇題，請回選項編號 1～{len(opts)}、選項開頭字母，或 skip"
        draft[qid] = {"id": qid, "answer": pick}
    else:
        draft[qid] = {"id": qid, "answer": value}
    rq.ANSWERS_DIR.mkdir(parents=True, exist_ok=True)
    _draft_path(rq, qi).write_text(json.dumps(draft, ensure_ascii=False, indent=1), encoding="utf-8")
    if all(x.get("id") in draft for x in qi.get("questions", [])):
        return _submit(rq, out, f, qi, draft)
    left = [str(x.get("id")) for x in qi.get("questions", []) if x.get("id") not in draft]
    a = draft[qid]
    return f"已記下 {qid}：{'跳過' if a.get('skipped') else a['answer']}\n還沒答：{'、'.join(left)}"


# ---------- dispatch ----------

def _run(args: list[str], raw: str) -> str:
    rq, out = _load()
    sub = args[0].lower() if args else ""
    if sub == "status":
        return cmd_status(rq, out)
    if sub == "run":
        return cmd_run(rq, args[1:])
    if sub == "approve":
        return cmd_approve(rq, out, args[1:])
    if sub == "answer":
        return cmd_answer(rq, out, args[1:], raw)
    return USAGE


async def _handle(gateway, event, args: list[str], raw: str) -> None:
    source = event.source
    loop = asyncio.get_running_loop()
    try:
        text = await loop.run_in_executor(None, _run, args, raw)
    except Exception as e:
        logger.exception("queue-control failed")
        text = f"❌ 執行失敗：{type(e).__name__}: {e}"
    if len(text) > MAX_REPLY:
        text = text[:MAX_REPLY - 20] + "\n…（太長，已截斷）"
    try:
        adapter = gateway._adapter_for_source(source)
        meta = gateway._thread_metadata_for_source(source)
        await adapter.send(source.chat_id, text, reply_to=event.message_id, metadata=meta)
    except Exception:
        logger.exception("queue-control reply failed")


def q_hook(event, gateway=None, **kwargs):
    try:
        if not event.is_command() or event.get_command() != "q":
            return None
    except Exception:
        return None
    source = getattr(event, "source", None)
    platform = getattr(getattr(source, "platform", None), "value", None)
    if source is None or platform != "telegram" or gateway is None:
        return None
    user_id = str(getattr(source, "user_id", "") or "")
    if (getattr(source, "is_bot", False) or user_id != OWNER_TELEGRAM_ID
            or getattr(source, "chat_type", "") != "dm" or str(source.chat_id) != OWNER_TELEGRAM_ID):
        logger.warning("queue-control: ignored /q from user_id=%s chat_type=%s is_bot=%s", user_id,
                       getattr(source, "chat_type", ""), getattr(source, "is_bot", False))
        return {"action": "skip", "reason": "queue-control:not-owner-dm"}
    raw = event.get_command_args() or ""
    try:
        args = shlex.split(raw)
    except ValueError:
        args = raw.split()
    asyncio.get_running_loop().create_task(_handle(gateway, event, args, raw))
    logger.info("queue-control: owner /q %s", " ".join(args[:2])[:60])
    return {"action": "skip", "reason": "queue-control:handled"}


def register(ctx):
    ctx.register_hook("pre_gateway_dispatch", q_hook)
