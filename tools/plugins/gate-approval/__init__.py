"""gate-approval: owner-only `/gate` command for the Telegram group.

  @TwPaPa02_bot /gate show    <project> <G0-G6>
  @TwPaPa02_bot /gate approve <project> <G0-G6> [--force]
  @TwPaPa02_bot /gate status  <project>
  @TwPaPa02_bot /gate revoke  <project> <G0-G6>   (undo a PM or owner approval; later gates too)
  @TwPaPa02_bot /gate code    <project> G6       (one-time code for the 8766 G6 approval, 2026-12-28)

Since 2026-12-10 the PM may also approve G0-G5 itself (gate_approve.py pm-approve) and
reports to the owner; this command stays owner-only.

Runs in the PM (orgarch) gateway as a `pre_gateway_dispatch` hook, before the
LLM and before the built-in command table. The sender's Telegram user id must
equal the owner id; bots and other users are ignored silently. The approval
itself is tools/scripts/gate_approve.py:approve(via="telegram"), so GATES.md,
logs/gate_approvals.jsonl and the git commit are identical to CLI approvals.

`/gate` (not `/approve`) because `/approve` is Hermes' built-in dangerous-command
approval and must keep working.
"""
from __future__ import annotations

import asyncio
import importlib.util
import logging
import os
import shlex
from pathlib import Path

logger = logging.getLogger(__name__)

OWNER_TELEGRAM_ID = "1092944593"
def _find_gate_script() -> Path:
    """tools/scripts/gate_approve.py. The repo copy sits in tools/plugins/; the
    profile copy (~/.hermes/profiles/<pm>/plugins/) does not, so fall back to
    the workstation root (2026-12-28: the old rule pointed the profile copy at
    ~/.hermes/profiles/scripts/, which does not exist)."""
    here = Path(__file__).resolve().parents[2] / "scripts" / "gate_approve.py"
    if here.is_file():
        return here
    return Path.home() / "ai-electronics-ms7a37" / "tools" / "scripts" / "gate_approve.py"  # hardcode-ok: workstation root on this host


GATE_SCRIPT = _find_gate_script()
USAGE = ("用法：\n@TwPaPa02_bot /gate show <專案> <G0–G6>　（先看這次會批准什麼）\n"
         "@TwPaPa02_bot /gate approve <專案> <G0–G6> [--force]\n"
         "@TwPaPa02_bot /gate status <專案>\n"
         "@TwPaPa02_bot /gate revoke <專案> <G0–G6>　（撤銷批准，之後的關卡一起改回待批准）\n"
         "@TwPaPa02_bot /gate code <專案> G6　（8766 網頁批准 G6 用的一次性確認碼）")


def _load_gate_module():
    spec = importlib.util.spec_from_file_location("gate_approve", GATE_SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _run(args: list[str], evidence: dict) -> str:
    gm = _load_gate_module()  # reload each time so script fixes apply without restart
    try:
        if len(args) == 2 and args[0] == "status":
            return gm.status(args[1])
        if len(args) == 3 and args[0] == "show":
            return gm.show(args[1], args[2])
        if len(args) == 3 and args[0] == "code":
            # runs in the PM gateway, already checked to be the owner's own chat
            res = gm.web_generate_code(args[1], args[2], issued_via="telegram")
            return (f"🔑 {args[1]} {args[2].upper()} 一次性確認碼：{res['code']}\n"
                    f"{res['expires_in'] // 60} 分鐘內有效、用一次就失效。到 8766 網頁的 G6 區輸入。")
        if len(args) == 3 and args[0] == "revoke":
            return gm.revoke(args[1], args[2], via="telegram", evidence=evidence)
        if len(args) in (3, 4) and args[0] == "approve" and (len(args) == 3 or args[3] == "--force"):
            return gm.approve(args[1], args[2], via="telegram", evidence=evidence,
                              force=len(args) == 4)
        return USAGE
    except gm.GateError as e:
        return f"❌ {e}"


async def _handle(gateway, event, args: list[str], evidence: dict) -> None:
    source = event.source
    loop = asyncio.get_running_loop()
    try:
        text = await loop.run_in_executor(None, _run, args, evidence)
    except Exception as e:
        logger.exception("gate-approval failed")
        text = f"❌ 執行失敗：{type(e).__name__}"
    try:
        adapter = gateway._adapter_for_source(source)
        meta = gateway._thread_metadata_for_source(source)
        await adapter.send(source.chat_id, text, reply_to=event.message_id, metadata=meta)
    except Exception:
        logger.exception("gate-approval reply failed")


def gate_hook(event, gateway=None, **kwargs):
    try:
        if not event.is_command() or event.get_command() != "gate":
            return None
    except Exception:
        return None
    source = getattr(event, "source", None)
    platform = getattr(getattr(source, "platform", None), "value", None)
    if source is None or platform != "telegram" or gateway is None:
        return None
    user_id = str(getattr(source, "user_id", "") or "")
    if getattr(source, "is_bot", False) or user_id != OWNER_TELEGRAM_ID:
        logger.warning("gate-approval: ignored /gate from non-owner user_id=%s is_bot=%s",
                       user_id, getattr(source, "is_bot", False))
        return {"action": "skip", "reason": "gate-approval:not-owner"}
    home = os.environ.get("TELEGRAM_HOME_CHANNEL")
    if home and str(source.chat_id) != home:
        return {"action": "skip", "reason": "gate-approval:wrong-chat"}
    try:
        args = shlex.split(event.get_command_args() or "")
    except ValueError:
        args = []
    evidence = {"telegram_user_id": user_id, "telegram_chat_id": str(source.chat_id),
                "telegram_thread_id": str(source.thread_id or ""),
                "telegram_message_id": str(event.message_id or "")}
    asyncio.get_running_loop().create_task(_handle(gateway, event, args, evidence))
    logger.info("gate-approval: owner /gate %s", " ".join(args)[:120])
    return {"action": "skip", "reason": "gate-approval:handled"}


def register(ctx):
    ctx.register_hook("pre_gateway_dispatch", gate_hook)
