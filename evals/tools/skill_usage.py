#!/usr/bin/env python3
"""Count skill use in the local Claude Code session logs.

Three signals are kept apart: the model called the Skill tool, the user typed
the slash command, or an agent read SKILL.md directly. A read can also be
maintenance work on the skill, so only the first two count as calls. Logs of
resumed sessions repeat old records, so each record counts once.

The logs are deleted after some time, so --save keeps a snapshot. Snapshots are
private: they stay in ~/.claude/skill-evals and never go into this repository.
"""

from __future__ import annotations

import argparse
import json
import os
import re
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

LOGS = Path(os.path.realpath(Path.home() / ".claude" / "projects"))
SNAPSHOTS = Path.home() / ".claude" / "skill-evals" / "usage"
COMMAND = re.compile(r"<command-name>/?([^<\s]+)</command-name>")
# Commands of the CLI itself, which use the same log record as skills.
BUILTIN = frozenset(
    [
        "clear",
        "exit",
        "quit",
        "plugin",
        "model",
        "reload-plugins",
        "reload-skills",
        "compact",
        "effort",
        "login",
        "logout",
        "goal",
        "mcp",
        "resume",
        "config",
        "context",
        "cost",
        "usage",
        "help",
        "status",
        "fast",
        "agents",
        "hooks",
        "memory",
        "permissions",
        "doctor",
        "rename",
        "tasks",
        "btw",
        "add-dir",
    ]
)


def text_of(content: object) -> str:
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""
    blocks = [b for b in content if isinstance(b, dict)]
    return "".join(b.get("text", "") for b in blocks if b.get("type") == "text")


def events(path: str) -> list[tuple[str, str, str, str, str]]:
    """Return (record id, kind, skill, day, session) for each use in one log."""
    found = []
    with open(path, errors="replace") as handle:
        for line in handle:
            try:
                record = json.loads(line)
            except ValueError:
                continue
            kind = record.get("type")
            if kind not in ("assistant", "user"):
                continue
            day = record.get("timestamp", "")[:10]
            session = record.get("sessionId", "")
            content = (record.get("message") or {}).get("content")
            if kind == "assistant" and isinstance(content, list):
                for block in content:
                    if block.get("type") != "tool_use":
                        continue
                    data = block.get("input") or {}
                    target = str(data.get("file_path", ""))
                    if block["name"] == "Skill" and data.get("skill"):
                        found.append((block["id"], "tool", data["skill"], day, session))
                    elif block["name"] == "Read" and target.endswith("/SKILL.md"):
                        name = target.split("/")[-2]
                        found.append((block["id"], "read", name, day, session))
            elif kind == "user":
                text = text_of(content).lstrip()
                if text.startswith(("<command-name>", "<command-message>")):
                    match = COMMAND.search(text)
                    if match:
                        key = record.get("uuid", "")
                        found.append((key, "slash", match[1], day, session))
    return found


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", default=f"{date.today().year}-01-01")
    parser.add_argument("--top", type=int, default=25)
    parser.add_argument("--save", action="store_true", help="save a snapshot")
    args = parser.parse_args()

    paths = [str(p) for p in LOGS.rglob("*.jsonl")]
    unique = {}
    with ProcessPoolExecutor() as pool:
        for found in pool.map(events, paths, chunksize=32):
            for event in found:
                if event[3] >= args.since:
                    unique.setdefault((event[1], event[0]), event)

    counts: dict[str, Counter] = defaultdict(Counter)
    months: dict[str, Counter] = defaultdict(Counter)
    sessions = defaultdict(set)
    last: dict[str, str] = {}
    for _, kind, skill, day, session in unique.values():
        name = skill.split(":")[-1]
        if name in BUILTIN:
            continue
        counts[name][kind] += 1
        if kind != "read":
            sessions[name].add(session)
            months[name][day[:7]] += 1
            last[name] = max(last.get(name, ""), day)

    print(f"{len(paths)} logs, since {args.since}")
    print(f"{'skill':32} calls  tool slash reads sessions last call")
    order = sorted(counts, key=lambda n: -(counts[n]["tool"] + counts[n]["slash"]))
    for name in order[: args.top]:
        c = counts[name]
        print(
            f"{name:32} {c['tool'] + c['slash']:5} {c['tool']:5} {c['slash']:5} "
            f"{c['read']:5} {len(sessions[name]):8} {last.get(name, '-')}"
        )

    if args.save:
        skills = {
            name: {
                "tool": counts[name]["tool"],
                "slash": counts[name]["slash"],
                "read": counts[name]["read"],
                "sessions": len(sessions[name]),
                "last": last.get(name),
                "months": dict(sorted(months[name].items())),
            }
            for name in order
        }
        today = date.today().isoformat()
        entry = {"date": today, "since": args.since, "logs": len(paths)}
        SNAPSHOTS.mkdir(parents=True, exist_ok=True)
        path = SNAPSHOTS / f"{today}.json"
        path.write_text(json.dumps({**entry, "skills": skills}, indent=1) + "\n")
        print(f"saved {path}")


if __name__ == "__main__":
    main()
