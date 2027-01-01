"""Non-interactive CLI adapters. Never resume an existing conversation."""

import json
import os
import signal
import subprocess
import tempfile
import time
from pathlib import Path

BINS = {"claude": "claude", "codex": "codex", "hermes": "hermes", "antigravity": "agy"}


def command(host, text, seconds, model=None):
    opts = ["--model", model] if model else []
    if host == "claude":
        return [
            "claude",
            "-p",
            "--safe-mode",
            "--no-session-persistence",
            "--tools",
            "",
            "--permission-mode",
            "dontAsk",
            "--output-format",
            "json",
            *opts,
            text,
        ]
    if host == "codex":
        return [
            "codex",
            "exec",
            "--ephemeral",
            "--skip-git-repo-check",
            "--json",
            "--ignore-user-config",
            "--no-subagents",
            "--no-read-memories",
            "--web-search",
            "disabled",
            "--sandbox",
            "read-only",
            *opts,
            text,
        ]
    if host == "hermes":
        return [
            "hermes",
            "chat",
            "--safe-mode",
            *opts,
            "--toolsets",
            "todo",
            "--max-turns",
            "4",
            "--format",
            "stream-json",
            "--oneshot",
            "-q",
            text,
        ]
    if host == "antigravity":
        return [
            "agy",
            "--no-server",
            "--sandbox",
            "--mode",
            "plan",
            "--print-timeout",
            f"{seconds}s",
            "--disable-slash-commands",
            "--output-format",
            "json",
            *opts,
            "-p",
            text,
        ]
    raise ValueError(host)


def events(out):
    try:
        data = json.loads(out)
        return data if isinstance(data, list) else [data]
    except ValueError:
        result = []
        for line in out.splitlines():
            try:
                item = json.loads(line)
                if isinstance(item, dict):
                    result.append(item)
            except ValueError:
                continue
        return result


def decode(host, out):
    answer, model, usage, cost, tools = "", None, None, None, []
    for event in events(out):
        if not isinstance(event, dict):
            continue
        kind = event.get("type")
        model = event.get("model") or model
        if (
            kind in ("error", "turn.failed")
            or event.get("is_error")
            or event.get("exit_code")
        ):
            raise ValueError("runtime reported failure")
        if host == "codex":
            item = event.get("item", {})
            if kind == "item.completed":
                if item.get("type") == "agent_message":
                    answer = item.get("text", "")
                elif item.get("type") in (
                    "command_execution",
                    "mcp_tool_call",
                    "file_change",
                    "web_search",
                ):
                    tools.append(item["type"])
            if kind == "turn.completed":
                usage = event.get("usage")
        elif host == "hermes":
            if kind == "tool_use":
                tools.append(event.get("name"))
            if kind == "result":
                answer, usage = event.get("text"), event.get("tokens")
        else:
            answer = (
                event.get("result")
                or event.get("response")
                or event.get("text")
                or answer
            )
            usage = event.get("usage") or usage
            cost = event.get("total_cost_usd", cost)
            model = next(iter(event.get("modelUsage", {})), model)
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("no final response")
    return dict(answer=answer, model=model, usage=usage, usd=cost, observed_tools=tools)


def invoke(host, prompt, seconds, model=None):
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="long-run-") as work:
        try:
            p = subprocess.Popen(
                command(host, prompt, seconds, model),
                cwd=work,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                start_new_session=True,
                text=True,
                errors="replace",
            )
        except OSError as exc:
            return dict(status="unavailable", error=str(exc), seconds=0)
        try:
            out, err = p.communicate(timeout=seconds)
        except BaseException as exc:
            for sig in [
                signal.SIGINT if host == "hermes" else signal.SIGTERM,
                signal.SIGKILL,
            ]:
                try:
                    os.killpg(p.pid, sig)
                except ProcessLookupError:
                    pass
                try:
                    p.communicate(timeout=2)
                    break
                except subprocess.TimeoutExpired:
                    continue
            if not isinstance(exc, subprocess.TimeoutExpired):
                raise
            return dict(status="timeout", seconds=round(time.monotonic() - start, 2))
        data = dict(
            seconds=round(time.monotonic() - start, 2),
            code=p.returncode,
            workspace_changed=bool(list(Path(work).iterdir())),
        )
        try:
            if p.returncode:
                raise ValueError("nonzero exit")
            data.update(decode(host, out), status="ok")
        except ValueError as exc:
            data.update(
                status="error",
                error=str(exc),
                keys=[list(e) for e in events(out) if isinstance(e, dict)][-3:],
            )
            # Only classify failures. Raw streams can contain sensitive information.
            diagnostic = (out + " " + err).lower()
            data["signals"] = [
                s
                for s in (
                    "quota",
                    "limit reached",
                    "not logged in",
                    "unauthorized",
                    "permission",
                    "unsupported",
                    "unknown option",
                    "error",
                    "authentication",
                    "model not found",
                    "rate limit",
                )
                if s in diagnostic
            ]
        return data
